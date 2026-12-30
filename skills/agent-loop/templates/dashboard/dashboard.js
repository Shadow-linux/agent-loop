'use strict';
const $ = (s) => document.querySelector(s);
// Preferences are optional, even on file: URLs with storage disabled.
function preference(key, options) {
  try {
    const value = localStorage.getItem('loop.dashboard.' + key);
    if (options.includes(value)) return value;
  } catch {}
  return options[0];
}
function remember(key, value) {
  try {
    localStorage.setItem('loop.dashboard.' + key, value);
  } catch {}
}
const themes = { system: '跟随系统', light: '浅色', dark: '深色' };
const scheme = window.matchMedia('(prefers-color-scheme: dark)');
let theme = preference('theme', Object.keys(themes));
function applyTheme() {
  document.documentElement.dataset.theme = theme === 'system' ? (scheme.matches ? 'dark' : 'light') : theme;
}
applyTheme();
scheme.addEventListener?.('change', applyTheme);
// Navigation moves the selection background, leaving labels and hit targets in place.
const canMove = window.matchMedia('(prefers-reduced-motion: no-preference)');
function play(element, frames, duration = 210, delay = 0) {
  if (!canMove.matches || !element?.animate) return;
  element.animate(frames, { duration, delay, easing: 'cubic-bezier(.2,.75,.22,1)', fill: 'backwards' });
}
canMove.addEventListener?.('change', () => {
  if (!canMove.matches) for (const a of document.getAnimations()) a.finish();
});
const activeNav = '.navlink[aria-current=page]',
  activeView = '.switch [aria-pressed=true]';
function glide(from, selector) {
  const el = $(selector);
  if (!el || !from || !from.width || !canMove.matches) return;
  const to = el.getBoundingClientRect();
  if (!to.width) return;
  const delta = (a, b, size) => Math.round(a[size] / 2 - b[size] / 2);
  el.style.setProperty('--dx', from.x - to.x + delta(from, to, 'width') + 'px');
  el.style.setProperty('--dy', from.y - to.y + delta(from, to, 'height') + 'px');
  el.style.setProperty('--sx', String(from.width / to.width));
  el.style.setProperty('--sy', String(from.height / to.height));
}
function rememberNodes(plane) {
  const previous = new Map();
  if (canMove.matches)
    for (const el of plane.querySelectorAll('.kNode')) previous.set(el.id, el.getBoundingClientRect());
  return previous;
}
function moveNodes(plane, previous) {
  if (!previous?.size || !canMove.matches) return;
  let moving = false;
  for (const el of plane.querySelectorAll('.kNode')) {
    const old = previous.get(el.id),
      box = el.getBoundingClientRect();
    if (!old) {
      play(el, [{ opacity: 0 }, { opacity: 1 }], 180, 50);
      continue;
    }
    const dx = old.x - box.x,
      dy = old.y - box.y;
    if (Math.abs(dx) + Math.abs(dy) > 0.5) {
      moving = true;
      play(
        el,
        [
          { transform: 'translate(-50%,-50%) translate(' + dx + 'px,' + dy + 'px)' },
          { transform: 'translate(-50%,-50%)' },
        ],
        270
      );
    } else if (el.getAttribute('aria-pressed') === 'true') {
      play(
        el.querySelector('.orb'),
        [{ transform: 'scale(.87)' }, { transform: 'scale(1.055)', offset: 0.55 }, { transform: 'scale(1)' }],
        245
      );
    }
  }
  play($('#kWires'), [{ opacity: 0 }, { opacity: 1 }], moving ? 160 : 140, moving ? 98 : 0);
}

const art = {
  system: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Zm0 0v18m3-14v10m3-8v6',
  light: 'M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10ZM12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.4 1.4M17.6 17.6 19 19M5 19l1.4-1.4M17.6 6.4 19 5',
  dark: 'M20.7 13.8A9 9 0 0 1 10.2 3.3a9 9 0 1 0 10.5 10.5Z',
  kanban: 'M5 4h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2ZM7.5 8v7M12 8v4m4.5-4v9',
  check: 'm5 12 5 5 9-10',
  down: 'm6 9 6 6 6-6',
  pause: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18ZM10 9v6m4-6v6',
  block: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Zm-4 9h8',
  box: 'M4 7l8-4 8 4-8 4-8-4Zm0 0v10l8 4 8-4V7m-8 4v10',
  tree: 'M9 3h6v5H9zM12 8v4m-7 4v-4h14v4M2 16h6v5H2zM16 16h6v5h-6z',
  home: 'M3 4h7v7H3zM14 4h7v4h-7zM14 12h7v8h-7zM3 15h7v5H3z',
  task: 'M4 6l2 2 4-4m3 2h8M4 13l2 2 4-4m3 2h8M5 20h3m5 0h8',
  file: 'M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9Zm0 0v6h6M8 13h8M8 17h6',
  graph:
    'M9 6a3 3 0 1 1-6 0 3 3 0 0 1 6 0Zm12 5a3 3 0 1 1-6 0 3 3 0 0 1 6 0ZM10 19a3 3 0 1 1-6 0 3 3 0 0 1 6 0ZM6 9l1 7m1.5-8.5 6.6 2.7M9.6 17.6l6.1-4.8',
  tidy: 'm4 20 7.7-7.7M14 10l-1-4-4-1 4-1 1-3 1 3 4 1-4 1-1 4Zm5 10-.9-3.1L15 16l3.1-.9L19 12l.9 3.1L23 16l-3.1.9L19 20ZM5 12v-4m-2 2h4',
  clock: 'M3 11a9 9 0 1 1 2.6 7.5M3 4v7h6m3-4v5l3 2',
  shield: 'M12 2 4 5v6c0 5 4 9 8 11 4-2 8-6 8-11V5ZM8 12l3 3 5-6',
  cmd: 'M9 9V6a3 3 0 1 0-3 3h12a3 3 0 1 0-3-3v12a3 3 0 1 0 3-3H6a3 3 0 1 0 3 3Z',
  left: 'm15 6-6 6 6 6',
  right: 'm9 6 6 6-6 6',
  arrow: 'M4 12h16m-6-6 6 6-6 6',
  x: 'M5 5l14 14M19 5 5 19',
  search: 'M18 10a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0Zm-2.3 5.7L21 21',
  done: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM8 12l3 3 5-6',
  run: 'M12 3a9 9 0 1 1-9 9m0-4h4V4M7 8a7 7 0 0 1 4-4M10 9l5 3-5 3Z',
  link: 'M9 15l6-6M8 9l-3 3a5 5 0 0 0 7 7l3-3M9 8l3-3a5 5 0 0 1 7 7l-3 3',
  proof: 'M6 4h12v17H6Zm3 4h6m-6 4h6m-6 4h3',
  plus: 'M12 4v16M4 12h16',
  pulse: 'M2 12h5l3-9 4 18 3-9h5',
  trace: 'M4 7h4v4H4zM16 13h4v4h-4zM8 9h2a2 2 0 0 1 2 2v2a2 2 0 0 0 2 2h2m-8-6h6a2 2 0 0 0 2-2V5m-2-2h4v4h-4z',
  list: 'M3 5h1m4 0h13M3 12h1m4 0h13M3 19h1m4 0h13',
  team: 'M12 9a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM1.5 20v-1a5 5 0 0 1 5-5h3a5 5 0 0 1 5 5v1M16 5a4 4 0 0 1 0 8m1 2a5 5 0 0 1 5 5',
};
function icon(name) {
  return '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="' + art[name] + '"/></svg>';
}
document.querySelectorAll('[data-icon]').forEach((n) => (n.innerHTML = icon(n.dataset.icon)));

const data = JSON.parse($('#board-data').textContent, (_, value) =>
  typeof value === 'string' ? escaped(value) : value
);
const { needs, tasks, features = [], sources, memory, changes, relations, events } = data;
// The table and its paged trace must use the same order. File edits are only a fallback display.
const memoryChange = m => m.updatedAt || m.history.at(-1)?.[0] || (!m.note && m.date) || '';
const memoryDate = m => memoryChange(m) || m.createdAt || '';
const memoryRows = [...memory].sort((a, b) => memoryDate(b).localeCompare(memoryDate(a)));
const firstMemory = memory.find((m) => m.note && m.uses.length) || memory.find((m) => m.note) || memory[0];
const firstNode = firstMemory?.id || needs[0]?.id || tasks[0]?.id || Object.keys(sources)[0];
const entries = new Map([...needs, ...tasks, ...memory].map((x) => [x.id, x]));
const ref = (id) => entries.get(id)?.ref || sources[id]?.[0] || id;
const labelOf = (id) => ref(id) || '未关联';
const where = (path) =>
  path ? '<p class="meta mono">' + (data.source && !data.example ? data.source + '/' : '') + path + '</p>' : '';
const unique = (list) => [...new Set(list)];
// Command syntax belongs to this export. Goals and memory are shared as written.
const isHarness = data.host === 'dsh';
const clientName = isHarness ? 'DeepSeek Harness' : 'Codex';
const prefix = isHarness ? '/' : '$';
$('.legal p').textContent = '用 ' + prefix + 'loop-board 更新快照';
const cmds = [
  [
    'start',
    '开始或继续',
    '说出目标，或说“继续”。Agent 会核对实际文件，记录进展和核验依据。',
    '对照上次的笔记和实际文件，完成剩余工作并检查结果。',
    'overview',
  ],
  [
    'check',
    '检查交付',
    '对照目标检查现有成果，列出缺口与下一步。',
    '检查当前任务的验收证据，只读列出缺口。',
    'tasks',
  ],
  [
    'tidy',
    '整理项目',
    '比对项目笔记和实际文件，找出过时、重复或冲突的内容。',
    '只读预览整理建议，列出需要更新的笔记和依据。',
    'tidy',
  ],
  [
    'board',
    '打开看板',
    '从最新项目笔记生成离线快照，可以指定要查看的部分。',
    '打开项目记忆，查看规则与任务的关联。',
    'memory',
  ],
  [
    'team',
    'Loop Team',
    isHarness ? '单独发送查看状态。on 开启协作，off 关闭主动协作。并行上限由 DeepSeek Harness 管理。' :
      '单独发送查看状态。on 2 最多并发 2 个子 Agent，on 沿用 Codex 当前的并发上限，off 关闭主动协作。',
    '',
    'collaboration',
  ],
  [
    'manage',
    'Loop Manage',
    '单独发送查看子项目。加路径纳入管理，remove 加路径只解除上层关联。',
    '',
    'manage',
  ],
  [
    'maintain',
    'Loop Maintain',
    '后台定时巡检项目任务、整理项目记忆。单独发送只查状态，on 开启后先整理一次，首次默认每 6 小时，off 暂停并保留记录。',
    '',
    'maintenance',
  ],
];
document.querySelectorAll('[data-project]').forEach((el) => (el.textContent = sourceText(data.project)));
const snapshotTime = $('#snapshot-time');
const localClock = new Intl.DateTimeFormat('zh-CN', {
  year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
});
snapshotTime.textContent = localClock.format(new Date(snapshotTime.dateTime));
$('[data-root]').textContent = sourceText(data.source || '未建立项目记录');
if (data.example) {
  document.querySelectorAll('.prototype').forEach((el) => (el.textContent = '示例数据'));
  $('.legal .row').innerHTML = icon('shield') + '本地交互示例';
  $('.legal p').textContent = '仅展示示例项目，未连接 Agent 或读取本机仓库。';
}
if (data.warnings.length) {
  $('#notice').hidden = false;
  $('#notice').innerHTML =
    '<details class="callout warn"><summary>读取提示 · ' +
    data.warnings.length +
    ' 项，请核对来源</summary>' +
    data.warnings.map((w) => '<p>' + w + '</p>').join('') +
    '</details>';
}

