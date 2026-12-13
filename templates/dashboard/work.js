'use strict';
// Offline project views share one set of filtered records and one detail navigator.
const lanes = {
  needs: [
    ['待确认', 'clock', 'idle'],
    ['已确认', 'check', 'ready'],
    ['交付中', 'run', 'live'],
    ['已交付', 'done', 'finished'],
    ['已暂缓', 'pause', 'paused'],
  ],
  tasks: [
    ['待执行', 'clock', 'idle'],
    ['执行中', 'run', 'live'],
    ['受阻', 'block', 'held'],
    ['待复核', 'proof', 'review'],
    ['已完成', 'done', 'finished'],
  ],
};
function laneOf(x, page) {
  const s = stage(x);
  if (x.archived || ['已归档', '已替代', '仅供参考', '已拒绝', '已跳过'].includes(s)) return '历史';
  if (page === 'needs' && ['执行中', '部分交付'].includes(s)) return '交付中';
  return lanes[page].some(([name]) => name === s) ? s : '待核对';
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
    ...(x.stories || []), x.verification, x.review, x.handoff?.summary, ...(x.handoff?.artifacts || []),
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
    task ? '查看执行进度、任务依赖和验证证据。' : '跟踪需求从确认到交付的进度，查看关联功能和任务。', toggle);
  const statuses = unique(['进行中', ...data[page].map(stage), '历史', ...(task ? ['已归档'] : [])]);
  const options = features.filter((f) => task || f.req).map((f) => [f.id, featureLabel(f)]);
  const filters = workSelect('stageFilter', 'task', '按状态筛选',
    [['全部', '全部状态'], ...statuses.map((s) => [s, s === '进行中' ? '全部进行中' : s])], state.filter) +
    (options.length ? workSelect('featureFilter', 'box', '按功能筛选', [['', '全部功能'], ...options], state.feature) : '');
  return head + '<div class="subtools workTools"><div class="row">' + filters +
    '<span class="small" id="total"></span></div>' + search(task ? '搜索任务、功能或 ADR' : '搜索需求或功能') +
    '</div><div id="selectedFeature"></div>' +
    (layout === 'list'
      ? '<section class="panel"><div id="table" class="tableview"></div></section>'
      : '<div id="table" class="kanban"></div>');
}

