'use strict';
// The bundle uses Marked as a lexer only. Every output tag is chosen here, and every
// text node is encoded. Notes cannot supply markup, attributes, URLs or actions.
function markdownTokens(tokens, depth = 0, levelOffset = 2) {
  if (depth > 24) return tokens.map(t => escaped(t.raw || '')).join('');
  const children = t => markdownTokens(t.tokens || [], depth + 1, levelOffset);
  return tokens.map(t => {
    switch (t.type) {
      case 'space': case 'html': return '';
      case 'br': return '<br>';
      case 'hr': return '<hr>';
      case 'paragraph': return '<p>' + children(t) + '</p>';
      case 'heading': {
        const level = Math.min(6, Math.max(3, t.depth + levelOffset));
        return '<h' + level + '>' + children(t) + '</h' + level + '>';
      }
      case 'strong': case 'em': case 'del': case 'blockquote':
        return '<' + t.type + '>' + children(t) + '</' + t.type + '>';
      case 'codespan': return '<code>' + escaped(t.text) + '</code>';
      case 'code': return '<pre><code>' + escaped(t.text) + '</code></pre>';
      case 'link': case 'image': case 'text':
        return t.tokens ? children(t) : escaped(t.text || '');
      case 'list': {
        const tag = t.ordered ? 'ol' : 'ul';
        const start = t.ordered && Number.isInteger(t.start) ? ' start="' + t.start + '"' : '';
        return '<' + tag + start + '>' + t.items.map(item =>
          '<li' + (item.task ? ' class="checkItem"' : '') + '>' + children(item) + '</li>'
        ).join('') + '</' + tag + '>';
      }
      case 'checkbox':
        return '<span class="readCheck' + (t.checked ? ' checked' : '') + '"><span class="sr">' +
          (t.checked ? '已勾选' : '未勾选') + '</span>' + (t.checked ? icon('done') : '') + '</span>';
      case 'table': {
        const row = (cells, head) => '<tr>' + cells.map((cell, i) => {
          const tag = head ? 'th' : 'td';
          const align = t.align[i] === 'right' ? 'right' : t.align[i] === 'center' ? 'center' : 'left';
          return '<' + tag + (head ? ' scope="col"' : '') + ' style="text-align:' + align + '">' +
            children(cell) + '</' + tag + '>';
        }).join('') + '</tr>';
        return '<div class="readTable" tabindex="0" role="region" aria-label="文档表格"><table><thead>' +
          row(t.header, true) + '</thead><tbody>' + t.rows.map(cells => row(cells, false)).join('') +
          '</tbody></table></div>';
      }
      default: return escaped(t.text || t.raw || '');
    }
  }).join('');
}

// Project strings arrive HTML-encoded. Decode once for the lexer, then escape text
// at the rendering boundary. Small summaries stay inline even inside a button.
function mdInline(value) {
  if (!value || !/[*_~`\[\\]/.test(value)) return value || '';
  try { return markdownTokens(marked.Lexer.lexInline(sourceText(value))); }
  catch { return value; }
}
function mdBlock(value, firstLevel = 4) {
  if (!value) return '';
  let html;
  try {
    const tokens = marked.lexer(sourceText(value), { gfm: true, breaks: true });
    const level = tokens.reduce((n, t) => t.type === 'heading' ? Math.min(n, t.depth) : n, 6);
    html = markdownTokens(tokens, 0, firstLevel - level);
  }
  catch { html = '<p>' + value + '</p>'; }
  return html ? '<div class="markdown">' + html + '</div>' : '';
}
function readBody(row, firstLevel) {
  return mdBlock(row.document?.body ?? (row.desc || row.goal), firstLevel) +
    (row.document?.truncated ? '<p class="small">正文较长，请在原笔记中继续阅读。</p>' : '');
}
function recordFacts(row) {
  const proof = row.document?.proof || row.proof || row.handoff?.summary;
  const next = row.document?.next || row.next;
  const fact = (kind, mark, label, content) =>
    '<div class="readFact ' + kind + '">' + icon(mark) + '<div><strong>' + label + '</strong>' +
    mdBlock(content) + '</div></div>';
  return (proof ? fact('evidence', 'done', row.handoff ? '交付记录' : '核验依据', proof) : '') +
    (next && (row.note || next !== row.verification)
      ? fact('follow', 'arrow', row.archived ? '原记录' : '下一步', next) : '');
}

// Multiple tasks may remain open for comparison. Build long task bodies on first
// expansion, so a large archive doesn't have to parse every document up front.
function taskReading(t, firstLevel) {
  const html = taskContext(t, firstLevel) + recordFacts(t);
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
    const state = done(t) ? 'verified' : t.state === '有进展' ? 'ongoing' : 'pending';
    const mark = done(t) ? 'done' : state === 'ongoing' ? 'pulse' : 'clock';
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
  return readBody(row, 3) + recordFacts(row) +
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
