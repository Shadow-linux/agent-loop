'use strict';
// These are presentation groups only. The board never edits a note or schedules work.
function lanes(page) {
  return [
    ['待推进', 'clock', 'idle'],
    ['有进展', 'run', 'live'],
    ['已交付', 'box', 'delivered'],
    ...(page === 'tasks' ? [['已核验', 'done', 'finished']] : []),
  ];
}
function laneOf(x, page) {
  if (x.archived) return '历史';
  return lanes(page).some(([name]) => name === x.state) ? x.state : '其他';
}

function workIndex() {
  const byFeature = new Map(), byNeed = new Map(), byTask = new Map(), titles = new Map();
  function add(map, key, row) {
    if (!key) return;
    if (!map.has(key)) map.set(key, []);
    map.get(key).push(row);
  }
  for (const f of features) {
    add(byNeed, f.req, f);
    titles.set(f.title, (titles.get(f.title) || 0) + 1);
  }
  for (const t of tasks) add(byFeature, t.featureId, t);
  for (const m of memory) for (const id of m.uses) add(byTask, id, m);
  return { byFeature, byNeed, byTask, titles };
}
function featureLabel(f) {
  return work.titles.get(f.title) > 1 ? f.title + ' · ' + f.path.split('/').slice(1, -1).join('/') : f.title;
}
function rowFeatures(x) {
  const f = by(features, x.featureId);
  return f ? [f] : work.byNeed.get(x.id) || [];
}
function workTerms(x) {
  const linked = rowFeatures(x);
  return [
    ...linked.flatMap((f) => [f.title, f.ref]),
    ...(work.byTask.get(x.id) || []).flatMap((m) => [m.ref, m.name]),
    ...(x.stories || []), x.verification, x.handoff?.summary,
  ];
}
function workSelect(id, iconName, label, options, value) {
  return `<label class="workSelect">${icon(iconName)}<span class="sr">${label}</span><select id="${id}">` +
    options.map(([key, title]) => `<option value="${key}"${key === value ? ' selected' : ''}>${title}</option>`).join('') +
    '</select>' + icon('down') + '</label>';
}
function workView() {
  const page = state.page, task = page === 'tasks', layout = state.layouts[page];
  const toggle = '<div class="switch workSwitch" role="group" aria-label="' + pages[page][0] + '视图">' +
    [['board', 'kanban', '看板'], ['list', 'list', '列表']].map(([key, mark, title]) =>
      action('layout:' + key, icon(mark) + title, 'pair', 'aria-pressed="' + (key === layout) + '"')
    ).join('') + '</div>';
  const head = heading(task ? '项目任务' : '项目需求',
    task ? '展开记录查看交付内容、核验依据和下一步。' : '展开任务对照进展和核验依据，可同时查看多条记录。', toggle);
  const statuses = unique(data[page].map((item) => laneOf(item, page)));
  const options = features.filter((f) => task || f.req).map((f) => [f.id, featureLabel(f)]);
  const filters = workSelect('stageFilter', 'task', '按进度筛选',
    [['全部', '全部进度'], ...statuses.map((s) => [s, s])], state.filter) +
    (options.length ? workSelect('featureFilter', 'box', '按功能筛选', [['', '全部功能'], ...options], state.feature) : '');
  return head + '<div class="subtools workTools"><div class="row">' + filters +
    '<span class="small" id="total"></span></div>' + search(task ? '搜索任务、需求或证据' : '搜索需求或交付记录') +
    '</div><div id="selectedFeature"></div>' +
    (layout === 'list'
      ? '<section class="panel"><h2 class="sr">' + (task ? '任务列表' : '需求列表') + '</h2><div id="table" class="tableview"></div></section>'
      : '<div id="table" class="kanban"></div>');
}

