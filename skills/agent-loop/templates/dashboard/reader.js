'use strict';
function readBody(row, firstLevel) {
  return mdBlock(row.document?.body ?? (row.desc || row.goal), firstLevel) +
    (row.document?.truncated ? '<p class="small">正文较长，请在原笔记中继续阅读。</p>' : '');
}
const hiddenProofNotice = '核验说明已隐藏，请查看原始笔记。';
function recordFacts(row) {
  const goal = row.note && !('req' in row);
  const handoff = (goal ? row.document?.proof : row.document?.delivery) || row.handoff?.summary;
  const proof = goal ? '' : row.document?.proof || row.proof;
  // The portable "next" summary also includes unmet requirements. Show those
  // once, in the checklist, and keep the separately written next step intact.
  const next = row.document?.next || (row.requirements?.length ? '' : row.next);
  const fact = (kind, mark, label, content) =>
    '<div class="readFact ' + kind + '">' + icon(mark) + '<div><strong>' + label + '</strong>' +
    mdBlock(content) + '</div></div>';
  const pending = next && (row.note || next !== row.verification)
    ? fact('follow', 'arrow', row.archived ? '原记录' : '下一步', next) : '';
  const partial = row.note && row.state === '有进展';
  const earlier = partial || handedOff(row);
  const label = earlier ? '已有核验依据' : '核验依据';
  const evidence = proof ? fact(earlier ? 'evidence partial' : 'evidence', earlier ? 'proof' : 'done', label, proof) : '';
  const delivery = handoff ? fact(partial ? 'handoff partial' : 'handoff', 'box',
    partial ? '上次交付' : '交付记录', handoff) : '';
  const hidden = row.proofHidden ? '<p class="small">' + hiddenProofNotice + '</p>' : '';
  return row.note ? pending + delivery + hidden + evidence : delivery + evidence + pending;
}

function requirementCount(row) {
  const items = row.requirements;
  return items?.length ? '要求 ' + items.filter(item => item.met).length + ' / ' + items.length : '';
}

function readRequirements(row) {
  if (!row.requirements?.length) return '';
  const pending = row.requirements.filter(item => !item.met);
  const covered = row.requirements.filter(item => item.met);
  const list = items => '<ul>' + items.map(({ text, met }) =>
    '<li><span class="requirementMark ' + (met ? 'met' : 'open') + '">' +
    (met ? '已落实' : met === false ? '待落实' : '待核对') +
    '</span><span>' + mdInline(text) + '</span></li>').join('') + '</ul>';
  const completed = covered.length > 3
    ? '<details><summary>已落实 ' + covered.length + ' 项</summary>' + list(covered) + '</details>'
    : covered.length ? list(covered) : '';
  return '<section class="readRequirements" aria-label="本期要求"><div class="spread">' +
    '<b>本期要求</b><span class="small">' + covered.length + ' / ' + row.requirements.length +
    ' 已落实</span></div>' + (pending.length ? list(pending) : '') + completed + '</section>';
}

function readingTimes(row) {
  if (!row.note) return '';
  const times = recordTimes(row);
  const parts = times.map(([label, date]) => labeledTime(label, date));
  if (!row.createdAt) parts.unshift('<span>创建时间未记录</span>');
  const file = row.history ? row.date : !times.length && row.fileDate;
  if (file) parts.push(labeledTime('文件最近修改于', file));
  if (times.some(([, date]) => date.includes('T'))) parts.push('<span class="clockLabel">' + icon('clock') + '本机时间</span>');
  return '<div class="small actionDate">' + parts.join('') + '</div>';
}

// Use the exporter's section boundaries. Sanitized headings can differ from the source.
function workReading(row, firstLevel) {
  const facts = recordFacts(row);
  if (!row.note) return ('req' in row ? taskContext(row, firstLevel) : readBody(row, firstLevel)) + facts;
  const old = mdBlock(row.document?.history, firstLevel);
  const links = (row.linkedGoals || []).map(path => needs.find(goal => goal.path === path))
    .filter(Boolean).map(goal => action('item:' + goal.id, icon('file') + mdInline(goal.title), 'readRef')).join('');
  return readRequirements(row) + facts + readingTimes(row) + readBody(row, firstLevel) +
    (links ? '<div class="readActions">相关需求' + links + '</div>' : '') +
    (old ? '<details class="readHistory"><summary>' + icon('clock') + '变更记录' + icon('down') +
      '</summary>' + old + '</details>' : '');
}