const pages = {
  overview: ['交付概览', 'home'],
  needs: ['需求', 'file'],
  tasks: ['任务', 'task'],
  memory: ['项目记忆', 'graph'],
  tidy: ['整理预览', 'tidy'],
};
const state = {
  page: data.example ? 'memory' : 'overview',
  mem: firstMemory?.id,
  memoryPage: 0,
  memorySize: Number(preference('memorySize', ['10', '20', '50'])),
  view: 'network',
  filter: '全部',
  query: '',
  feature: '',
  layouts: {
    needs: preference('needs', ['board', 'list']),
    tasks: preference('tasks', ['board', 'list']),
  },
};

const index = new Map([tasks, needs, memory, features].map((list) => [list, new Map(list.map((row) => [row.id, row]))]));
const by = (arr, id) => index.get(arr).get(id);
const work = workIndex();
const taskGroups = new Map(),
  memoryCounts = new Map();
for (const task of tasks)
  if (task.req) {
    if (!taskGroups.has(task.req)) taskGroups.set(task.req, []);
    taskGroups.get(task.req).push(task);
  }
for (const m of memory)
  for (const id of unique([...m.uses, ...m.origin])) memoryCounts.set(id, 1 + (memoryCounts.get(id) || 0));

const badge = (s) =>
  '<span class="pill ' +
  (s === '已交付' ? 'delivered' : s === '已核验' ? 'green' : s === '有进展' ? 'blue' : 'grey') +
  '">' +
  s +
  '</span>';
const meta = (id) => '<span class="mono">' + id + '</span>';
const ico = (n, cls = '') => '<span class="bubble ' + cls + '">' + icon(n) + '</span>';
const action = (act, txt, cls = 'btn', extra = '') =>
  '<button type="button" data-do="' + act + '" class="' + cls + '" ' + extra + '>' + txt + '</button>';
function renderAppearance() {
  document.querySelectorAll('.appearance').forEach((wrapper, i) => {
    const label = '外观，当前' + themes[theme];
    wrapper.innerHTML =
      action('appearance', icon(theme), 'btn square', 'aria-expanded="false" aria-controls="theme' + i +
        '" title="' + label + '" aria-label="' + label + '"') +
      '<div class="themeMenu" role="group" aria-label="选择外观" id="theme' + i + '" hidden>' +
      Object.entries(themes).map(([key, name]) => action('theme:' + key, icon(key) + name +
        (key === theme ? icon('check') : ''), 'row', 'aria-pressed="' + (key === theme) + '"')).join('') + '</div>';
  });
}
function closeAppearance(focus = false) {
  const open = $('.appearance [aria-expanded=true]');
  if (!open) return;
  open.setAttribute('aria-expanded', 'false');
  open.nextElementSibling.hidden = true;
  if (focus) open.focus({ preventScroll: true });
}
renderAppearance();
document.addEventListener('focusin', (e) => {
  if (!e.target.closest('.appearance')) closeAppearance();
});
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeAppearance(true);
});
const heading = (name, sub, extra = '') =>
  '<div class="pagehead"><div><h1 tabindex="-1">' + name + '</h1><p>' + sub + '</p></div>' + extra + '</div>';
const nameOf = (id) =>
  by(needs, id)?.title || by(tasks, id)?.title || by(memory, id)?.name || sources[id]?.[0] || id;
const stage = (x) => x.archived && !by(memory, x.id) ? '历史 · ' + x.state : x.state;
const done = (x) => x.state === (x.archived ? '已完成' : '已核验');
const handedOff = (x) => x.note && !x.archived && x.state === '已交付';
const taskMark = (t) => done(t) ? 'done' : handedOff(t) ? 'box' : t.state === '有进展' ? 'pulse' : 'clock';
const fact = (id) => (by(needs, id) ? '需求' : sources[id]?.[1] || '记录');
const titleFor = (id) =>
  by(needs, id) ? '需求原文' : by(tasks, id) ? '任务详情' : by(memory, id) ? '记忆详情' : '记录来源';
function tile(id) {
  const t = by(tasks, id),
    m = by(memory, id),
    r = by(needs, id);
  const source = t ? stage(t) : m ? m.state : fact(id);
  const role = t ? (done(t) ? 'done' : stage(t) === '有进展' ? 'running' : '') : m ? 'done' : '';
  const mark = t
    ? taskMark(t)
    : m
      ? 'graph'
      : r
        ? 'file'
        : id.startsWith('ADR')
          ? 'shield'
          : 'proof';
  return action(
    'item:' + id,
    ico(mark, role) +
      '<span><small>' +
      (sources[id] ? '' : labelOf(id) + ' · ') +
      source +
      '</small><strong>' +
      mdInline(nameOf(id)) +
      '</strong></span>' +
      icon('right'),
    'tile'
  );
}
function anchors(list, missing) {
  return (
    '<div class="cards">' +
    (list.length ? list.map(tile).join('') : '<p class="zero">' + missing + '</p>') +
    '</div>'
  );
}
function mapView(rows) {
  if (!rows.length) return '<p class="empty muted">没有匹配的记忆脉络。</p>';
  const m = by(memory, state.mem), idx = rows.indexOf(m);
  const disabled = rows.length > 1 ? '' : ' disabled';
  return (
    '<div class="panelhead maphead spread"><div class="pair">' +
    icon('trace') +
    '<h2>记忆脉络</h2></div><div class="pager row"><span class="mono">' +
    '第 ' + (idx + 1) + ' 条，共 ' + rows.length + ' 条' +
    '</span>' +
    action('prev', icon('left'), 'btn square', 'aria-label="上一条记忆"' + disabled) +
    action('next', icon('right'), 'btn square', 'aria-label="下一条记忆"' + disabled) +
    '</div></div>' +
    '<div class="board"><svg id="wires" aria-hidden="true"></svg><div class="nodes origin"><h3><span>来自哪里</span></h3>' +
    anchors(m.origin, '暂未找到来源。') +
    '</div>' +
    '<div class="nodes center"><h3><span>记住了什么</span></h3>' +
    action(
      'item:' + m.id,
      '<span class="spread"><small>' +
        m.ref +
        ' · ' +
        m.kind +
        '</small>' +
        badge(m.state) +
        '</span><strong>' +
        mdInline(m.name) +
        '</strong><span class="descr">' +
        mdInline(m.desc) +
        '</span><span class="row pointer">查看完整内容与依据 ' +
        icon('arrow') +
        '</span>',
      'focal'
    ) +
    '</div>' +
    '<div class="nodes uses"><h3><span>影响哪些任务</span></h3>' +
    anchors(m.uses, '尚未记录任务引用。') +
    '</div></div>'
  );
}
function wires() {
  const board = $('.board');
  if (!board) return;
  const frame = board.getBoundingClientRect(),
    vertical = frame.width <= 700,
    center = $('.focal').getBoundingClientRect();
  let shapes = '';
  function connect(el, out) {
    const node = el.getBoundingClientRect();
    const x1 = (vertical ? center.left + center.width / 2 : out ? center.right : center.left) - frame.left;
    const y1 = (vertical ? (out ? center.bottom : center.top) : center.top + center.height / 2) - frame.top;
    const x2 = (vertical ? node.left + node.width / 2 : out ? node.left : node.right) - frame.left;
    const y2 = (vertical ? (out ? node.top : node.bottom) : node.top + node.height / 2) - frame.top;
    const mx = (x1 + x2) / 2,
      my = (y1 + y2) / 2;
    const path = vertical ? [x1, my, x2, my, x2, y2] : [mx, y1, mx, y2, x2, y2];
    shapes +=
      '<path d="M' +
      x1 +
      ' ' +
      y1 +
      'C' +
      path.join(' ') +
      '" stroke="var(--graph)" stroke-width="1.65" fill="none"/><circle cx="' +
      x1 +
      '" cy="' +
      y1 +
      '" r="4" fill="var(--bright)"/><circle cx="' +
      x2 +
      '" cy="' +
      y2 +
      '" r="3.5" fill="var(--graph)"/>';
  }
  board.querySelectorAll('.origin .tile').forEach((n) => connect(n, false));
  board.querySelectorAll('.uses .tile').forEach((n) => connect(n, true));
  $('#wires').innerHTML = shapes;
}
const watcher = new ResizeObserver(wires);
const search = (label) =>
  '<label class="find">' +
  icon('search') +
  '<span class="sr">' +
  label +
  '</span><input id="search" type="search" placeholder="' +
  label +
  '" autocomplete="off"></label>';