function featureLink(f) {
  return action('item:' + f.id, icon('box') + '<span>' + featureLabel(f) + '</span>' + icon('right'),
    'featureLink', 'title="查看功能 · ' + featureLabel(f) + '"');
}
function proofLabel(t) {
  if (t.proofState === 'verified') {
    const owner = t.work && by(needs, t.req);
    return owner?.state === '已交付' ? '交付时已验证' : '本轮已验证';
  }
  return ({
    historical: '撤销前的验证记录',
    cancelled: '撤销时没有验证记录',
    stale: '现有证据需要复验',
    pending: '本轮尚未验证',
  })[t.proofState] || '待核对';
}
function taskNote(t) {
  if (t.proofState === 'historical') return proofLabel(t);
  if (done(t)) return t.proofState === 'verified' ? proofLabel(t) : '';
  if (t.archived || ['待核对', '已跳过'].includes(stage(t))) return '';
  if (t.mode === 'Human-gated') return '需人工确认';
  return t.mode === 'Agent-ready' && stage(t) !== '受阻' ? '可自主执行' : '';
}
function taskBits(t) {
  const adr = (work.byTask.get(t.id) || []).filter(isDecision).length;
  return [
    t.stories?.join(' · '),
    t.acceptance?.filter((v) => /^AC\d+$/.test(v)).join(' · '),
    t.depends?.length ? '依赖 ' + t.depends.join('、') : '',
    adr ? 'ADR ' + adr : '',
    taskNote(t),
  ].filter(Boolean);
}
function workCard(x, isTask, lane) {
  const fs = rowFeatures(x);
  const flag = stage(x) !== lane ? badge(stage(x)) : '';
  const subtitle = isTask ? (x.next || x.goal || x.verification) : x.goal;
  const owner = isTask && x.work && x.req ? nameOf(x.req) : '';
  const [completed, total] = !isTask ? reqStats(x.id) : [0, 0];
  const bits = isTask ? taskBits(x)
    : [x.work ? ({ code: '软件开发', media: '媒体制作', general: '项目工作' })[x.kind] : fs.length + ' 个功能',
       total ? `${completed} / ${total} 项完成` : '未拆分'];
  return `<article class="workCard" data-open="item:${x.id}">
    <div class="cardTop">${meta(x.ref)}${flag || (x.date ? '<span>' + x.date + '</span>' : '')}</div>
    ${action('item:' + x.id, x.title, 'cardTitle', 'aria-label="' + x.ref + ' ' + x.title + '"')}
    ${subtitle && subtitle !== x.title ? '<p>' + subtitle + '</p>' : ''}
    ${owner ? action('item:' + x.req, icon('file') + '<span>' + owner + '</span>' + icon('right'),
        'featureLink goalLink', 'aria-label="所属目标 · ' + owner + '"') : ''}
    ${fs.length === 1 ? featureLink(fs[0]) : x.feature ? '<small>' + x.feature + '</small>' : ''}
    ${fs.length > 1 ? action('item:' + x.id, icon('box') + '查看 ' + fs.length + ' 个功能' + icon('right'), 'featureLink') : ''}
    ${bits.length ? '<div class="cardFoot">' + bits.map((bit) => '<span>' + bit + '</span>').join('') + '</div>' : ''}
    ${total ? `<progress aria-label="${x.title} 已完成任务" value="${completed}" max="${total}"></progress>` : ''}
    ${flag && x.date ? '<small>' + x.date + '</small>' : ''}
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
  const main = lanes[page].filter(([name]) => !narrowed || groups.has(name));
  const mainCount = main.reduce((n, [name]) => n + (groups.get(name)?.length || 0), 0);
  const navigator = main.length < 2 ? '' :
    '<div class="jumpLanes" role="group" aria-label="跳到状态列">' + main.map(([name], index) => {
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
      <summary>${icon(name === '历史' ? 'clock' : 'proof')}${name === '历史' ? '历史记录' : '待核对'}
      <span class="mini">${items.length}</span>${icon('down')}</summary>
      <div>${cards(items, name)}</div></details>`;
  };
  return extra('待核对', true) +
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
    const first = strip.querySelector('.workCard')?.parentElement;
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
    action('locate:' + m.id, ico('graph') + `<span><small>${m.ref} · ${m.state}</small><strong>${m.name}</strong></span>` +
      icon('arrow'), 'tile decision', 'title="在项目记忆图谱中查看"')
  ).join('');
}
function featureTile(f) {
  const group = work.byFeature.get(f.id) || [];
  const count = group.length ? `已完成 ${group.filter(done).length} / ${group.length} 项` : '暂无任务';
  return action('item:' + f.id, ico('box') + `<span><small>${f.state} · ${count}</small>` +
    `<strong>${featureLabel(f)}</strong></span>` + icon('right'), 'tile featureTile');
}
function featureRows(rows, label) {
  return rows.length ? '<h4>' + label + '</h4>' + rows.map(featureTile).join('') : '';
}
function detailLines(rows) {
  return '<dl class="workFacts">' + rows.filter(([, value]) => value).map(([label, value]) =>
    `<div><dt>${label}</dt><dd>${value}</dd></div>`
  ).join('') + '</dl>';
}
function featureDetail(f) {
  const group = work.byFeature.get(f.id) || [];
  const decisions = f.decisionIds.map((id) => by(memory, id));
  const taskOnly = unique(group.flatMap((t) => work.byTask.get(t.id) || []))
    .filter((m) => isDecision(m) && !decisions.includes(m));
  const counts = group.length ? ` · ${group.filter(done).length} / ${group.length} 项完成` : '';
  let html = `<div class="spread">${meta(f.ref)}${badge(f.state)}</div><h3>${f.title}</h3>` +
    (f.goal ? '<p>' + f.goal + '</p>' : '') + (f.scope ? '<h4>功能范围</h4><p>' + f.scope + '</p>' : '') +
    related(f.req ? [f.req] : [], '所属需求');
  if (f.stories.length) {
    html += '<h4>用户故事</h4>' + detailLines(f.stories.map((s) => [s.ref, s.title || '未记录标题']));
  }
  if (f.criteria.length) {
    html += '<h4>验收标准</h4>' + detailLines(f.criteria.map((ac) =>
      [[ac.ref, ac.story].filter(Boolean).join(' · ') || '验收项', ac.title]));
  }
  html += '<h4>执行任务' + counts + '</h4>' +
    (group.length ? group.map((t) => tile(t.id)).join('') : '<p class="small">尚未读取到这项功能的任务。</p>');
  if (f.decisions.length) {
    html += '<h4>功能内的设计决策</h4>' + f.decisions.map((d) =>
      '<div class="localDecision"><strong>' + d.title + '</strong>' +
      (d.reason ? '<p>' + d.reason + '</p>' : '') +
      (d.applies ? '<p class="small">适用范围 · ' + d.applies + '</p>' : '') +
      (d.placement === 'Decision &amp; Design candidate' ? badge('候选决策') : '') + '</div>'
    ).join('');
  }
  html += decisionTiles(decisions, '功能引用的 ADR') + decisionTiles(taskOnly, '任务单独引用的 ADR') + where(f.path);
  openDetail('功能详情', html);
}