// Multiple tasks may remain open for comparison. Build long task bodies on first
// expansion, so a large archive doesn't have to parse every document up front.
function taskReading(t, firstLevel) {
  const html = workReading(t, firstLevel);
  const links = (work.byTask.get(t.id) || []).map(m =>
    action('item:' + m.id, icon(isDecision(m) ? 'shield' : 'graph') + mdInline(m.name), 'readRef')
  ).join('');
  return (html || '<p class="small">暂无补充记录。</p>') +
    '<div class="readActions">' + links + action('item:' + t.id, '任务详情' + icon('arrow'), 'readMore') + '</div>';
}

let readingId = 0;
function taskList(group, title, { inlineId, memoryNote, count = group.length } = {}) {
  if (!group.length) return '';
  const initial = inlineId ? inlineOpen.get(inlineId) : detailPath.at(-1)?.expanded;
  const current = group.find(t => !t.archived && t.state === '有进展');
  const opened = new Set(initial ?? (current ? [current.id] : []));
  const label = opened.size === group.length ? '全部收起' : '全部展开';
  const heading = inlineId ? 'h3' : 'h4';
  const head = '<div class="readGroupHead"><' + heading + '>' + title + '<span>' + count + '</span></' + heading + '>' +
    (group.length > 1 ? action('toggleTasks', label, 'readMore') : '') + '</div>';
  const rows = group.map(t => {
    const open = opened.has(t.id), evidence = memoryNote?.useEvidence?.[t.id];
    const state = done(t) ? 'verified' : handedOff(t) ? 'delivered' : t.state === '有进展' ? 'ongoing' : 'pending';
    const mark = taskMark(t);
    const id = 'read-task-' + ++readingId;
    const text = '<span class="readMark ' + state + '">' + icon(mark) + '</span>' +
      '<span class="readName">' + mdInline(t.title) + '</span>' + badge(stage(t)) + icon('down');
    return '<div class="readTask">' +
      action('toggleTask:' + t.id, text, 'readSummary', 'aria-controls="' + id + '" aria-expanded="' + open + '"') +
      '<div class="readAnswer" id="' + id + '"' + (open ? '>' + taskReading(t, inlineId ? 4 : 5) : ' hidden>') + '</div>' +
      (evidence ? '<p class="meta mono readSource">' + mdInline(evidence) + '</p>' : '') + '</div>';
  }).join('');
  return '<section class="readGroup">' + head + '<div class="readTasks">' + rows + '</div></section>';
}
function openTaskIds(root) {
  return Array.from(root.querySelectorAll('.readSummary[aria-expanded=true]'), el => el.dataset.do.split(':')[1]);
}
function toggleTasks(button) {
  const group = button.closest('.readGroup');
  const panel = group.closest('.inlineRecord');
  const every = group.querySelector('.readMore[data-do="toggleTasks"]');
  const targets = button === every ? group.querySelectorAll('.readSummary') : [button];
  const expand = button === every ? !!group.querySelector('.readSummary[aria-expanded=false]') :
    button.getAttribute('aria-expanded') !== 'true';
  for (const summary of targets) {
    if (summary.getAttribute('aria-expanded') === String(expand)) continue;
    const answer = summary.nextElementSibling;
    if (expand) answer.innerHTML = taskReading(by(tasks, summary.dataset.do.split(':')[1]), panel ? 4 : 5);
    else answer.replaceChildren();
    summary.setAttribute('aria-expanded', String(expand));
    answer.hidden = !expand;
    if (expand && targets.length === 1) revealReading(answer);
  }
  if (every) every.textContent = group.querySelector('.readSummary[aria-expanded=false]') ? '全部展开' : '全部收起';
  if (panel) inlineOpen.set(panel.dataset.record, openTaskIds(panel));
}
function revealReading(panel) {
  play(panel, [{ opacity: .35, transform: 'translateY(-4px)' }, { opacity: 1, transform: 'none' }], 160);
}