function filters(states) {
  return (
    '<div class="row filters">' +
    states.map((s) => action('filter:' + s, s, 'chip', 'aria-pressed="' + (state.filter === s) + '"')).join('') +
    '</div>'
  );
}
function tableView(arr, type) {
  const mem = type === 'memory',
    task = type === 'tasks';
  const cols = mem
    ? ['记忆', '分类', '来源', '关联任务', '记录时间']
    : task
      ? ['任务', '需求', '进度', '关联记忆', '最近记录']
      : ['需求', '进度', '任务进度', '关联记忆', '最近记录'];
  if (!data[type].length) return '<p class="empty muted">暂无' + pages[type][0] + '记录。</p>';
  if (!arr.length)
    return (
      '<div class="empty"><p>没有匹配的记录</p>' +
      action('clear', '清除筛选', 'link', 'style="margin:8px auto"') +
      '</div>'
    );
  const body = arr
    .map((x) => {
      const owners = mem ? [] : rowFeatures(x);
      const selected = mem && x.id === state.mem && state.view === 'map',
        actionName = !mem ? 'reveal:' : state.view === 'map' ? 'choose:' : 'item:';
      const links = memoryCounts.get(x.id) || 0;
      const stats = !mem && !task && reqStats(x.id);
      const values = mem
        ? [
            x.kind,
            badge(x.state),
            '<span class="linked">' + icon('link') + x.uses.length + ' 项</span>',
            actionTime(x) || '—',
          ]
        : task
          ? [x.req ? mdInline(nameOf(x.req)) : '未关联', badge(stage(x)), links + ' 条', actionTime(x) || '—']
          : [badge(stage(x)), stats.total ? stats.count + ' / ' + stats.total : '—', links + ' 条', actionTime(x) || '—'];
      const label =
        meta(x.ref) +
        '<span>' +
        mdInline(x.name || x.title) +
        (x.requirements?.length ? '<small>' + requirementCount(x) + '</small>' : '') +
        (!owners.length && x.feature ? '<small>' + x.feature + '</small>' : '') +
        (x.archived ? '<small>历史记录</small>' : '') +
        '</span>';
      return (
        '<tr data-open="' +
        actionName +
        x.id +
        '" data-active="' +
        selected +
        '"><th scope="row">' +
        (mem ? action(
          actionName + x.id,
          label,
          'cell rowbutton',
          mem && state.view === 'map' ? 'aria-pressed="' + selected + '" ' : ''
        ) : revealButton(x, label)) +
        (owners.length === 1 ? featureLink(owners[0]) : '') +
        '</th>' +
        values.map((v, i) => '<td class="nowrap" data-label="' + cols[i + 1] + '">' + v + '</td>').join('') +
        '<td>' +
        icon(mem ? 'right' : 'down') +
        '</td></tr>' + (mem ? '' : inlinePanel(x, true))
      );
    })
    .join('');
  return (
    '<table><caption class="sr">' +
    pages[type][0] +
    '记录</caption><thead><tr>' +
    cols.map((c) => '<th scope="col">' + c + '</th>').join('') +
    '<th scope="col"><span class="sr">详情</span></th></tr></thead><tbody>' +
    body +
    '</tbody></table>'
  );
}
// Index the record itself. Only list search should also match related records.
function recordTerms(x) {
  return [
    x.ref, x.title, x.feature, x.kind, x.name, x.desc, x.path, x.goal, x.rule,
    x.scope, x.files?.join(' '), x.why, x.acceptance?.join(' '),
    x.proof, x.next, x.handoff?.summary,
    ...(x.requirements || []).map(item => item.text),
    x.document?.body, x.document?.history, x.document?.proof, x.document?.delivery, x.document?.next,
    ...(x.history || []).map(([, line]) => line),
  ];
}

function filteredRows(which) {
  const all = which === 'memory' ? memoryRows : which === 'needs' ? needs : tasks;
  return all.filter((x) => {
    const s = stage(x);
    if (which !== 'memory' && state.feature && !rowFeatures(x).some((f) => f.id === state.feature)) return false;
    const allowed = state.filter === '全部' ||
      state.filter === (which === 'memory' ? s : laneOf(x, which));
    if (!allowed || !state.query.trim()) return allowed;
    if (which === 'tasks' && /^T\d+$/i.test(state.query.trim())) return x.ref === state.query.trim().toUpperCase();
    const haystack = [
      ...recordTerms(x),
      s,
      ...(which === 'memory' ? [] : workTerms(x)),
      x.req && nameOf(x.req),
      x.req && ref(x.req),
      ...[...(x.origin || []), ...(x.uses || [])].flatMap((key) => [nameOf(key), ref(key), sources[key]?.[2]]),
    ]
      .join(' ')
      .toLowerCase();
    return allowed && sourceText(haystack).includes(state.query.trim().toLowerCase());
  });
}

function memoryPager(total, pages, start) {
  if (total <= 10) return '';
  const current = state.memoryPage, size = state.memorySize;
  const visible = unique([0, current - 1, current, current + 1, pages - 1]).filter(i => i >= 0 && i < pages);
  const pageNumbers = visible.map((page, i) =>
    (i && page - visible[i - 1] > 1 ? '<span aria-hidden="true">…</span>' : '') +
    action('memoryPage:' + page, page + 1, 'btn square pageNumber',
      'aria-label="第 ' + (page + 1) + ' 页"' + (page === current ? ' aria-current="page"' : ''))
  ).join('');
  return '<div class="memPaging"><span class="small">' + (start + 1) + '–' + Math.min(total, start + size) +
    ' 条，共 ' + total + ' 条</span><label class="small">每页 <select id="memorySize" aria-label="每页记忆条数">' +
    [10, 20, 50].map(n => '<option' + (size === n ? ' selected' : '') + '>' + n + '</option>').join('') +
    '</select> 条</label>' + (pages <= 1 ? '' : '<nav aria-label="记忆列表分页">' +
      action('memoryPage:prev', icon('left'), 'btn square', 'aria-label="上一页"' + (current ? '' : ' disabled')) +
      pageNumbers +
      action('memoryPage:next', icon('right'), 'btn square', 'aria-label="下一页"' + (current < pages - 1 ? '' : ' disabled')) +
    '</nav>') + '</div>';
}

function fillTable() {
  const el = $('#table');
  if (!el) return;
  const which = state.page, filtered = filteredRows(which);
  if (which === 'memory') {
    const trace = $('#traceCard');
    if (trace) {
      watcher.disconnect();
      if (filtered.length && !filtered.includes(by(memory, state.mem))) state.mem = filtered[0].id;
      trace.innerHTML = mapView(filtered);
      if ($('.board')) {
        watcher.observe($('.board'));
        wires();
      }
    }
    const size = state.memorySize;
    const pages = Math.max(1, Math.ceil(filtered.length / size));
    state.memoryPage = Math.max(0, Math.min(pages - 1, state.memoryPage));
    const start = state.memoryPage * size;
    el.innerHTML = tableView(filtered.slice(start, start + size), which) + memoryPager(filtered.length, pages, start);
    $('#total').textContent = filtered.length;
    $('#announce').textContent = '找到 ' + filtered.length + ' 条记忆' + (pages > 1 ? '，第 ' + (state.memoryPage + 1) + ' 页，共 ' + pages + ' 页' : '');
    return;
  }
  filtered.sort((a, b) => Number(!!a.archived) - Number(!!b.archived) || (b.date || '').localeCompare(a.date || ''));
  fillWork(filtered, which);
  $('#announce').textContent = '显示 ' + filtered.length + ' 条记录';
}
function renderHistory() {
  const recorded = [], timestamps = [];
  for (const m of memory) {
    if (m.createdAt) {
      recorded.push({ date: m.createdAt, id: m.id, label: m.name, line: '创建记忆' });
    } else if (m.note && !m.history.length && m.date) {
      timestamps.push({ date: m.date, id: m.id, label: m.name, line: '文件最近修改' });
    }
    for (const [date, line] of m.history) {
      recorded.push({ date, id: m.id, label: m.name, line });
    }
  }
  const section = (title, rows) => '<section class="panel"><div class="panelhead pair"><h2>' + title +
    '</h2><span class="mini">' + rows.length + '</span></div>' +
    timeline(rows.sort((a, b) => b.date.localeCompare(a.date))) + '</section>';
  return (recorded.length || !timestamps.length ? section('记忆创建、变更与来源事件', recorded) : '') +
    (timestamps.length ? section('仅有文件时间', timestamps) : '');
}
function timeline(items) {
  if (!items.length) return '<p class="empty muted">暂无可追溯的变更记录。</p>';
  const subject = (id, label) => entries.get(id)?.note && nameOf(id) !== label ? nameOf(id) : labelOf(id);
  return (
    '<ol class="timeline">' +
    items
      .map(
        ({ date, id, label, line, evidence }) =>
          '<li>' + (timeTag(date) || '<span class="small">未标注日期</span>') +
          '<span class="dot"></span><div class="linebody">' +
          (id ? action('item:' + id, mdInline(subject(id, label) + ' · ' + label), 'event-title') : '<b>' + mdInline(label) + '</b>') +
          '<p>' +
          mdInline(line) +
          '</p>' +
          (evidence ? '<p class="proof">' + mdInline(evidence) + '</p>' : '') +
          '</div>' +
          (id ? action('item:' + id, icon('right'), 'icobtn', 'aria-label="打开 ' + labelOf(id) + '"') : '') +
          '</li>'
      )
      .join('') +
    '</ol>'
  );
}
function memView() {
  const toggle =
    '<div class="switch" role="group" aria-label="记忆视图">' +
    [
      ['network', 'graph', '图谱'],
      ['map', 'trace', '脉络'],
      ['list', 'list', '列表'],
      ['history', 'clock', '变更记录'],
    ]
      .map(([key, i, name]) =>
        action('view:' + key, icon(i) + name, 'pair', 'aria-pressed="' + (state.view === key) + '"')
      )
      .join('') +
    '</div>';
  const tips = {
    network: '共 ' + memory.length + ' 条记忆。点选节点看关联，拖动画布平移，用 ＋ 或 − 缩放。',
    map: '逐条追溯记忆的来源和关联任务，箭头切换记忆。',
    list: '按来源筛选，搜索记忆内容、变更说明或相关任务。',
    history: '按日期倒序查看变更。文件时间单独列出，方便区分规则变化与文件编辑。',
  };
  const head = (workOrigin ? action('workBack', icon('left') + '返回' + pages[workOrigin.page][0], 'link workBack') : '') +
    heading('项目记忆', tips[state.view] + ' ' + action('memoryHelp', '使用说明', 'link'), toggle);
  if (!firstNode)
    return (
      head +
      '<section class="panel empty"><h2>尚未收录项目记录</h2><p class="muted">记录需求、任务或决策后，再用 ' + prefix + 'loop-board 刷新。</p></section>'
    );
  if (state.view !== 'network' && !memory.length)
    return head + '<section class="panel empty">暂时没有项目记忆。图谱中仍能查看已有的需求、任务和证据。</section>';
  if (state.view === 'history') return head + renderHistory();
  if (state.view === 'network') return head + kShell();
  return (
    head +
    (state.view === 'map' ? '<section class="panel" id="traceCard"></section>' : '') +
    '<section class="panel" id="memoryIndex"><div class="toolbar"><div class="pair"><h2 tabindex="-1">记忆索引</h2><span class="mini" id="total"></span></div>' +
    filters(unique(['全部', ...memory.map((m) => m.state)])) +
    search('搜索规则、来源或任务') +
    '</div><div class="tableview" id="table"></div></section>'
  );
}
const reqStats = (id) => {
  const related = taskGroups.get(id) || [];
  const checked = related.filter(done).length, delivered = related.filter(handedOff).length;
  const label = by(needs, id)?.archived ? '原记录已完成任务' :
    delivered ? `已交付 ${delivered} 项 · 已核验 ${checked} 项` : '已核验任务';
  return { count: checked + delivered, total: related.length, delivered, label };
};
function progress(id) {
  const { count, total, label } = reqStats(id);
  if (!total) return '';
  return '<div class="track"><div class="spread tiny"><span>' + label +
    '</span><b>' + count + ' / ' + total + '</b></div><progress aria-label="' +
    nameOf(id) + ' ' + label + '" value="' + count + '" max="' + total + '"></progress></div>';
}