function featureLink(f) {
  return action('item:' + f.id, icon('box') + '<span>' + mdInline(featureLabel(f)) + '</span>' + icon('right'),
    'featureLink', 'title="查看功能 · ' + featureLabel(f) + '"');
}
function taskBits(t) {
  const linked = work.byTask.get(t.id) || [];
  if (t.note) return linked.length ? [linked.length + ' 条记忆'] : [];
  const adr = linked.filter(isDecision).length;
  return [
    t.stories?.join(' · '),
    t.acceptance?.filter((v) => /^AC\d+$/.test(v)).join(' · '),
    t.depends?.length ? '依赖 ' + t.depends.join('、') : '',
    adr ? 'ADR ' + adr : '',
  ].filter(Boolean);
}
function resultSummary(row) {
  // Remove a duplicate prefix only in previews of an explicitly dated result.
  // The reader keeps the original text, including its source timezone.
  const task = 'req' in row;
  const proof = task && !handedOff(row) && (row.document?.proof || row.proof);
  const text = proof || (task ? row.document?.delivery : row.document?.proof) || row.handoff?.summary;
  const date = proof ? row.verifiedAt : row.deliveredAt;
  const current = !task || (date === row.date && row.state === (proof ? '已核验' : '已交付'));
  return current && date && text ?
    text.replace(/^\d{4}-\d\d-\d\d[T ]\d\d:\d\d(?::\d\d)? ?(?:Z|[+-]\d\d:\d\d)\s+/, '') : text;
}
function workCard(x, isTask, lane) {
  const fs = rowFeatures(x);
  const flag = x.state !== lane ? badge(x.state) : '';
  const subtitle = x.next ? (x.archived ? '原记录 · ' : '下一步 · ') + (x.document?.next || x.next) :
    x.proofHidden && !handedOff(x) ? hiddenProofNotice :
    (resultSummary(x) || x.goal || x.verification);
  const owner = isTask && x.note && x.req ? nameOf(x.req) : '';
  const { count, total, delivered, label } = isTask ? {} : reqStats(x.id);
  const bits = isTask ? taskBits(x) : [
    requirementCount(x),
    fs.length && fs.length + ' 个功能',
    total && (delivered ? label : `${count} / ${total} 项${x.archived ? '完成' : '已核验'}`),
  ].filter(Boolean);
  return `<article class="workCard" data-open="item:${x.id}">
    <div class="cardTop">${meta(x.ref)}${flag || actionTime(x)}</div>
    ${action('item:' + x.id, mdInline(x.title), 'cardTitle', 'aria-label="' + x.ref + ' ' + x.title + '"')}
    ${owner ? action('item:' + x.req, icon('file') + '<span>' + mdInline(owner) + '</span>' + icon('right'),
        'featureLink goalLink', 'aria-label="所属目标 · ' + owner + '"') : ''}
    ${fs.length === 1 ? featureLink(fs[0]) : x.feature ? '<small>' + x.feature + '</small>' : ''}
    ${fs.length > 1 ? action('item:' + x.id, icon('box') + '查看 ' + fs.length + ' 个功能' + icon('right'), 'featureLink') : ''}
    ${bits.length ? '<div class="cardFoot">' + bits.map((bit) => '<span>' + bit + '</span>').join('') + '</div>' : ''}
    ${total ? `<progress aria-label="${x.title} ${label}" value="${count}" max="${total}"></progress>` : ''}
    ${flag && x.date ? '<small>' + actionTime(x) + '</small>' : ''}
    ${revealButton(x)}
    ${subtitle && subtitle !== x.title ? '<p>' + mdInline(subtitle) + '</p>' : ''}
    ${inlinePanel(x, false)}
  </article>`;
}
function workBoard(rows, page) {
  const groups = new Map();
  for (const row of rows) {
    const key = laneOf(row, page);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(row);
  }
  const narrowed = state.query.trim() || state.filter !== '全部' || state.feature;
  const cards = (items, key) => items.map((x) => workCard(x, page === 'tasks', key)).join('');
  const main = lanes(page).filter(([name]) =>
    groups.has(name) || (!narrowed && !(page === 'tasks' && name === '已交付')));
  const mainCount = main.reduce((n, [name]) => n + (groups.get(name)?.length || 0), 0);
  const navigator = main.length < 2 ? '' :
    '<div class="jumpLanes" role="group" aria-label="跳到看板列">' + main.map(([name], index) => {
      const size = groups.get(name)?.length || 0;
      return action('lane:' + index, name + '<span>' + size + '</span>', 'jumpLane',
        'aria-label="' + name + '，' + size + ' 项"');
    }).join('') + '</div>';
  const lanesHTML = main.map(([name, mark, tone]) => {
    const items = groups.get(name) || [];
    return `<section class="lane ${tone}" aria-label="${name}">
      <h2>${icon(mark)}${name}<span>${items.length}</span></h2>
      ${items.length ? cards(items, name) : '<p class="laneEmpty">暂无' + pages[page][0] + '</p>'}
    </section>`;
  }).join('');
  const extra = (name, expanded) => {
    const items = groups.get(name);
    if (!items) return '';
    return `<details class="workExtra" data-group="${name}"${expanded ? ' open' : ''}>
      <summary>${icon(name === '历史' ? 'clock' : 'proof')}${name === '历史' ? '历史记录' : '其他记录'}
      <span class="mini">${items.length}</span>${icon('down')}</summary>
      <div>${cards(items, name)}</div></details>`;
  };
  return extra('其他', true) +
    (mainCount ? navigator + '<div class="lanes" role="region" tabindex="0" aria-label="' + pages[page][0] +
      '看板，可横向滚动">' + lanesHTML + '</div>' : '') + extra('历史', narrowed || !mainCount);
}