// Retain expanded rows only in this tab. Restore them when changing layouts,
// clearing a filter or returning from a related graph node.
const inlineOpen = new Map();
function revealLabel(row) {
  const count = taskGroups.get(row.id)?.length;
  return count ? ' ' + count + ' 项任务' : '记录';
}
function revealButton(row, title) {
  const open = inlineOpen.has(row.id);
  return action('reveal:' + row.id, title || ((open ? '收起' : '展开') + revealLabel(row) + icon('down')),
    title ? 'cell rowbutton readRow' : 'readToggle',
    'aria-expanded="' + open + '" aria-controls="record-' + row.id + '"');
}
function inlineBody(row) {
  if (by(tasks, row.id)) return taskReading(row, 3);
  return workReading(row, 3) +
    (row.rule ? '<blockquote>' + mdInline(row.rule) + '</blockquote>' : '') +
    taskList(taskGroups.get(row.id) || [], '任务记录', { inlineId: row.id }) +
    action('item:' + row.id, '需求详情' + icon('arrow'), 'readMore');
}
function inlinePanel(row, table) {
  const open = inlineOpen.has(row.id);
  const panel = '<div class="inlineRecord" data-record="' + row.id + '" id="record-' + row.id +
    '"' + (!open && !table ? ' hidden' : '') + '>' + (open ? inlineBody(row) : '') + '</div>';
  return table ? '<tr class="recordLine"' + (open ? '' : ' hidden') + '><td colspan="6">' + panel + '</td></tr>' : panel;
}
function revealRecord(control, id) {
  const panel = document.getElementById('record-' + id);
  const owner = control.closest('tr, .workCard');
  const button = owner.querySelector('[aria-controls="record-' + id + '"]');
  const row = entries.get(id);
  const expand = !inlineOpen.has(id);
  if (expand) {
    inlineOpen.set(id, null);
    panel.innerHTML = inlineBody(row);
  } else {
    inlineOpen.delete(id);
    panel.replaceChildren();
  }
  (panel.closest('.recordLine') || panel).hidden = !expand;
  button.setAttribute('aria-expanded', String(expand));
  if (button.classList.contains('readToggle')) {
    button.innerHTML = (expand ? '收起' : '展开') + revealLabel(row) + icon('down');
  }
  if (expand) revealReading(panel);
}

// Put a sticky chapter rail on longer documents. The headings in the reader
// determine both order and labels, so editing the note cannot leave a stale index.
function setupChapters() {
  dlg.querySelector('.chapterRail')?.remove();
  const headings = [...body.querySelectorAll(':scope > .markdown > h4')];
  if (headings.length < 3) return;
  const rail = document.createElement('div');
  rail.className = 'chapterRail';
  rail.setAttribute('role', 'navigation');
  rail.setAttribute('aria-label', '文档章节');
  let requested = null;
  for (const [i, heading] of headings.entries()) {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = heading.textContent;
    button.addEventListener('click', () => {
      const offset = heading.getBoundingClientRect().top - rail.getBoundingClientRect().bottom - 18;
      const top = Math.min(dlg.scrollHeight - dlg.clientHeight, Math.max(0, dlg.scrollTop + offset));
      requested = { index: i, top };
      dlg.scrollTo({top, behavior: canMove.matches ? 'smooth' : 'instant'});
      heading.focus({preventScroll: true});
      track();
    });
    heading.tabIndex = -1;
    rail.append(button);
  }
  dlg.querySelector('.dhead').append(rail);
  let last = -1;
  const track = () => {
    if (!rail.isConnected || !dlg.open) return;
    const edge = rail.getBoundingClientRect().bottom + 35;
    let index = 0;
    for (let i = 1; i < headings.length && headings[i].getBoundingClientRect().top <= edge; i++) index = i;
    // Several of the last headings can share the same scroll limit.
    if (requested && Math.abs(dlg.scrollTop - requested.top) < 1) index = requested.index;
    else if (dlg.scrollTop > 1 && dlg.scrollTop + dlg.clientHeight >= dlg.scrollHeight - 2) index = headings.length - 1;
    if (index === last) return;
    rail.children[last]?.removeAttribute('aria-current');
    const active = rail.children[index];
    active.setAttribute('aria-current', 'location');
    if (active.offsetLeft < rail.scrollLeft || active.offsetLeft + active.offsetWidth > rail.scrollLeft + rail.clientWidth)
      rail.scrollLeft = active.offsetLeft - (rail.clientWidth - active.offsetWidth) / 2;
    last = index;
  };
  dlg.onscroll = track;
  track();
}