function timeTag(value) {
  if (!value) return '';
  // A calendar day has no timezone. Only convert instants normalized by the exporter.
  if (/^\d{4}-\d\d-\d\d$/.test(value)) return '<time datetime="' + value + '">' + value + '</time>';
  if (!/^\d{4}-\d\d-\d\dT.*Z$/.test(value) || !Number.isFinite(Date.parse(value))) return '';
  return '<time datetime="' + value + '" title="按本机时区显示 · ' + localClock.resolvedOptions().timeZone +
    '">' + localClock.format(new Date(value)) + '</time>';
}
function recordTimes(row) {
  const times = [];
  const add = (label, date) => { if (date) times.push([label, date]); };
  add('创建', row.createdAt);
  if (row.history) {
    add('变更', memoryChange(row));
  } else {
    add('进展', row.progressAt);
    add('交付', row.deliveredAt);
    add('核验', row.verifiedAt);
    if (![row.progressAt, row.deliveredAt, row.verifiedAt].includes(row.updatedAt)) add('更新', row.updatedAt);
    // A child's event changes the goal's order, never its own delivery or verification.
    if (!('req' in row) && row.date > (row.createdAt || '') && row.date > (row.updatedAt || ''))
      add('子任务记录', row.date);
  }
  return times;
}
function labeledTime(label, date) {
  return '<span class="recordTime">' + label + ' ' + timeTag(date) + '</span>';
}
function actionTime(row) {
  if (!row.note) return timeTag(row.history ? memoryDate(row) : row.date);
  const times = recordTimes(row);
  if (!times.length)
    return row.history && row.date ? '<span>' + timeTag(row.date) + '（文件修改）</span>' : '时间未记录';
  if (row.history) return labeledTime(...times.at(-1));
  const latest = times.filter(([label, date]) => date === row.date && label !== '创建');
  // A shared timestamp does not tell us which of two actions came last.
  return latest.length > 1 ? labeledTime('记录', row.date) : labeledTime(...(latest[0] || times[0]));
}

function projectLinks() {
  const paths = new Set(data.projectLinkSources);
  if (!paths.size) return '';
  const notes = [...memory, ...needs].filter(row => row.note && paths.has(row.path));
  if (!notes.length) return '';
  return '<section class="panel block gutter projectLinks"><details' + (notes.length <= 3 ? ' open' : '') +
    '><summary>关联项目线索 · ' + notes.length + ' 份本地笔记</summary>' +
    '<p class="small">只打开本项目的笔记。关联地址可能已变化，其他项目的进度请到原项目核对。</p>' +
    notes.map(row => action('item:' + row.id,
      '<span><strong>' + mdInline(row.name || row.title) + '</strong><span>' + row.path + '</span></span>' +
      icon('right'), 'noteLink')).join('') + '</details></section>';
}

function overview() {
  const counts = { needs: needs.length, tasks: tasks.length, memory: memory.length, tidy: changes.length };
  const stats = Object.entries(counts).map(([page, n]) =>
    action('goto:' + page, icon(pages[page][1]) + '<span>' + pages[page][0] + '</span><strong>' + n + '</strong>', 'metric')
  ).join('');

  // Multiple goals may coexist. A recent note is a reading suggestion, never the assigned job.
  const newest = (a, b) => (b.date || '').localeCompare(a.date || '');
  const notes = [...needs, ...tasks].filter((row) => row.note && !row.archived).sort(newest);
  const latest = notes.find(row => by(needs, row.id) && (row.next || row.state === '有进展')) ||
    notes.find(row => by(needs, row.id));
  const next = notes.filter((row) => row.next);
  const highlights = next.length ? next : notes.filter((row) => row.proof || row.handoff?.summary);
  const historyOnly = !notes.length && (needs.length || tasks.length);
  const links = projectLinks();
  const goal = latest
    ? '<div class="spread"><strong class="row">' + icon('file') + '目标笔记摘录</strong>' + badge(latest.state) +
      '</div><h2>' + mdInline(latest.title) + '</h2>' +
      mdBlock(clip(latest.document?.body?.split(/\n\s*\n/, 1)[0] || latest.goal || '', 360), 3) +
      (latest.requirements?.length ? '<p class="small">' + requirementCount(latest) + ' 已落实</p>' : '') +
      (latest.handoff?.summary ? '<div class="callout">' + (handedOff(latest) ? '交付记录' : '上次交付') +
        ' · ' + mdInline(resultSummary(latest)) + '</div>' : '') +
      (taskGroups.has(latest.id) ? progress(latest.id) : '') +
      action('item:' + latest.id, '查看目标与任务 ' + icon('arrow'), 'link')
    : '<div class="row">' + icon('file') + '<strong>目标笔记</strong></div>' +
      (historyOnly
        ? '<h2>已保留历史记录</h2><p>可从需求和任务页查看旧项目资料。继续工作时，让 Agent 对照原件确认还需完成什么。</p>' +
          action(needs.length ? 'goto:needs' : 'goto:tasks', (needs.length ? '查看历史需求 ' : '查看历史任务 ') + icon('arrow'), 'link')
        : links ? '<h2>本项目暂无目标</h2><p>下方有其他项目的线索。向 Agent 说明项目名称，按需核对原始记录。</p>'
        : '<h2>从一个目标开始</h2><p>直接告诉 Agent 希望交付什么。需要续接的目标和任务会随笔记出现在这里。</p>' +
          action('commands', '查看快捷命令 ' + icon('arrow'), 'link'));
  const preview = highlights.slice(0, 3).map((row) =>
    action('item:' + row.id,
      '<span><strong>' + mdInline(row.title) + '</strong><span>' +
      mdInline(row.document?.next || row.next || resultSummary(row)) + '</span></span>' + icon('right'), 'noteLink')
  ).join('');
  const sidebar = '<h2 class="row">' + icon(next.length ? 'arrow' : 'proof') +
    (next.length ? '笔记中的下一步' : '交付与核验依据') + '</h2>' +
    (next.length ? '<p class="small">按记录时间展示，可能含暂停项。具体优先级请结合当前目标判断。</p>' : '') +
    (preview || '<p>暂无相关记录。用 ' + prefix + 'loop-check 让 Agent 对照实际成果核对进展。</p>') +
    (highlights.length > 3 ? '<p class="small">显示最近 3 条，完整记录见需求和任务页。</p>' : '');
  return (
    heading('交付概览', '按项目笔记汇总。实际进度以交付物和核验依据为准。',
      action('commands', icon('cmd') + prefix + 'loop-start')) +
    '<div class="metrics">' + stats + '</div>' +
    '<div class="two"><section class="panel gutter goalSummary">' + goal +
    '</section><section class="panel gutter nextNotes">' + sidebar + '</section></div>' +
    links +
    '<section class="panel block"><div class="panelhead spread"><h2>近期记录</h2>' +
    action('goto:tasks', '全部任务 ' + icon('arrow'), 'link') + '</div>' +
    (events.length ? timeline([...events].sort(newest).slice(0, 12)) : '<p class="empty muted">暂无标明时间的更新、进展、交付或核验记录。</p>') +
    '</section>'
  );
}

Object.assign(art, {
  minus: 'M5 12h14',
  fit: 'M9 4H4v5m11-5h5v5M4 15v5h5m6 0h5v-5',
  focus: 'M12 2v4m0 12v4M2 12h4m12 0h4M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0ZM14 12a2 2 0 1 1-4 0 2 2 0 1 1 4 0Z',
});
const kTypes = { memory: '记忆', need: '需求', task: '任务', record: '证据' };

const kNodes = new Map();
const kEdges = [];
const adjacency = new Map();
const clip = (value, len = 9) => {
  const raw = Array.from(sourceText(value));
  return raw.length <= len ? value : escaped(raw.slice(0, len - 1).join('') + '…');
};
for (const [kind, list] of Object.entries({
  memory,
  need: needs,
  task: tasks,
  record: Object.keys(sources).map((id) => ({ id })),
})) {
  for (const row of list) {
    const id = row.id,
      name = nameOf(id);
    kNodes.set(id, {
      id,
      kind,
      row,
      name,
      short: clip(row.short || name, /[\u3400-\u9fff]/.test(sourceText(row.short || name)) ? 9 : 15),
    });
    adjacency.set(id, []);
  }
}
function edge(from, to, tag, back, reason, style = '') {
  const link = { from, to, tag, back, reason, style };
  kEdges.push(link);
  adjacency.get(from).push(link);
  adjacency.get(to).push(link);
}
for (const m of memory) {
  const old = !m.note;
  for (const from of m.origin)
    edge(
      from,
      m.id,
      old ? '历史依据' : '依据',
      old ? '历史参考' : '支持',
      m.why || m.desc,
      old ? 'old' : ''
    );
  for (const to of m.uses)
    edge(
      m.id,
      to,
      old ? '曾用于' : '关联任务',
      old ? '历史依据' : '引用',
      m.useEvidence?.[to] || entries.get(to).path + ' · ' + ref(to),
      old ? 'old' : ''
    );
}
for (const t of tasks) if (t.req) edge(t.req, t.id, '拆分为', '所属需求', nameOf(t.req));
for (const e of relations) edge(e.from, e.to, e.tag, e.back, e.reason, e.style);
const kState = { id: firstNode, mode: 'global', zoom: 1, loose: false };
const kNear = (id) => adjacency.get(id) || [];
const kPeer = (e, id) => (e.from === id ? e.to : e.from);
const peersOf = (id) => unique(kNear(id).map((edge) => kPeer(edge, id)));