function fillWork(rows, page) {
  const board = state.layouts[page] === 'board', f = by(features, state.feature);
  $('#selectedFeature').innerHTML = f ? featureLink(f) + action('resetFeature', icon('x'), 'link', 'aria-label="取消功能筛选"') : '';
  $('#table').innerHTML = board && rows.length ? workBoard(rows, page) : tableView(rows, page);
  $('#total').textContent = '共 ' + rows.length + ' 项';
  const strip = $('.lanes');
  if (!strip || strip.children.length < 2) return;
  const buttons = [...document.querySelectorAll('.jumpLane')];
  const cols = [...strip.children];
  let target = null;
  const markPosition = () => {
    const x = strip.scrollLeft;
    const limit = strip.scrollWidth - strip.clientWidth;
    const atEnd = limit > 0 && x >= limit - 1;
    const step = cols[1].offsetLeft - cols[0].offsetLeft;
    let current = atEnd ? cols.length - 1 : Math.round(x / step);
    if (target !== null && Math.abs(x - Math.min(limit, target * step)) <= cols.length) current = target;
    buttons.forEach((button, i) => button.setAttribute('aria-pressed', String(current === i)));
  };
  buttons.forEach((button, i) => button.addEventListener('click', () => {
    target = i;
    strip.scrollTo({
      left: cols[i].offsetLeft - cols[0].offsetLeft,
      behavior: canMove.matches ? 'smooth' : 'instant',
    });
    markPosition();
  }));
  if (strip.scrollWidth > strip.clientWidth) {
    const first = strip.querySelector('.readToggle[aria-expanded=true]')?.closest('.lane') ||
      strip.querySelector('.workCard')?.parentElement;
    if (first) strip.scrollLeft = first.offsetLeft - cols[0].offsetLeft;
  }
  markPosition();
  strip.addEventListener('scroll', markPosition, { passive: true });
}
function isDecision(m) {
  return m.kind === '项目决策' || /^ADR-\d+$/.test(m.ref);
}

function decisionTiles(rows, label) {
  if (!rows.length) return '';
  return '<h4>' + label + '</h4>' + rows.map((m) =>
    action('locate:' + m.id, ico('graph') + `<span><small>${m.ref} · ${m.state}</small><strong>${mdInline(m.name)}</strong></span>` +
      icon('arrow'), 'tile decision', 'title="在项目记忆图谱中查看"')
  ).join('');
}
function featureTile(f) {
  const group = work.byFeature.get(f.id) || [];
  const count = group.length ? `已完成 ${group.filter(done).length} / ${group.length} 项` : '暂无任务';
  return action('item:' + f.id, ico('box') + `<span><small>${f.state} · ${count}</small>` +
    `<strong>${mdInline(featureLabel(f))}</strong></span>` + icon('right'), 'tile featureTile');
}
function featureRows(rows, label) {
  return rows.length ? '<h4>' + label + '</h4>' + rows.map(featureTile).join('') : '';
}
function detailLines(rows) {
  return '<dl class="workFacts">' + rows.filter(([, value]) => value).map(([label, value]) =>
    `<div><dt>${label}</dt><dd>${mdInline(value)}</dd></div>`
  ).join('') + '</dl>';
}
function featureDetail(f) {
  const group = work.byFeature.get(f.id) || [];
  const decisions = f.decisionIds.map((id) => by(memory, id));
  const taskOnly = unique(group.flatMap((t) => work.byTask.get(t.id) || []))
    .filter((m) => isDecision(m) && !decisions.includes(m));
  const count = `${group.filter(done).length} / ${group.length} 项完成`;
  let html = `<div class="spread">${meta(f.ref)}${badge(f.state)}</div><h3>${mdInline(f.title)}</h3>` +
    mdBlock(f.goal) + (f.scope ? '<h4>功能范围</h4>' + mdBlock(f.scope) : '') +
    related(f.req ? [f.req] : [], '所属需求');
  if (f.stories.length) {
    html += '<h4>用户故事</h4>' + detailLines(f.stories.map((s) => [s.ref, s.title || '未记录标题']));
  }
  if (f.criteria.length) {
    html += '<h4>验收标准</h4>' + detailLines(f.criteria.map((ac) =>
      [[ac.ref, ac.story].filter(Boolean).join(' · ') || '验收项', ac.title]));
  }
  html += group.length ? taskList(group, '执行任务', { count }) :
    '<p class="small">尚未读取到这项功能的任务。</p>';
  if (f.decisions.length) {
    html += '<h4>功能内的设计决策</h4>' + f.decisions.map((d) =>
      '<div class="localDecision"><strong>' + mdInline(d.title) + '</strong>' +
      mdBlock(d.reason) +
      (d.applies ? '<p class="small">适用范围 · ' + mdInline(d.applies) + '</p>' : '') +
      (d.placement === 'Decision &amp; Design candidate' ? badge('候选决策') : '') + '</div>'
    ).join('');
  }
  html += decisionTiles(decisions, '功能引用的 ADR') + decisionTiles(taskOnly, '任务单独引用的 ADR') + where(f.path);
  openDetail('功能详情', html);
}