function taskReferences(t, refs, label) {
  if (!refs?.length) return '';
  const group = t.work ? tasks.filter((other) => other.work === t.work) : work.byFeature.get(t.featureId) || [];
  return '<h4>' + label + '</h4>' + refs.map((key) => {
    const match = group.filter((other) => other.ref === key);
    return match.length === 1 && match[0] !== t ? tile(match[0].id) :
      '<p class="small">' + key + ' · 关联待核对</p>';
  }).join('');
}
function taskContext(t) {
  const f = by(features, t.featureId);
  const describe = (key, rows) => {
    const matches = rows?.filter((r) => r.ref === key);
    return matches?.length === 1 && matches[0].title ? key + ' · ' + matches[0].title : key;
  };
  const mode = t.mode === 'Agent-ready' ? '可自主执行' : t.mode === 'Human-gated' ? '需人工确认' : '';
  const slice = t.sliceType === 'vertical' ? '端到端功能' : t.sliceType === 'horizontal-foundation' ? '基础任务' : '';
  const stories = (t.stories || []).map((id) => describe(id, f?.stories)).join('、');
  let html = (t.goal ? '<p>' + t.goal + '</p>' : '') +
    (f ? featureRows([f], '所属功能') : t.feature ? '<h4>所属功能</h4><p>' + t.feature + '</p>' : '') +
    detailLines([[t.archived ? '原执行方式' : '执行方式', mode], ['用户故事', stories], ['任务类型', slice], ['后续验证', t.provedBy],
      ['前置条件', t.prerequisite]]) +
    taskReferences(t, t.parent, '父任务') + taskReferences(t, t.derived, '拆解来源') +
    taskReferences(t, t.depends, '前置依赖');
  if (t.acceptance?.length) {
    html += '<h4>关联验收</h4>' + t.acceptance.map((id) => '<p>' + describe(id, f?.criteria) + '</p>').join('');
  }
  if (t.work) {
    html += detailLines([['初始检查', t.before], ['修复复验', t.recheck], ['复核结果', t.review],
      ['核对文件', t.files?.join('、')]]);
  } else if (t.verification) html += '<h4>验证方法</h4><p>' + t.verification + '</p>';
  if (t.relatedTests) html += '<h4>关联测试</h4><p>' + t.relatedTests + '</p>';
  return html;
}

// Keep the path in memory only. No query, project name or record is stored in browser preferences.
let detailPath = [], workOrigin = null;
function rememberDetail() {
  if (!dlg.open || !detailPath.length) return;
  const parent = detailPath.at(-1);
  parent.top = dlg.scrollTop;
  parent.focus = document.activeElement?.dataset.do;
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
    [...body.querySelectorAll('[data-do]')].find((el) => el.dataset.do === entry.focus)?.focus({ preventScroll: true });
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