const looseTasks = new Set(tasks.filter(t => t.archived && !kNear(t.id).length).map(t => t.id));
if (looseTasks.size === kNodes.size) kState.loose = true;
if (!kState.loose && looseTasks.has(kState.id)) kState.id = [...kNodes.keys()].find(id => !looseTasks.has(id));
const activeGraphNode = kState.id;
const kBadge = (kind, label) => '<span class="kp" data-kind="' + kind + '">' + label + '</span>';
const kObserver = new ResizeObserver(() => {
  const view = $('#kViewport');
  if (view && $('#kPlane').dataset.box !== view.clientWidth + 'x' + view.clientHeight) drawNetwork(false);
});
function kShell() {
  const toggle = ['global', 'local']
    .map((name, i) =>
      action('scope:' + name, i ? '只看关联' : '全局图', 'chip', 'aria-pressed="' + (kState.mode === name) + '"')
    )
    .join('');
  return (
    '<section class="panel network" aria-labelledby="netTitle"><div class="netTools"><h2 id="netTitle">' +
    icon('graph') +
    '记忆网络 <span class="small" id="netStats"></span></h2><div class="kTools"><div class="row filters" role="group" aria-label="显示范围">' +
    toggle +
    '</div>' +
    '<div class="netLookup"><label class="find">' +
    icon('search') +
    '<span class="sr">在图中查找节点</span><input id="kSearch" type="search" placeholder="搜索全部节点和证据" autocomplete="off" aria-controls="kHits"></label><div id="kHits" class="netHits" hidden></div></div></div></div>' +
    '<div class="kLayout"><div class="kMap"><div class="kViewport" id="kViewport" role="group" tabindex="0" aria-label="项目关系图。方向键平移，加减号缩放，0 适配全图，选择节点查看直接关联"><div class="kPlane movable" id="kPlane"></div></div>' +
    '<div class="kBottom"><div class="legend">' +
    Object.entries(kTypes)
      .map(([k, v]) => kBadge(k, v))
      .join('') +
    (memory.some((m) => !m.note) ? kBadge('old', '历史参考') : '') +
    '</div>' +
    (looseTasks.size && looseTasks.size !== kNodes.size
      ? action('loose', '', 'link loose', 'aria-controls="kViewport"') : '') +
    '<div class="zoomBar">' +
    action('zoom:out', icon('minus'), 'btn square', 'aria-label="缩小图谱"') +
    '<span id="kScale" class="mono">100%</span>' +
    action('zoom:in', icon('plus'), 'btn square', 'aria-label="放大图谱"') +
    action('zoom:reset', icon('fit'), 'btn square', 'aria-label="适配全图" title="适配全图 (0)"') +
    '</div></div></div><section id="kInspector" class="kInspector" tabindex="0" aria-label="选中节点详情"></section></div></section>'
  );
}
function kDetails() {
  const n = kNodes.get(kState.id),
    { id, row, kind } = n,
    links = kNear(id);
  const status = kind === 'record' ? sources[id][1] : kind === 'task' || kind === 'need' ? stage(row) : row.state;
  const summary =
    kind === 'record'
      ? sources[id][3]
      : row.next || (handedOff(row) && row.handoff?.summary) ||
        row.desc || row.proof || row.handoff?.summary || row.goal || '没有补充记录。';
  const linked = links
    .slice()
    .sort(
      (a, b) =>
        Number(kNodes.get(kPeer(b, id)).kind === 'memory') - Number(kNodes.get(kPeer(a, id)).kind === 'memory')
    );
  const list = linked
    .map((e) => {
      const target = kPeer(e, id),
        node = kNodes.get(target),
        rel =
          e.to === id && kind === 'memory' && ['依据', '历史依据', '观察到'].includes(e.tag)
            ? e.tag
            : e.from === id
              ? e.tag === '依据'
                ? '支持'
                : e.tag
              : e.back;
      const name = node.name;
      return (
        '<li>' +
        action(
          'pick:' + target,
          kBadge(node.kind, rel) + '<span>' + mdInline(name) + '</span>' + icon('right'),
          'rel ' + (e.style ? 'past' : ''),
          'title="' +
            (e.reason || node.name) +
            '" aria-label="' +
            rel +
            '，' +
            name +
            '，' +
            labelOf(node.id) +
            ' ' +
            node.name +
            '"'
        ) +
        '</li>'
      );
    })
    .join('');
  const inspector = $('#kInspector');
  inspector.innerHTML =
    '<div class="bio"><div class="spread metaLine"><span class="insName">' +
    kBadge(kind, kTypes[kind]) +
    (kind === 'record' ? '' : ' · ' + meta(labelOf(id))) +
    '</span>' +
    (kind === 'record' ? '<span class="mini">' + status + '</span>' : badge(status)) +
    '</div><h3>' +
    mdInline(n.name) +
    '</h3><p>' +
    mdInline(summary) +
    '</p>' +
    (kind === 'memory' && row.why ? '<p class="kWhy"><strong>原因</strong>　' + mdInline(row.why) + '</p>' : '') +
    '<div class="switchLinks">' +
    action('item:' + id, '查看详情 ' + icon('arrow'), 'link') +
    (kind === 'memory' ? action('trace:' + id, '单条脉络 ' + icon('trace'), 'link') : '') +
    '</div></div>' +
    '<h4>直接关联 <span class="mini">' +
    links.length +
    '</span></h4><ul class="links">' +
    (list || '<li class="small">还没有已确认的关联。</li>') +
    '</ul>';
  inspector.scrollTop = 0;
}
function networkStart() {
  if (looseTasks.has(kState.id)) kState.loose = true;
  kObserver.observe($('#kViewport'));
  kDetails();
  drawNetwork(true);
}
function graphSelect(id, focus = false) {
  if (!kNodes.has(id)) return;
  kState.id = id;
  if (looseTasks.has(id)) kState.loose = true;
  kState.mode = kNear(id).length ? 'local' : 'global';
  kState.zoom = 1;
  if (kNodes.get(id).kind === 'memory') state.mem = id;
  $('#kHits').hidden = true;
  $('#kSearch').value = '';
  kDetails();
  drawNetwork(true);
  play($('#kInspector .bio'), [
    { opacity: 0.25, transform: 'translateY(5px)' },
    { opacity: 1, transform: 'none' },
  ]);
  if (focus) document.getElementById('kn-' + id).focus({ preventScroll: true });
  $('#announce').textContent = '选中 ' + sourceText(nameOf(id)) + '，有 ' + kNear(id).length + ' 条直接关联。';
}
function kSearch() {
  const input = $('#kSearch'),
    query = input.value.trim().toLowerCase(),
    hits = $('#kHits');
  if (!query) { hits.hidden = true; return; }
  const nodes = Array.from(kNodes.values()).filter((n) =>
    sourceText(
      [
        labelOf(n.id),
        n.name,
        n.short,
        kTypes[n.kind],
        ...recordTerms(n.row),
        sources[n.id]?.[2] || '',
      ].join(' ')
    )
      .toLowerCase()
      .includes(query)
  );
  hits.innerHTML =
    nodes
      .map((n) =>
        action(
          'pick:' + n.id,
          kBadge(n.kind, n.kind === 'record' ? '依据' : meta(clip(labelOf(n.id), 14))) +
            '<span>' +
            mdInline(n.name) +
            '</span>',
          ''
        )
      )
      .join('') || '<p>没有匹配的节点</p>';
  hits.hidden = !query;
  $('#announce').textContent = query ? '找到 ' + nodes.length + ' 个节点' : '';
}

function kScope(mode) {
  kState.mode = mode;
  kState.zoom = 1;
  drawNetwork(true);
  $('#announce').textContent = (mode === 'global' ? '全局图，' : '只看直接关联，') + $('#netStats').textContent;
}

document.addEventListener('keydown', (e) => {
  if (e.target.id !== 'kViewport' || e.metaKey || e.ctrlKey || e.altKey) return;
  const key = { '+': 'in', '=': 'in', '-': 'out', '0': 'reset' }[e.key];
  if (key) {
    e.preventDefault();
    kZoom(key);
  }
});

document.addEventListener('wheel', (e) => {
  if (!e.target.closest('#kViewport') || !(e.ctrlKey || e.metaKey) || !e.deltaY) return;
  e.preventDefault();
  const box = $('#kViewport').getBoundingClientRect();
  kZoom(Math.exp(Math.max(-.3, Math.min(.3, -e.deltaY / 170))), e.clientX - box.left, e.clientY - box.top);
}, { passive: false });

let panning = null;
document.addEventListener('pointerdown', (e) => {
  if (!e.target.closest('.netLookup') && $('#kHits')) {
    $('#kHits').hidden = true;
  }
  if (e.target.id !== 'kPlane' || e.button !== 0 || e.pointerType === 'touch') return;
  const view = $('#kViewport');
  if (view.scrollWidth <= view.clientWidth && view.scrollHeight <= view.clientHeight) return;
  panning = { x: e.clientX + view.scrollLeft, y: e.clientY + view.scrollTop, pointer: e.pointerId };
  e.target.setPointerCapture(e.pointerId);
  e.target.classList.add('isPanning');
});
document.addEventListener('pointermove', (e) => {
  if (!panning || e.pointerId !== panning.pointer || !$('#kViewport')) return;
  $('#kViewport').scrollLeft = panning.x - e.clientX;
  $('#kViewport').scrollTop = panning.y - e.clientY;
});
document.addEventListener('lostpointercapture', (e) => {
  if (e.pointerId !== panning?.pointer) return;
  panning = null;
  $('#kPlane')?.classList.remove('isPanning');
});
document.addEventListener('input', (e) => {
  if (e.target.id === 'kSearch') kSearch();
});
document.addEventListener('keydown', (e) => {
  if (!e.target.closest('.netLookup')) return;
  const hits = $('#kHits'),
    input = $('#kSearch');
  if (e.key === 'Escape') {
    hits.hidden = true;
    input.focus();
    return;
  }
  if (hits.hidden) return;
  const found = Array.from(hits.querySelectorAll('button'));
  if (e.key === 'Enter' && e.target === input && found.length) {
    e.preventDefault();
    found[0].click();
    return;
  }
  if (!['ArrowDown', 'ArrowUp'].includes(e.key)) return;
  const i = found.indexOf(e.target) + (e.key === 'ArrowDown' ? 1 : -1);
  e.preventDefault();
  (found[i] || input).focus();
});