function taskReferences(t, refs, label) {
  if (!refs?.length) return '';
  const group = work.byFeature.get(t.featureId) || [];
  return '<h4>' + label + '</h4>' + refs.map((key) => {
    const match = group.filter((other) => other.ref === key);
    return match.length === 1 && match[0] !== t ? tile(match[0].id) :
      '<p class="small">' + key + ' · 关联待核对</p>';
  }).join('');
}
function taskContext(t, firstLevel) {
  const f = by(features, t.featureId);
  const describe = (key, rows) => {
    const matches = rows?.filter((r) => r.ref === key);
    return matches?.length === 1 && matches[0].title ? key + ' · ' + matches[0].title : key;
  };
  const mode = t.mode === 'Agent-ready' ? '可自主执行' : t.mode === 'Human-gated' ? '需人工确认' : '';
  const slice = t.sliceType === 'vertical' ? '端到端功能' : t.sliceType === 'horizontal-foundation' ? '基础任务' : '';
  const stories = (t.stories || []).map((id) => describe(id, f?.stories)).join('、');
  let html = readBody(t, firstLevel) +
    (f ? featureRows([f], '所属功能') : t.feature ? '<h4>所属功能</h4><p>' + t.feature + '</p>' : '') +
    detailLines([[t.archived ? '原执行方式' : '执行方式', mode], ['用户故事', stories], ['任务类型', slice], ['后续验证', t.provedBy],
      ['前置条件', t.prerequisite]]) +
    taskReferences(t, t.parent, '父任务') + taskReferences(t, t.derived, '拆解来源') +
    taskReferences(t, t.depends, '前置依赖');
  if (t.acceptance?.length) {
    html += '<h4>关联验收</h4>' + t.acceptance.map((id) => mdBlock(describe(id, f?.criteria))).join('');
  }
  if (t.verification && t.verification !== t.proof) html += '<h4>验证方法</h4>' + mdBlock(t.verification);
  if (t.relatedTests) html += '<h4>关联测试</h4>' + mdBlock(t.relatedTests);
  return html;
}

// Keep the path in memory only. No query, project name or record is stored in browser preferences.
let detailPath = [], workOrigin = null;
function rememberDetail() {
  if (!dlg.open || !detailPath.length) return;
  const parent = detailPath.at(-1);
  parent.top = dlg.scrollTop;
  parent.expanded = openTaskIds(body);
  const controls = [...body.querySelectorAll('[data-do]')];
  parent.focus = controls.indexOf(document.activeElement);
}
function inspectItem(id, restore = false) {
  if (!restore) {
    if (!dlg.open) detailPath = [];
    rememberDetail();
    detailPath.push({ id });
  }
  const f = by(features, id);
  if (f) featureDetail(f);
  else itemDetail(id);
  if (restore) {
    const entry = detailPath.at(-1);
    dlg.scrollTop = entry.top || 0;
    body.querySelectorAll('[data-do]')[entry.focus]?.focus({ preventScroll: true });
  }
}
function rememberOrigin() {
  if (!state.layouts[state.page]) return;
  rememberDetail();
  const { page, query, filter, feature } = state;
  workOrigin = {
    page, query, filter, feature, hash: location.hash, top: window.scrollY, left: $('.lanes')?.scrollLeft,
    details: [...document.querySelectorAll('.workExtra')].map((el) => el.open),
    path: dlg.open ? detailPath : [],
  };
}
function restoreOrigin() {
  const { page, query, filter, feature, path, details, top, left } = workOrigin;
  workOrigin = null;
  Object.assign(state, { page, query, filter, feature });
  render();
  document.querySelectorAll('.workExtra').forEach((el, i) => (el.open = details[i]));
  if ($('.lanes')) $('.lanes').scrollLeft = left || 0;
  window.scrollTo(0, top);
  detailPath = path;
  if (path.length) {
    [...$('#content').querySelectorAll('[data-do]')].find((el) => el.dataset.do === 'item:' + path[0].id)?.focus({ preventScroll: true });
    inspectItem(path.at(-1).id, true);
  }
}