function tidy() {
  const list = changes
    .map(({ kind, title, issue, suggestion, id, path }) => {
      const mark = '<span><span class="small">' + kind + '</span><strong>' + title + '</strong></span>';
      return (
        '<li>' +
        (id ? action('item:' + id, mark + icon('right')) : mark) +
        '<p>' +
        issue +
        '</p>' +
        where(path || entries.get(id)?.path || sources[id]?.[2]) +
        '<div class="callout">' +
        suggestion +
        '</div></li>'
      );
    })
    .join('');
  return (
    heading(
      '整理预览',
      '笔记和历史资料中可核对的线索。请让 Agent 对照实际文件整理。',
      action('commands', icon('cmd') + prefix + 'loop-tidy')
    ) +
    '<section class="panel"><div class="panelhead spread wrap"><h2>本次发现 ' +
    changes.length +
    ' 项</h2><span class="small">未修改项目文件</span></div>' +
    (list
      ? '<ul class="reflist">' + list + '</ul>'
      : '<p class="empty muted">当前快照没有整理建议。可用 ' + prefix + 'loop-tidy 对照原始资料检查。</p>') +
    '</section>'
  );
}
const dlg = $('#detail'),
  body = $('#detailbody');
function openDetail(title, content) {
  dlg.onscroll = null;
  dlg.classList.toggle('reader', !!detailPath.length);
  dlg.querySelector('[data-do=back]').hidden = detailPath.length < 2;
  $('#dialogtitle').textContent = title;
  body.innerHTML = content;
  if (!dlg.open) dlg.showModal();
  dlg.scrollTop = 0;
  setupChapters();
  dlg.querySelector('[data-do=close]').focus({ preventScroll: true });
}
function related(ids, label) {
  return ids.length ? '<h4>' + label + '</h4>' + unique(ids).map(tile).join('') : '';
}
function memoryHelp() {
  openDetail('如何阅读项目记忆',
    '<h3>图谱里有哪些内容？</h3>' +
    '<p>这份快照收录 ' + memory.length + ' 条记忆、' + needs.length + ' 项需求、' + tasks.length + ' 项任务和 ' +
      Object.keys(sources).length + ' 份证据，共 ' + kNodes.size + ' 个节点。连线表示有记录的关系。相邻位置只帮助阅读。</p>' +
    '<p>全局图按需求和引用聚拢节点，不分页。没有关联的历史任务默认收起，可从图下方展开，搜索也能直接定位。只有这类任务时全部显示。</p>' +
    '<p>点选有关联的节点进入「只看关联」，切回「全局图」即可看全貌。拖动画布或滑动平移，按住 ⌘ 或 Ctrl 滚动缩放。聚焦画布后可用方向键、加减号和 0 还原。</p>' +
    '<h4>想找一条规则？</h4><p>「脉络」逐条显示来源与使用记录。「列表」可以筛选和翻页。「变更记录」显示明确写下的变化或来源事件，文件修改时间只作参考。</p>' +
    '<h3>记忆如何更新？</h3>' +
    '<p>目标笔记记录这次做了什么、结果如何。可以在以后复用的规则和经验才写入项目记忆。</p>' +
    '<h4>怎样判断一条记忆是否适用？</h4>' +
    '<p>从图谱查看来源和关联任务。Agent 对照最新需求、原始文件和实际结果，确认适用范围。旧资料仅供参考。</p>' +
    '<h4>记录与实际情况不一致时</h4>' +
    '<p>Agent 查明原因后修正相关笔记，保留重要的旧依据。复杂冲突或批量迁移可以由子 Agent 协助复核。</p>' +
    '<h4>怎样查看最新记录？</h4><p>用 ' + prefix + 'loop-tidy 预览整理建议，用 ' + prefix + 'loop-board 刷新快照。记忆本身不授予操作权限。</p>');
}
function itemDetail(id) {
  const t = by(tasks, id),
    m = by(memory, id),
    r = by(needs, id),
    s = sources[id],
    record = t || m || r;
  if (!record && !s) return;
  const badgeTop = record ? badge(stage(record)) : '<span class="mini">' + s[1] + '</span>';
  let html =
    '<div class="spread readMeta">' + meta(s ? '原始记录' : labelOf(id)) + badgeTop + '</div><h3>' + mdInline(nameOf(id)) + '</h3>';
  if (m) {
    html +=
      readingTimes(m) +
      readBody(m) +
      (m.why ? '<div class="callout">' + mdBlock(m.why) + '</div>' : '') +
      where(m.path) + related(m.origin, '依据') +
      taskList(m.uses.map(key => by(tasks, key)), '关联的执行任务', { memoryNote: m });
    if (m.history.length)
      html += '<h4>变更记录</h4>' + timeline(m.history.slice().sort((a, b) => b[0].localeCompare(a[0])).map(([date, label]) => ({ date, label, line: '' })));
  } else if (t) {
    html += workReading(t);
    const used = work.byTask.get(t.id) || [];
    html +=
      related(t.req ? [t.req] : [], '所属需求') +
      decisionTiles(used.filter(isDecision), '任务引用的 ADR') +
      related(used.filter((m) => !isDecision(m)).map((m) => m.id), '关联记忆');
    html += where(t.path) + where(t.detail);
    if (t.recordedState)
      html += '<p class="small">原始状态 ' + t.recordedState + (t.archived ? ' · 历史记录' : '') + '</p>';
  } else if (r) {
    html += workReading(r);
    if (r.rule)
      html +=
        '<h4>' +
        (r.state === '待确认' ? '待决定事项' : '需求依据') +
        '</h4><blockquote>' +
        mdInline(r.rule) +
        '</blockquote>';
    const group = taskGroups.get(id) || [];
    html +=
      (group.length ? progress(id) : '') +
      featureRows(rowFeatures(r), '关联功能') +
      taskList(group, '任务记录') +
      related(
        memory.filter((a) => a.origin.includes(id)).map((a) => a.id),
        '相关记忆'
      ) + where(r.path) + (r.source !== r.path ? where(r.source) : '');
  } else {
    html +=
      '<blockquote>' +
      mdBlock(s[3]) +
      '</blockquote>' +
      where(s[2]) +
      featureRows(features.filter((f) => f.path === s[2]), '所属功能') +
      related(
        memory.filter((a) => a.origin.includes(id)).map((a) => a.id),
        '关联记忆'
      );
  }
  for (const e of relations) {
    if (e.from !== id && e.to !== id) continue;
    html +=
      related([kPeer(e, id)], e.from === id ? e.tag : e.back) +
      (e.reason ? '<p class="small">' + mdInline(e.reason) + '</p>' : '');
  }
  const trace = m ? action('show:' + id, icon('trace') + '查看记忆脉络', 'btn solid') : '';
  const locate = kState.id !== id || state.page !== 'memory' || state.view !== 'network'
    ? action('locate:' + id, icon('graph') + '在图谱中定位', 'btn') : '';
  if (trace || locate) html += '<div class="row wrap detailActions">' + trace + locate + '</div>';
  openDetail(titleFor(id), html);
}
// The receiving project owns the preference. This page only offers plain commands.
const collaboration = data.collaboration || {};
const collaborationLabels = { on: '已开启', off: '已关闭', unset: '未设置', unknown: '待核对' };
const savedMode = typeof collaboration.mode === 'string' && Object.hasOwn(collaborationLabels, collaboration.mode)
  && typeof collaboration.key === 'string' && /^[a-f0-9]{16}$/.test(collaboration.key)
  ? collaboration.mode : 'unknown';
const collabTone = data.example ? 'grey' : {on: 'green', off: 'orange', unset: 'grey', unknown: 'blue'}[savedMode];
const collabBadge = $('[data-collab-mode]');
collabBadge.classList.add('pill', collabTone);
collabBadge.textContent = data.example ? '示例' : collaborationLabels[savedMode];

function collaborationPanel() {
  detailPath = [];
  const saved = savedMode === 'on';
  const limit = !isHarness && Number.isSafeInteger(collaboration.projectLimit) && collaboration.projectLimit > 0
    ? collaboration.projectLimit : null;
  const currentLimit = limit ? '项目配置上限为每个会话 ' + limit + ' 个子 Agent。' : '';
  let controls;
  if (data.example) {
    controls = '示例项目仅供预览。';
  } else if (savedMode === 'unknown') {
    controls = '请在项目会话中输入 <code>' + prefix + 'loop-team</code> 核对协作设置。';
  } else {
    controls = saved
      ? commandExample('loop-team', 'off', '关闭协作', '关闭主动协作，保留 ' + clientName + ' 的并发上限。')
      : isHarness ? commandExample('loop-team', 'on', '开启协作',
          '沿用 DeepSeek Harness 的并行上限。可在「插件 → 子智能体」中查看。')
      : commandExample('loop-team', 'on 2', '按上限开启协作', limit === 1
          ? '开启协作，保留更低的项目上限，每个会话最多 1 个子 Agent。'
          : '设置项目上限。每个会话最多同时使用 2 个子 Agent，不含主 Agent。') +
        commandExample('loop-team', 'on', '沿用 Codex 上限开启协作',
          '沿用 Codex 当前的并发上限，不修改配置。' + currentLimit);
    controls += '<p class="small">在此项目的原会话中粘贴并发送，完成后刷新页面。</p>';
  }
  openDetail('项目协作设置',
    '<section class="collabPanel"><div class="spread"><div><h3>Agent Team</h3>' +
      '<p class="small">' + data.project + ' · ' + snapshotTime.textContent + ' 快照</p></div>' +
      '<span class="pill ' + collabTone + '">' + (data.example ? '仅预览' : collaborationLabels[savedMode]) + '</span></div>' +
    (collaboration.largeGuide ? '<p class="small">项目引导较长，新会话可能只读取前一部分。请让 Agent 核对实际加载的设置。</p>' : '') +
    '<div class="collabRoles"><div>' + icon('team') + '<span>' +
      (saved ? '主 Agent 会按需委派。' + currentLimit + '并发上限以 ' + clientName + ' 实际加载为准。' :
        '开启后可按需并行调查、开发或独立复核，可能增加用量。') + '</span></div>' +
    '<div>' + icon('shield') + '<span>主 Agent 负责整合和验收。协作不可用时会说明原因并接手。</span></div></div>' +
    '<div id="collabResponse">' + controls + '</div></section>');
}

const managedProjects = data.managedProjects || [];
$('[data-managed-count]').textContent = managedProjects.length || '';
function managePanel() {
  detailPath = [];
  const index = new Map(memory.filter(row => row.note).map(row => [row.path, row.id]));
  const sameName = new Set(managedProjects.map(row => row.name)).size < managedProjects.length;
  const list = managedProjects.map(({name, source}) =>
    action('item:' + index.get(source), '<span><strong>' + name + '</strong><span>' + source +
      '</span></span>' + icon('right'), 'noteLink')).join('');
  const cmd = prefix + 'loop-manage';
  openDetail('子项目管理', '<div class="managePanel">' +
    '<h3>' + data.project + '</h3>' +
    (list ? '<p class="small">本次快照可见 ' + managedProjects.length + ' 个。点击查看上层索引，当前路径需由 Agent 核对。</p>' +
      (sameName ? '<p>有同名项目。请先用下方命令核对路径，再按路径操作。</p>' : '') +
      '<div class="managedList">' + list + '</div>' :
      '<p>未发现可显示的管理记录。普通引用不会自动纳入管理。</p>') +
    commandExample('loop-manage', '', '查看子项目', '只读查看已管理的项目和可能的候选。') +
    '<label for="childPath">子项目相对路径</label>' +
    '<input id="childPath" autocomplete="off" spellcheck="false" placeholder="./products/social-app" aria-describedby="childHint">' +
    '<p id="childHint" class="small">填写以 ./ 开头的下层路径，生成纳入和解除命令。</p>' +
    '<div id="childCommands" hidden>' +
      commandExample('loop-manage', '', '纳入管理', '在本项目索引登记，子项目保持原样。') +
      commandExample('loop-manage', '', '解除管理', '只移除本层管理关系，保留项目及历史。') +
    '</div><p class="small">复制到上层项目的 ' + clientName + ' 会话发送。此页不会写入文件，更新快照用 <code>' +
    prefix + 'loop-board</code>。</p></div>');
  // Never interpolate note text into commands or user input into markup.
  const output = $('#childCommands');
  $('#childPath').oninput = event => {
    const path = event.target.value.trim().replace(/\/+$/, '');
    const valid = path.startsWith('./') && !/[\\<>:\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]/.test(path) &&
      path.slice(2).split('/').every(part => part && part !== '.' && part !== '..');
    output.hidden = !valid;
    $('#childHint').textContent = valid ? '在上层项目会话中发送一条命令。' :
      '填写以 ./ 开头的下层路径，生成纳入和解除命令。';
    output.querySelectorAll('.prompt').forEach((row, i) => {
      row.textContent = valid ? cmd + (i ? ' remove ' : ' ') + path : '';
    });
  };
}
// Only the exporting host chooses the command prefix. Never copy snapshot values into a request.
const maintenance = data.maintenance || {};
const maintenanceStates = {
  unconfigured: ['未设置', 'grey'], active: ['已开启', 'green'], paused: ['已暂停', 'orange'],
  pending: ['待确认', 'blue'], unknown: ['待核对', 'grey'],
};
const maintenanceHost = maintenance.host === 'codex' ? 'Codex' : maintenance.host === 'dsh' ? 'DeepSeek Harness' : '';
const maintenanceState = typeof maintenance.state === 'string' && Object.hasOwn(maintenanceStates, maintenance.state)
  ? maintenance.state : 'unknown';
const [maintenanceLabel, maintenanceTone] = data.example ? ['示例', 'grey'] : maintenanceStates[maintenanceState];
const maintenanceBadge = $('[data-maintenance-state]');
const betaTag = $('.maintenanceEntry .betaTag').outerHTML;
maintenanceBadge.classList.add('pill', maintenanceTone);
maintenanceBadge.textContent = maintenanceLabel;

function maintenancePanel() {
  detailPath = [];
  const { time, scope, managedCount, suspendedCount, lastRun } = maintenance;
  const first = maintenanceState === 'unconfigured';
  const validCount = n => Number.isSafeInteger(n) && n >= 0;
  const schedule = first ? '默认每 6 小时' :
    typeof time === 'string' && /^(?:4|6|12)h$/.test(time) ? '每 ' + time.slice(0, -1) + ' 小时' :
    typeof time === 'string' && /^(?:[01]\d|2[0-3]):[0-5]\d$/.test(time) ? '每天 ' + time + '（本地时间）' : '时间待核对';
  let range = '范围待核对';
  if (first) range = '本项目及开启时确认的直接登记子项目';
  else if (scope === 'project' || (scope === 'managed' && managedCount === 0)) range = '仅本项目';
  else if (scope === 'managed') {
    const count = validCount(managedCount) ? ' ' + managedCount + ' 个' : '';
    range = '本项目及' + count + '已确认的直接登记子项目';
  }
  if (validCount(suspendedCount) && suspendedCount > 0) range += '，另有 ' + suspendedCount + ' 个子项目已停止纳入';
  const at = lastRun?.at;
  let recent = '';
  if (typeof at === 'string' && /^\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d(\.\d+)?)?(Z|[+-]\d\d:\d\d)$/.test(at)
      && Number.isFinite(Date.parse(at)) && validCount(lastRun.updated)) {
    const result = lastRun.interrupted === true
      ? '已中断 · 已记录更新 ' + lastRun.updated + ' 个项目，检查范围未确认。实际改动以笔记为准。'
      : [lastRun.inspected, lastRun.skipped].every(validCount)
        ? '检查 ' + lastRun.inspected + ' 个项目 · 更新 ' + lastRun.updated + ' 个 · 跳过 ' + lastRun.skipped + ' 个' : '';
    const label = lastRun.initial === true ? '开启后整理' : '上次巡检';
    if (result) recent = '<dt>' + label + '</dt><dd>' + timeTag(new Date(at).toISOString()) + '<br>' + result + '</dd>';
  }
  let hint = '只读核对巡检状态。';
  let change = '';
  if (maintenanceHost && maintenanceHost !== clientName) {
    hint += '请回原平台 ' + maintenanceHost + ' 核对和调整，避免重复创建。';
  } else if (maintenanceState === 'pending') {
    hint += maintenance.pauseRequested === true ? '本地已停止巡检，原平台尚未确认暂停。' :
      '平台尚未确认，请先核对原计划，避免重复创建。';
  } else if (maintenanceState === 'unknown' || (!first && !maintenanceHost)) {
    hint += '当前记录不完整，请先核对原计划。';
  } else if (maintenanceState === 'active') {
    change = commandExample('loop-maintain', 'off', '暂停巡检', '暂停巡检，保留设置和历史记录。');
  } else {
    change = commandExample('loop-maintain', 'on', first ? '开启巡检' : '恢复巡检',
      first ? '开启定时维护。已有计划会沿用原频率。' : '恢复原计划，沿用原频率。');
  }
  openDetail('定时巡检',
    '<section class="maintenancePanel"><div class="spread"><h3 class="row">Loop Maintain ' + betaTag + '</h3>' +
      '<span class="pill ' + maintenanceTone + '">' + maintenanceLabel + '</span></div>' +
    '<p>后台定时巡检项目任务、整理项目记忆。开启或恢复成功后先整理一次。</p>' +
    '<p class="small snapshot">' + snapshotTime.textContent + ' 快照，实际状态以原平台为准。</p>' +
    '<dl><dt>巡检频率</dt><dd>' + schedule +
      '，需保持 ' + (maintenanceHost || (first ? clientName : '原平台')) + ' 运行，会消耗模型用量。</dd>' +
    '<dt>' + (first ? '默认范围' : '授权范围') + '</dt><dd>' + range +
      '。<div class="small">后续新登记的子项目需另行授权。</div></dd>' + recent + '</dl>' +
    (data.example ? '<p class="small">示例项目仅供预览。</p>' :
      commandExample('loop-maintain', '', '查询巡检状态', hint) + change +
      (change ? '<p class="small">间隔可选 on 4h、on 6h、on 12h。每天定时可用 on HH:MM，如 on 08:30。</p>' : '') +
      '<p class="small">复制到本项目的 ' + clientName + ' 会话发送。看板只提供示例，不会执行命令。</p>') +
    '</section>');
}
function commandExample(name, example, label, hint = '') {
  const prompt = '<div class="prompt"><code>' + prefix + name + '</code>' + (example ? ' ' + example : '') + '</div>';
  return '<div class="commandExample">' +
    (hint ? '<div class="commandInfo">' + prompt + '<div class="small">' + hint + '</div></div>' : prompt) +
    action('copyPrompt', '复制', 'btn small', 'aria-label="复制' + label + '示例" aria-live="polite"') + '</div>';
}
async function copyPrompt(button) {
  const source = button.closest('.commandExample').querySelector('.prompt');
  button.dataset.label ||= button.textContent;
  try {
    await navigator.clipboard.writeText(source.textContent);
    button.textContent = '已复制';
  } catch {
    const range = document.createRange();
    range.selectNodeContents(source);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    button.textContent = '请手动复制';
  }
  $('#announce').textContent = button.textContent;
  clearTimeout(button.feedback);
  button.feedback = setTimeout(() => { button.textContent = button.dataset.label; }, 2000);
}
function commandList() {
  detailPath = [];
  const panels = { manage: '管理子项目', collaboration: '协作设置', maintenance: '巡检详情' };
  const marks = cmds
    .map(
      ([name, verb, desc, example, target], i) =>
        '<li><div class="spread"><div class="row"><code>' + prefix + 'loop-' +
        name +
        '</code><b>' +
        verb +
        '</b>' + (target === 'maintenance' ? betaTag : '') + '</div>' +
        (panels[target] ? action(target, panels[target] + ' ' + icon('right'), 'btn small') :
          action('demo:' + i, '查看页面 ' + icon('arrow'), 'btn small')) +
        '</div><p class="small">' +
        desc +
        '</p>' + commandExample('loop-' + name, example, verb) + '</li>'
    )
    .join('');
  openDetail(
    clientName + ' 快捷命令',
    '<h3>首次使用或升级</h3>' +
      '<p>在目标项目新开 ' + clientName + ' 会话，发送下面的示例。接入后，在同一目录说“继续”即可接手。</p>' +
      commandExample('agent-loop', '接入或更新当前项目，告诉我能用哪些命令。', '接入项目') +
      '<h4>可选快捷入口</h4>' +
      '<p>输入 <code>' + prefix + '</code> 查看已安装的技能。只装主技能也可以直接描述目标。想添加快捷入口时，可复制这句话。</p>' +
      commandExample('agent-loop', '帮我安装本版本的快捷入口。', '安装快捷入口') +
      '<p class="small">页面只提供示例和预览，不会安装或执行命令。</p><ul class="cmds">' +
      marks +
      '</ul>'
  );
}

function render(moveFocus = false) {
  const beforeNav = $(activeNav)?.getBoundingClientRect(),
    beforeView = $(activeView)?.getBoundingClientRect();
  const page = state.page;
  watcher.disconnect();
  kObserver.disconnect();
  const renderers = { memory: memView, overview, tidy, tasks: workView, needs: workView };
  const title = pages[page][0];
  $('#current').textContent = title;
  document.title = title + ' · ' + sourceText(data.project) + ' · Agent Loop';
  $('#nav').innerHTML =
    '<div class="caption">工作区</div>' +
    Object.entries(pages)
      .map(([id, [name, i]]) => {
        const counts = { memory: memory.length, tasks: tasks.length, needs: needs.length };
        const short = { overview: '概览', memory: '记忆', tidy: '整理' };
        return (
          '<a class="navlink" href="#' +
          id +
          '" ' +
          (id === page ? 'aria-current="page"' : '') +
          '>' +
          icon(i) +
          '<span>' +
          (id === 'tidy'
            ? '整理<span class="full">预览</span>'
            : short[id]
              ? '<span class="full">' + name.slice(0, -2) + '</span>' + short[id]
              : name) +
          '</span>' +
          (counts[id] ? '<span class="count">' + counts[id] + '</span>' : '') +
          '</a>'
        );
      })
      .join('');
  $('#content').innerHTML =
    renderers[page]() +
    '<p class="smallnote">' +
    icon('shield') +
    (data.example
      ? '示例项目 · 所有交互仅影响本页'
      : '离线快照 · 刷新页面只会重读此文件。用 ' + prefix + 'loop-board 获取最新记录。') +
    '</p>';
  if ($('#search')) $('#search').value = state.query;
  fillTable();
  if ($('#kViewport')) networkStart();
  glide(beforeNav, activeNav);
  glide(beforeView, activeView);
  const target = beforeView && $(activeView) ? $('.pagehead + *') : $('#content');
  if (beforeNav && (moveFocus || beforeView))
    play(
      target,
      [
        { opacity: 0.28, transform: 'translateY(6px)' },
        { opacity: 1, transform: 'none' },
      ],
      230
    );
  if (moveFocus) {
    window.scrollTo(0, 0);
    $('h1').focus({ preventScroll: true });
  }
}
function go(page, reset = true) {
  if (page !== 'memory') workOrigin = null;
  if (dlg.open) dlg.close();
  if (reset) {
    state.feature = '';
    state.filter = '全部';
    state.query = '';
    state.memoryPage = 0;
    state.view = 'network';
  }
  state.page = page in pages && Object.hasOwn(pages, page) ? page : 'memory';
  if (location.hash !== '#' + state.page) history.pushState(null, '', '#' + state.page);
  render(true);
}
function alignMemoryPage() {
  const selected = filteredRows('memory').findIndex(m => m.id === state.mem);
  state.memoryPage = selected < 0 ? 0 : Math.floor(selected / state.memorySize);
}
function choose(id, focus) {
  state.mem = id;
  alignMemoryPage();
  render();
  if (focus === 'node') {
    $('.focal').focus({ preventScroll: true });
    $('.board').scrollIntoView({ block: 'nearest' });
  } else $('.pager [data-do=' + focus + ']')?.focus({ preventScroll: true });
  $('#announce').textContent = '正在展示 ' + sourceText(nameOf(id));
}
document.addEventListener('change', (e) => {
  if (e.target.id === 'memorySize') {
    state.memorySize = Number(e.target.value);
    remember('memorySize', String(state.memorySize));
    state.memoryPage = 0;
    if (state.view === 'map') alignMemoryPage();
    fillTable();
    $('#memorySize')?.focus({ preventScroll: true });
    return;
  }
  if (e.target.id === 'featureFilter') state.feature = e.target.value;
  else if (e.target.id === 'stageFilter') state.filter = e.target.value;
  else return;
  fillTable();
});
document.addEventListener('input', (e) => {
  if (e.target.id === 'search') {
    state.query = e.target.value;
    state.memoryPage = 0;
    fillTable();
  }
});
document.addEventListener('click', (e) => {
  if (!e.target.closest('.appearance')) closeAppearance();
  const link = e.target.closest('a.navlink');
  if (link && !e.metaKey && !e.ctrlKey && !e.shiftKey) {
    e.preventDefault();
    go(link.hash.slice(1));
    return;
  }
  const control = e.target.closest('[data-do]') || (!e.target.closest('.inlineRecord') && e.target.closest('[data-open]'));
  if (!control) return;
  const [type, value] = (control.dataset.do || control.dataset.open).split(':');
  switch (type) {
    case 'toggleTasks':
    case 'toggleTask':
      toggleTasks(control);
      break;
    case 'reveal':
      revealRecord(control, value);
      break;
    case 'memoryHelp':
      detailPath = [];
      memoryHelp();
      break;
    case 'appearance': {
      const opening = control.nextElementSibling.hidden;
      closeAppearance();
      if (opening) {
        control.setAttribute('aria-expanded', 'true');
        control.nextElementSibling.hidden = false;
        control.nextElementSibling.querySelector('[aria-pressed=true]').focus({ preventScroll: true });
        play(control.nextElementSibling, [{ opacity: 0, transform: 'translateY(-5px)' }, { opacity: 1, transform: 'none' }], 150);
      }
      break;
    }
    case 'theme': {
      const wrapper = control.closest('.appearance');
      theme = value;
      remember('theme', value);
      applyTheme();
      renderAppearance();
      wrapper.firstElementChild.focus({ preventScroll: true });
      $('#announce').textContent = '外观已切换为' + themes[theme];
      break;
    }
    case 'commands':
      commandList();
      break;
    case 'collaboration':
      collaborationPanel();
      break;
    case 'manage':
      managePanel();
      break;
    case 'maintenance':
      maintenancePanel();
      break;
    case 'copyPrompt':
      copyPrompt(control);
      break;
    case 'close':
      dlg.close();
      break;
    case 'back':
      if (detailPath.length > 1) {
        detailPath.pop();
        inspectItem(detailPath.at(-1).id, true);
      }
      break;
    case 'workBack':
      history.back();
      break;
    case 'item':
      inspectItem(value);
      break;
    case 'show':
    case 'trace':
      rememberOrigin();
      state.mem = value;
      state.view = 'map';
      state.filter = '全部';
      state.query = '';
      alignMemoryPage();
      go('memory', false);
      break;
    case 'locate':
      rememberOrigin();
      kState.mode = kNear(value).length ? 'local' : 'global';
      kState.id = value;
      if (kNodes.get(value).kind === 'memory') state.mem = value;
      kState.zoom = 1;
      go('memory');
      break;
    case 'pick':
      graphSelect(value, true);
      break;
    case 'loose':
      kState.loose = !kState.loose;
      if (!kState.loose && looseTasks.has(kState.id)) {
        kState.id = activeGraphNode;
        if (by(memory, kState.id)) state.mem = kState.id;
        kDetails();
      }
      kScope('global');
      break;
    case 'scope':
      kScope(value);
      break;
    case 'zoom':
      kZoom(value);
      break;
    case 'choose':
      choose(value, 'node');
      break;
    case 'next':
    case 'prev': {
      const rows = filteredRows('memory'), i = rows.findIndex(m => m.id === state.mem);
      if (rows.length) choose(rows[(i + (type === 'next' ? 1 : -1) + rows.length) % rows.length].id, type);
      break;
    }
    case 'memoryPage': {
      state.memoryPage = value === 'next' ? state.memoryPage + 1 : value === 'prev' ? state.memoryPage - 1 : Number(value);
      fillTable();
      const title = $('#memoryIndex h2');
      title.focus({ preventScroll: true });
      $('#memoryIndex').scrollIntoView({ block: 'start' });
      break;
    }
    case 'filter':
      state.memoryPage = 0;
      state.filter = value;
      document
        .querySelectorAll('.filters button')
        .forEach((b) => b.setAttribute('aria-pressed', String(b === control)));
      fillTable();
      break;
    case 'clear':
      state.memoryPage = 0;
      state.feature = '';
      state.query = '';
      state.filter = '全部';
      render();
      $('#search').focus();
      break;
    case 'resetFeature':
      state.feature = '';
      $('#featureFilter').value = '';
      fillTable();
      $('#featureFilter').focus();
      break;
    case 'layout':
      state.layouts[state.page] = value;
      remember(state.page, value);
      render();
      $('.workSwitch [aria-pressed=true]').focus({ preventScroll: true });
      break;
    case 'view':
      if (value === 'network' && state.view === 'map') kState.id = state.mem;
      state.view = value;
      state.query = '';
      state.filter = '全部';
      state.memoryPage = 0;
      if (value === 'map') alignMemoryPage();
      render();
      $('.switch [aria-pressed=true]').focus();
      break;
    case 'goto':
      go(value);
      break;
    case 'demo':
      if (value === '3' && memory.length) kState.id = state.mem = firstMemory.id;
      go(cmds[Number(value)][4]);
      break;
  }
});
window.addEventListener('popstate', () => {
  state.feature = '';
  if (dlg.open) dlg.close();
  if (workOrigin && location.hash === workOrigin.hash) {
    restoreOrigin();
    return;
  }
  workOrigin = null;
  state.page = Object.hasOwn(pages, location.hash.slice(1))
    ? location.hash.slice(1)
    : data.example
      ? 'memory'
      : 'overview';
  state.query = '';
  state.view = 'network';
  state.filter = '全部';
  render(true);
});
window.addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault();
    commandList();
  }
});
if (Object.hasOwn(pages, location.hash.slice(1))) state.page = location.hash.slice(1);
render();
