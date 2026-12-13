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
};
function icon(name) {
  return '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="' + art[name] + '"/></svg>';
}
document.querySelectorAll('[data-icon]').forEach((n) => (n.innerHTML = icon(n.dataset.icon)));

// Encode every display string once at the HTML boundary, including quoted attributes.
// IDs are independently validated by the exporter. Free text is never a selector or URL.
const entities = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const escaped = (s) => s.replace(/[&<>"']/g, (character) => entities[character]);
const sourceText = (s) =>
  String(s).replace(
    /&(?:amp|lt|gt|quot|#39);/g,
    (token) =>
      ({
        '&amp;': '&',
        '&lt;': '<',
        '&gt;': '>',
        '&quot;': '"',
        '&#39;': "'",
      })[token]
  );
const data = JSON.parse($('#board-data').textContent, (_, value) =>
  typeof value === 'string' ? escaped(value) : value
);
const { needs, tasks, features = [], sources, memory, changes, relations, delivery: run, events } = data;
const firstMemory = memory.find((m) => m.scope && m.state === '生效中' && m.uses.length) || memory[0];
const firstNode = firstMemory?.id || needs[0]?.id || tasks[0]?.id || Object.keys(sources)[0];
const entries = new Map([...needs, ...tasks, ...memory].map((x) => [x.id, x]));
const ref = (id) => entries.get(id)?.ref || sources[id]?.[0] || id;
const labelOf = (id) => ref(id) || '未关联';
const where = (path) =>
  path ? '<p class="meta mono">' + (data.source && !data.example ? data.source + '/' : '') + path + '</p>' : '';
const unique = (list) => [...new Set(list)];
const cmds = [
  [
    'start',
    '开始或继续',
    '说出交付目标，或让 Codex 先核对上次的进度和中断现场。',
    '继续上次的工作，先检查有没有尚未回报的动作。',
    'overview',
  ],
  [
    'check',
    '检查交付',
    '核对任务、验收、阻塞和证据时效，列出缺口与下一步。',
    '检查当前任务的验收证据，只读列出缺口。',
    'tasks',
  ],
  [
    'tidy',
    '整理项目',
    '检查模板缺项、重复记录和记忆冲突，先给出可审阅的建议。',
    '整理现有记录，列出会改哪些文件，保留原文。',
    'tidy',
  ],
  [
    'board',
    '打开看板',
    '用当前项目记录生成离线看板，可以指定想查看的部分。',
    '打开项目记忆，查看规则与任务的关联。',
    'memory',
  ],
];
document.querySelectorAll('[data-project]').forEach((el) => (el.textContent = sourceText(data.project)));
$('[data-root]').textContent = sourceText(data.source || '未建立项目记录');
if (data.example) {
  document.querySelectorAll('.prototype').forEach((el) => (el.textContent = '示例数据'));
  $('.legal .row').innerHTML = icon('shield') + '本地交互示例';
  $('.legal p').textContent = '仅展示示例项目，未连接 Codex 或读取本机仓库。';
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
  view: 'network',
  filter: '全部',
  query: '',
  offline: false,
  cmd: 0,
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
  (/^(生效中|已完成|已交付|已核实|已验证)$/.test(s)
    ? 'green'
    : /^(执行中|复验中)$/.test(s)
      ? 'blue'
      : /待核|待确认|待核对|中断|受阻|未通过|未覆盖|待映射|需复验/.test(s)
        ? 'orange'
        : 'grey') +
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
const offlineTask = (x) => data.example && state.offline && x.id === run.task;
const stage = (x) => (offlineTask(x) ? '待核对' : x.state);
const done = (x) => x.state === '已完成';
const fact = (id) => (by(needs, id) ? '需求' : sources[id]?.[1] || '记录');
const titleFor = (id) =>
  by(needs, id) ? '需求原文' : by(tasks, id) ? '任务详情' : by(memory, id) ? '记忆详情' : '记录来源';
function tile(id) {
  const t = by(tasks, id),
    m = by(memory, id),
    r = by(needs, id);
  const source = t ? stage(t) : m ? m.state : fact(id);
  const role = t ? (done(t) ? 'done' : stage(t) === '执行中' ? 'running' : '') : m ? 'done' : '';
  const mark = t
    ? done(t)
      ? 'done'
      : t.state === '待执行'
        ? 'clock'
        : 'pulse'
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
      nameOf(id) +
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
function mapView() {
  const m = by(memory, state.mem),
    idx = memory.indexOf(m);
  return (
    '<section class="panel"><div class="panelhead maphead spread"><div class="pair">' +
    icon('trace') +
    '<h2>记忆脉络</h2></div><div class="pager row"><span class="mono">' +
    String(idx + 1).padStart(2, '0') +
    ' / ' +
    String(memory.length).padStart(2, '0') +
    '</span>' +
    action('prev', icon('left'), 'btn square', 'aria-label="上一条记忆"') +
    action('next', icon('right'), 'btn square', 'aria-label="下一条记忆"') +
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
        m.name +
        '</strong><span class="descr">' +
        m.desc +
        '</span><span class="row pointer">查看变更依据 ' +
        icon('arrow') +
        '</span>',
      'focal'
    ) +
    '</div>' +
    '<div class="nodes uses"><h3><span>影响哪些任务</span></h3>' +
    anchors(m.uses, '尚未记录任务引用。') +
    '</div></div></section>'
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
    ? ['记忆', '分类', '状态', '关联任务', '最近变更']
    : task
      ? ['任务', '需求', '状态', '关联记忆', '更新日期']
      : ['需求', '状态', '任务进度', '关联记忆', '更新日期'];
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
        actionName = mem && state.view === 'map' ? 'choose:' : 'item:';
      const links = memoryCounts.get(x.id) || 0;
      const related = taskGroups.get(x.id) || [],
        progress = related.length ? related.filter(done).length + ' / ' + related.length : '未拆分';
      const values = mem
        ? [
            x.kind,
            badge(x.state),
            '<span class="linked">' + icon('link') + x.uses.length + ' 项</span>',
            x.date || '—',
          ]
        : task
          ? [x.req ? nameOf(x.req) : '未关联', badge(stage(x)), links + ' 条', x.date || '—']
          : [badge(stage(x)), progress, links + ' 条', x.date || '—'];
      const label =
        meta(x.ref) +
        '<span>' +
        (x.name || x.title) +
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
        action(
          actionName + x.id,
          label,
          'cell rowbutton',
          mem && state.view === 'map' ? 'aria-pressed="' + selected + '" ' : ''
        ) +
        (owners.length === 1 ? featureLink(owners[0]) : '') +
        '</th>' +
        values.map((v, i) => '<td class="nowrap" data-label="' + cols[i + 1] + '">' + v + '</td>').join('') +
        '<td>' +
        icon('right') +
        '</td></tr>'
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
function fillTable() {
  const el = $('#table');
  if (!el) return;
  const which = state.page;
  const all = which === 'memory' ? memory : which === 'needs' ? needs : tasks;
  const filtered = all.filter((x) => {
    const s = stage(x);
    if (which !== 'memory' && state.feature && !rowFeatures(x).some((f) => f.id === state.feature)) return false;
    const allowed =
      state.filter === '全部' ||
      state.filter === s ||
      (state.filter === '历史' && which !== 'memory' && laneOf(x, which) === '历史') ||
      (state.filter === '已归档' && x.archived) ||
      (state.filter === '进行中' && !x.archived && ['执行中', '待复核', '待核对', '受阻', '部分交付'].includes(s));
    if (!allowed || !state.query.trim()) return allowed;
    if (which === 'tasks' && /^T\d+$/i.test(state.query.trim())) return x.ref === state.query.trim().toUpperCase();
    const haystack = [
      x.ref,
      x.title,
      x.feature,
      x.kind,
      x.name,
      x.desc,
      x.scope,
      x.files?.join(' '),
      x.why,
      x.path,
      x.proof,
      s,
      x.acceptance?.join(' '),
      x.next,
      x.goal,
      x.rule,
      ...(which === 'memory' ? [] : workTerms(x)),
      x.req && nameOf(x.req),
      x.req && ref(x.req),
      ...[...(x.origin || []), ...(x.uses || [])].flatMap((key) => [nameOf(key), ref(key), sources[key]?.[2]]),
    ]
      .join(' ')
      .toLowerCase();
    return allowed && sourceText(haystack).includes(state.query.trim().toLowerCase());
  });
  if (which === 'memory') {
    el.innerHTML = tableView(filtered, which);
    $('#total').textContent = filtered.length;
  } else {
    filtered.sort((a, b) => b.date.localeCompare(a.date));
    fillWork(filtered, which);
  }
  $('#announce').textContent = '显示 ' + filtered.length + ' 条记录';
}
function renderHistory() {
  const rows = memory
    .flatMap((m) => m.history.map(([date, line]) => ({ date, id: m.id, label: m.name, line })))
    .sort((a, b) => b.date.localeCompare(a.date));
  return (
    '<section class="panel"><div class="spread panelhead"><h2>项目记忆变更</h2><span class="small">按日期倒序</span></div>' +
    timeline(rows) +
    '</section>'
  );
}
function timeline(items) {
  if (!items.length) return '<p class="empty muted">暂无可追溯的变更记录。</p>';
  return (
    '<ol class="timeline">' +
    items
      .map(
        ({ date, id, label, line, evidence }) =>
          '<li><time>' +
          (date ? localTime(date) : '未标注日期') +
          '</time><span class="dot"></span><div class="linebody">' +
          (id ? action('item:' + id, labelOf(id) + ' · ' + label, 'event-title') : '<b>' + label + '</b>') +
          '<p>' +
          line +
          '</p>' +
          (evidence ? '<p class="proof">' + evidence + '</p>' : '') +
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
  const head = (workOrigin ? action('workBack', icon('left') + '返回' + pages[workOrigin.page][0], 'link workBack') : '') +
    heading('项目记忆', '追溯每条记忆的依据和使用记录。 ' + action('memoryHelp', '记忆如何更新？', 'link'), toggle);
  if (!firstNode)
    return (
      head +
      '<section class="panel empty"><h2>尚未收录项目记录</h2><p class="muted">记录需求、任务或决策后，再用 $loop-board 刷新。</p></section>'
    );
  if (state.view === 'map' && !memory.length)
    return head + '<section class="panel empty">还没有可以追溯的项目记忆。</section>';
  if (state.view === 'history') return head + renderHistory();
  if (state.view === 'network') return head + kShell();
  return (
    head +
    (state.view === 'map' ? mapView() : '') +
    '<section class="panel"><div class="toolbar"><div class="pair"><h2>记忆索引</h2><span class="mini" id="total"></span></div>' +
    filters(['全部', '生效中', '待核实', '已替代', ...(memory.some((m) => m.state === '已停用') ? ['已停用'] : [])]) +
    search('搜索规则、来源或任务') +
    '</div><div class="tableview" id="table"></div></section>'
  );
}
const reqStats = (id) => {
  const related = taskGroups.get(id) || [];
  return [related.filter(done).length, related.length];
};
function progress(id, plain = false) {
  const [n, total] = reqStats(id);
  return (
    '<div class="track"><div class="spread tiny"><span>' +
    (plain ? '进度' : '已完成任务') +
    '</span><b>' +
    n +
    ' / ' +
    total +
    '</b></div><progress aria-label="' +
    nameOf(id) +
    '已完成任务" value="' +
    n +
    '" max="' +
    total +
    '"></progress></div>'
  );
}

function localTime(value) {
  if (!/^\d{4}-\d\d-\d\dT/.test(value)) return value;
  const d = new Date(value);
  if (!Number.isFinite(+d)) return value;
  return d.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  });
}
function overview() {
  const current =
    by(tasks, run.task) ||
    (run.feature && tasks.find((t) => t.feature === run.feature && !t.archived && t.state === '执行中'));
  const waiting = needs.find(
    (r) => r.state === '待确认' && run.feature && r.features?.includes(run.feature) && run.status === 'needs-human'
  );
  const risks = unique([
    ...(run.risks || []),
    ...tasks.filter((t) => !t.archived && t.state === '受阻').map((t) => t.ref + ' · ' + (t.next || t.title)),
  ]);
  const hold = ['blocked', 'needs-human', 'exhausted', 'in-flight'].includes(run.status) ||
    (!run.next && data.warnings.length);
  const off = state.offline;
  const next = off
    ? '最后一次回报还未收到，请先核对现场。'
    : run.next || data.warnings[0] ||
      (data.source ? '在需求与任务中选择工作，核对当前授权。' : '在 Codex 中说出项目目标，先了解当前项目。');
  const selected = current ? current.id : '';
  const recent = [...events];
  if (off)
    recent.unshift({
      date: '模拟中断',
      id: selected,
      label: '执行信号中断',
      line: '尚无最终回报，需要核对现场，不能直接重派。',
    });
  const stats = Object.entries({
    needs: ['需求', needs.length],
    tasks: ['任务', tasks.length],
    memory: ['项目记忆', memory.length],
    tidy: ['整理建议', changes.length],
  })
    .map(([page, [label, n]]) =>
      action(
        'goto:' + page,
        icon(pages[page][1]) + '<span>' + label + '</span><strong>' + n + '</strong>',
        'metric'
      )
    )
    .join('');
  const budget =
    run.budget && run.revision
      ? '<p class="small">本轮执行 ' +
        run.budget.steps +
        ' / ' +
        run.budget.max_steps +
        ' 步 · 已修复 ' +
        run.budget.repairs +
        ' / ' +
        run.budget.max_repairs +
        ' 次</p>'
      : '';
  const status = off
    ? '执行状态待核对'
    : !run.label && data.warnings.length
      ? '记录待核对'
      : run.label || (data.source ? '暂无可核实的活动交付' : '尚未建立项目记录');
  const outcomes = run.outcomes || [];
  const covered = outcomes.filter((x) => x.state === 'verified').length;
  const acceptance = outcomes.length
    ? '<section class="panel block"><div class="panelhead spread"><h2>' +
      (run.status === 'cancelled' ? '已撤销的验收项' : '当前验收') + '</h2><span class="small">' +
      covered +
      ' / ' +
      outcomes.length +
      ' 项已验证</span></div><ul class="reflist">' +
      outcomes
        .map(
          (x) =>
            '<li><div class="spread"><strong>' +
            x.id +
            ' · ' +
            x.title +
            '</strong>' +
            badge(x.label) +
            '</div>' +
            (x.evidence ? '<p>' + x.evidence + '</p>' : '') +
            x.tasks
              .map((id) => action('item:' + id, labelOf(id) + ' · ' + nameOf(id) + icon('right'), 'link'))
              .join('') +
            '</li>'
        )
        .join('') +
      '</ul></section>'
    : '';
  const handoff = by(needs, run.need)?.handoff;
  const taskPanel = current
    ? '<div class="spread">' +
      meta([current.feature, ref(current.id)].filter(Boolean).join(' · ')) +
      badge(stage(current)) +
      '</div><h2>' +
      current.title +
      '</h2><p>' +
      (off ? '最后一步的结果未知。' : current.proof || '尚无验证记录。') +
      '</p>' +
      (current.req ? progress(current.req) : '') +
      action('item:' + current.id, '查看执行依据 ' + icon('arrow'), 'link')
    : '<div class="row">' +
      icon('task') +
      '<strong>交付目标</strong></div><h2>' +
      (run.feature || (run.need ? nameOf(run.need) : hold ? '当前功能待核对' : '当前工作')) +
      '</h2><p>' +
      (run.need
        ? handoff?.summary || (run.status === 'verified' ? '各项结果已验证，等待整体复核。' : run.label)
        : run.goal || '暂时没有已确认的执行目标。') +
      '</p>' +
      (handoff?.artifacts?.length
        ? '<p class="small" style="overflow-wrap:anywhere">' + handoff.artifacts.join(' · ') + '</p>' : '') +
      (run.need ? action('item:' + run.need, '查看交付详情 ' + icon('arrow'), 'link')
                : action('goto:tasks', '查看任务 ' + icon('arrow'), 'link'));
  const intervention = risks.length
    ? '<h2>需要核对</h2>' + risks.map((s) => '<p class="callout warn">' + s + '</p>').join('')
    : waiting
      ? '<h2>需要你决定</h2><div class="callout warn"><b>' +
        ref(waiting.id) +
        ' · ' +
        waiting.title +
        '</b><p>' +
        (waiting.rule || waiting.goal || '等待需求确认。') +
        '</p></div>' +
        action('item:' + waiting.id, '查看原始需求 ' + icon('arrow'), 'link')
      : '<h2>下一步</h2><p>' +
        next +
        '</p>' +
        budget +
        action('goto:tidy', '查看整理建议 ' + icon('arrow'), 'link');
  const log = recent.length
    ? timeline(recent)
    : '<p class="empty muted">暂无本轮执行回报。已记录的历史工作可在任务页查看。</p>';
  return (
    heading(
      '交付概览',
      data.project + (run.updated ? ' · 最近记录 ' + localTime(run.updated) : ''),
      action('commands', icon('cmd') + '$loop-start')
    ) +
    '<div class="metrics">' +
    stats +
    '</div>' +
    (data.migration?.counts ? '<p class="small">' + icon('clock') + ' 历史索引 · ' +
      (data.migration.status === 'current' ? '与原始记录一致' : '资料已变化，请核对') + ' · ' +
      data.migration.counts.tasks + ' 项任务，' + data.migration.counts.memory + ' 条记忆。仅统计原始记录一次。</p>' : '') +
    '<div class="statusstrip ' +
    (off || hold ? 'cold' : '') +
    '">' +
    icon('pulse') +
    '<div class="copy"><b>' +
    status +
    '</b><p class="small">' +
    (run.outcomes?.length ? '验收已验证 ' + covered + ' / ' + outcomes.length + ' 项' : '') +
    (off || hold || risks.length || waiting
      ? (run.outcomes?.length ? ' · ' : '') + next
      : run.outcomes?.length
        ? ''
        : run.action || '仅展示本地记录，未启动执行。') +
    '</p></div>' +
    (data.example ? action('offline', off ? '演示恢复信号' : '模拟执行中断') : '') +
    '</div>' +
    '<div class="two"><section class="panel gutter">' +
    taskPanel +
    '</section><section class="panel gutter"><div class="row">' +
    icon('shield') +
    '<strong>交付检查</strong></div>' +
    intervention +
    '</section></div>' +
    acceptance +
    '<section class="panel block"><div class="panelhead spread"><h2>最近执行记录</h2>' +
    action('goto:tasks', '全部任务 ' + icon('arrow'), 'link') +
    '</div>' +
    log +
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
      short: row.short || clip(name, /[\u3400-\u9fff]/.test(sourceText(name)) ? 9 : 15),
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
  const old = ['已替代', '已停用'].includes(m.state),
    draft = m.state === '待核实';
  for (const from of m.origin)
    edge(
      from,
      m.id,
      by(memory, from)?.successor === m.id ? '更新为' : old ? '历史依据' : draft ? '观察到' : '依据',
      by(memory, from)?.successor === m.id ? '前一版本' : old ? '历史规则' : draft ? '待核实' : '支持',
      m.why || m.desc,
      old ? 'old' : draft ? 'draft' : ''
    );
  for (const to of m.uses)
    edge(
      m.id,
      to,
      old ? '曾用于' : entries.get(to).validates ? '用于验证' : '关联任务',
      old ? '历史依据' : '引用',
      m.useEvidence?.[to] || entries.get(to).path + ' · ' + ref(to),
      old ? 'old' : draft ? 'draft' : ''
    );
}
for (const t of tasks) if (t.req) edge(t.req, t.id, '拆分为', '所属需求', nameOf(t.req));
for (const e of relations) edge(e.from, e.to, e.tag, e.back, e.reason, e.style);
const kState = { id: firstNode, mode: 'global', zoom: 1, custom: false };
const kNear = (id) => adjacency.get(id) || [];
const kPeer = (e, id) => (e.from === id ? e.to : e.from);
const peersOf = (id) => unique(kNear(id).map((edge) => kPeer(edge, id)));

// Traverse each component from a well-connected node. Stable slots keep unrelated
// nodes still when the inspector changes, including on repeated offline exports.
function componentOrder() {
  const seen = new Set(),
    order = [];
  const ranked = Array.from(kNodes.keys()).sort((a, b) => kNear(b).length - kNear(a).length);
  for (const start of ranked) {
    if (seen.has(start)) continue;
    const queue = [start];
    seen.add(start);
    for (let i = 0; i < queue.length; i++) {
      const id = queue[i];
      order.push(id);
      for (const next of peersOf(id))
        if (!seen.has(next)) {
          seen.add(next);
          queue.push(next);
        }
    }
  }
  return order;
}

const stableOrder = componentOrder();
const orderIndex = new Map(stableOrder.map((id, i) => [id, i]));
// Keep every node searchable, but bound DOM and routing work even on large archives.
const pageSize = 63;
function graphPage(id, local, peers) {
  const all = local ? peers : stableOrder.filter((key) => key !== id);
  const pages = Math.max(1, Math.ceil(all.length / pageSize));
  kState.page = Math.max(0, Math.min(pages - 1, kState.page || 0));
  const ids = [id, ...all.slice(kState.page * pageSize, (kState.page + 1) * pageSize)];
  const shown = new Set(ids);
  const edges = (local ? kNear(id) : kEdges).filter((e) => shown.has(e.from) && shown.has(e.to));
  const bar = $('#kPages');
  bar.hidden = pages === 1;
  bar.querySelector('span').textContent = kState.page + 1 + ' / ' + pages;
  bar.querySelector('[data-do="slice:prev"]').disabled = kState.page === 0;
  bar.querySelector('[data-do="slice:next"]').disabled = kState.page + 1 === pages;
  return { ids, edges, total: all.length + 1 };
}
function dimensions(width, height, ids, local) {
  const count = ids.length;
  if (count <= 9) {
    const w = local ? Math.max(width, count > 7 ? 280 : 256) : Math.max(width, 580);
    const h = local ? height : Math.max(height, 478);
    const order = local ? ids : [...ids].sort((a, b) => orderIndex.get(a) - orderIndex.get(b));
    const points = new Map();
    for (const [i, id] of order.entries()) {
      if (!i) {
        points.set(id, [w / 2, h / 2 - 8]);
        continue;
      }
      const angle = (count === 2 ? Math.PI : -Math.PI / 2) + ((i - 1) * Math.PI * 2) / (count - 1);
      const rx = Math.min(w * 0.388, w / 2 - (w < 450 ? 39 : 75)),
        ry = h * 0.375;
      points.set(id, [w / 2 + Math.cos(angle) * rx, h / 2 - 9 + Math.sin(angle) * ry]);
    }
    return { width: w, height: h, points };
  }
  // Start high-degree records near the middle. Place each following node near
  // the centroid of its existing neighbours, keeping a free label slot beneath.
  const columns = Math.ceil(Math.sqrt(count * 1.3)),
    rows = Math.ceil(count / columns);
  const w = Math.max(width, columns * 130),
    h = Math.max(height, rows * 116);
  const slots = [];
  for (let r = 0; r < rows; r++)
    for (let c = 0; c < columns; c++) {
      const x = ((c + 0.5 + (r % 2 ? 0.1 : -0.1)) * w) / columns;
      const y = ((r + 0.41 + Math.sin(c * 2.3 + r) * 0.106) * h) / rows;
      slots.push([x, y]);
    }
  const order = local ? ids : [...ids].sort((a, b) => orderIndex.get(a) - orderIndex.get(b));
  const points = new Map();
  for (const id of order) {
    const near = peersOf(id)
      .filter((key) => points.has(key))
      .map((key) => points.get(key));
    const center = near.length
      ? [0, 1].map((i) => near.reduce((sum, p) => sum + p[i], 0) / near.length)
      : [w / 2, h / 2];
    const cost = ([x, y]) => Math.hypot((x - center[0]) * 0.78, y - center[1]);
    let best = 0;
    for (let j = 1; j < slots.length; j++) if (cost(slots[j]) < cost(slots[best])) best = j;
    points.set(id, slots.splice(best, 1)[0]);
  }
  return { width: w, height: h, points };
}
// Pick a short curve that avoids unrelated node centres. The search is deterministic.
function curve(p, q, points, ux, uy, zoom, w, h) {
  const dx = q.x - p.x,
    dy = q.y - p.y,
    length = Math.hypot(dx, dy) || 1;
  const obstacles = [];
  for (const other of Object.values(points)) {
    if (other === p || other === q) continue;
    const x = other.x - p.x,
      y = other.y - p.y,
      t = (x * ux + y * uy) / length;
    if (t <= 0 || t >= 1) continue;
    obstacles.push([y * ux - x * uy, 2 * t * (1 - t), other.r + 10]);
  }
  let pick = 0,
    score = Infinity;
  for (const b of [0, 54, -54, 96, -96, 154, -154, 220, -220]) {
    const bend = b * zoom;
    const mx = (p.x + q.x) / 2 - uy * bend,
      my = (p.y + q.y) / 2 + ux * bend;
    if (mx < 6 || mx > w - 6 || my < 8 || my > h - 8) continue;
    const bad = obstacles.reduce((sum, [d, k, r]) => sum + Math.max(0, r - Math.abs(d - k * bend)), 0);
    if (!bad) return bend;
    if (bad < score) {
      score = bad;
      pick = bend;
    }
  }
  return pick;
}
const kBadge = (kind, label) => '<span class="kp" data-kind="' + kind + '">' + label + '</span>';
const kObserver = new ResizeObserver(() => {
  if ($('#kViewport')) drawNetwork(false);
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
    '<span class="sr">在图中查找节点</span><input id="kSearch" type="search" placeholder="查找记忆、任务或需求" autocomplete="off" aria-controls="kHits"></label><div id="kHits" class="netHits" hidden></div></div></div></div>' +
    '<div class="kLayout"><div class="kMap"><div class="kViewport" id="kViewport" role="group" tabindex="0" aria-label="项目关系图，可用方向键平移，选择节点后查看直接关联"><div class="kPlane" id="kPlane"></div></div>' +
    '<div class="kBottom"><div class="legend">' +
    Object.entries(kTypes)
      .map(([k, v]) => kBadge(k, v))
      .join('') +
    kBadge('old', '历史或待核实') +
    '</div>' +
    '<div class="row" id="kPages" hidden>' +
    action('slice:prev', icon('left'), 'btn square', 'aria-label="图谱上一组"') +
    '<span class="mono"></span>' +
    action('slice:next', icon('right'), 'btn square', 'aria-label="图谱下一组"') +
    '</div><div class="zoomBar">' +
    action('zoom:out', icon('minus'), 'btn square', 'aria-label="缩小图谱"') +
    '<span id="kScale" class="mono">100%</span>' +
    action('zoom:in', icon('plus'), 'btn square', 'aria-label="放大图谱"') +
    action('zoom:reset', icon('fit'), 'btn square', 'aria-label="还原图谱" title="还原图谱"') +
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
      : row.desc ||
        row.goal ||
        (offlineTask(row) ? '本轮复验中断，等待核对。' : row.proof || row.next || '没有补充记录。');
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
      const name = node.kind === 'task' ? node.short : node.name;
      return (
        '<li>' +
        action(
          'pick:' + target,
          kBadge(node.kind, rel) + '<span>' + name + '</span>' + icon('right'),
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
    n.name +
    '</h3><p>' +
    summary +
    '</p>' +
    (kind === 'memory' && row.why ? '<p class="kWhy"><strong>原因</strong>　' + row.why + '</p>' : '') +
    (kind === 'memory' && row.scope ? '<p class="small">' + row.kind + ' · ' + scopeOf(row) + '</p>' : '') +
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
  if (!kState.custom) kState.mode = $('#kViewport').clientWidth < 605 || kNodes.size > 64 ? 'local' : 'global';
  kObserver.observe($('#kViewport'));
  kDetails();
  drawNetwork(true);
}
function graphSelect(id, focus = false) {
  if (!kNodes.has(id)) return;
  kState.id = id;
  kState.page = 0;
  if (kNodes.get(id).kind === 'memory') state.mem = id;
  $('#kHits').hidden = true;
  $('#kSearch').value = '';
  kDetails();
  drawNetwork(true);
  play($('#kInspector .bio'), [
    { opacity: 0.25, transform: 'translateY(5px)' },
    { opacity: 1, transform: 'none' },
  ]);
  if (focus) $('#kn-' + id).focus({ preventScroll: true });
  $('#announce').textContent = '选中 ' + sourceText(nameOf(id)) + '，有 ' + kNear(id).length + ' 条直接关联。';
}
function kSearch() {
  const input = $('#kSearch'),
    query = input.value.trim().toLowerCase(),
    hits = $('#kHits');
  const nodes = Array.from(kNodes.values()).filter((n) =>
    sourceText(
      [
        labelOf(n.id),
        n.name,
        n.short,
        n.row.feature || '',
        kTypes[n.kind],
        n.row.desc || '',
        n.row.kind || '',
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
            n.name +
            '</span>',
          ''
        )
      )
      .join('') || '<p>没有匹配的节点</p>';
  hits.hidden = !query;
  $('#announce').textContent = query ? '找到 ' + nodes.length + ' 个节点' : '';
}

function drawNetwork(reveal) {
  const view = $('#kViewport'),
    plane = $('#kPlane');
  if (!view || view.clientWidth < 1) return;
  const previous = reveal ? rememberNodes(plane) : null;
  const id = kState.id;
  if (!kState.custom) kState.mode = view.clientWidth < 605 || kNodes.size > 64 ? 'local' : 'global';
  const local = kState.mode === 'local',
    near = kNear(id),
    peers = peersOf(id);
  const { ids, edges, total } = graphPage(id, local, peers),
    zoom = kState.zoom;
  const width = view.clientWidth,
    height = view.clientHeight;
  const layout = dimensions(width, height, ids, local);
  const w = Math.round(layout.width * zoom),
    h = Math.round(layout.height * zoom);
  const narrow = w < 480,
    roomy = w > 1060;
  plane.classList.toggle('movable', w > width || h > height);
  plane.style.width = w + 'px';
  plane.style.height = h + 'px';
  const points = {};
  let html = '<svg aria-hidden="true" id="kWires"></svg>';
  for (const [i, key] of ids.entries()) {
    const n = kNodes.get(key),
      [x, y] = layout.points.get(key).map((v) => v * zoom);
    const level = key === id ? 'chosen' : peers.includes(key) ? 'neighbor' : 'other';
    const status = n.kind === 'record' ? sources[key][1] : stage(n.row);
    const size = Math.round(
      (key === id
        ? narrow
          ? 39
          : roomy
            ? 58
            : 50
        : n.kind === 'memory'
          ? roomy
            ? 44
            : narrow
              ? 31
              : 36
          : level === 'neighbor'
            ? roomy
              ? 36
              : 30
            : roomy
              ? 28
              : 24) * Math.min(1.25, Math.sqrt(zoom))
    );
    const label =
      level === 'other' && n.kind !== 'memory'
        ? w >= 820 || zoom > 1
          ? n.short
          : clip(labelOf(key), 8)
        : n.short;
    const mark =
      n.kind === 'memory'
        ? ['已替代', '已停用'].includes(status)
          ? 'clock'
          : status === '待核实'
            ? 'search'
            : 'graph'
        : n.kind === 'task'
          ? status === '执行中'
            ? 'pulse'
            : done(n.row)
              ? 'done'
              : 'task'
          : n.kind === 'need'
            ? 'file'
            : key.startsWith('ADR')
              ? 'shield'
              : 'proof';
    points[key] = { x, y, r: size / 2 + (i === 0 ? 3 : 0) };
    const attrs =
      'id="kn-' +
      key +
      '" style="left:' +
      x +
      'px;top:' +
      y +
      'px;--diam:' +
      size +
      'px" data-level="' +
      level +
      '" data-kind="' +
      n.kind +
      '" data-status="' +
      status +
      '" aria-pressed="' +
      (i === 0) +
      '" title="' +
      (n.kind === 'record' ? '' : labelOf(key) + ' · ') +
      n.name +
      '" aria-label="' +
      kTypes[n.kind] +
      ' ' +
      labelOf(key) +
      ' ' +
      n.name +
      '，' +
      status +
      '"';
    html += action(
      'pick:' + key,
      '<span class="orb">' + icon(mark) + '</span><span class="kLabel">' + label + '</span>',
      'kNode',
      attrs
    );
  }
  const wasFocused = document.activeElement?.id;
  plane.innerHTML = html;
  const collides = (x, y, a, b, items) =>
    items.some((k) => Math.abs(x - k.x) < a + k.a + 2 && Math.abs(y - k.y) < b + k.b + 2);
  const spots = Object.values(points).map((p) => ({ x: p.x, y: p.y, a: p.r + 1, b: p.r + 1 }));
  for (const key of ids) {
    const point = points[key],
      label = $('#kn-' + key + ' .kLabel');
    if (narrow && label.textContent.length > 7 && key !== id)
      label.textContent = label.textContent.slice(0, 6) + '…';
    let a = label.offsetWidth / 2,
      b = label.offsetHeight / 2;
    const gap = point.r + b + (key === id ? 9 : 5);
    let x = Math.max(a + 6, Math.min(w - a - 6, point.x));
    let y = point.y + gap;
    if (y + b > h - 3 || collides(x, y, a, b, spots)) y = point.y - gap;
    if (y - b < 2 || collides(x, y, a, b, spots)) {
      if (key !== id && !peers.includes(key)) {
        label.textContent = sourceText(clip(labelOf(key), 7));
        a = label.offsetWidth / 2;
      }
      y = Math.max(b + 2, Math.min(h - b - 2, point.y + gap));
    }
    if (collides(x, y, a, b, spots)) {
      const choices = [
        [point.x, point.y - gap],
        [point.x - point.r - a - 6, point.y],
        [point.x + point.r + a + 6, point.y],
        [point.x - a * 0.64, point.y + gap],
        [point.x + a * 0.64, point.y + gap],
        [point.x - a * 0.64, point.y - gap],
        [point.x + a * 0.64, point.y - gap],
      ];
      for (const [xx, yy] of choices) {
        if (xx - a >= 3 && xx + a < w - 3 && yy - b >= 3 && yy + b < h - 3 && !collides(xx, yy, a, b, spots)) {
          x = xx;
          y = yy;
          break;
        }
      }
    }
    label.style.left = 22 + x - point.x - a + 'px';
    label.style.top = 22 + y - point.y - b + 'px';
    const n = kNodes.get(key);
    label.parentElement.setAttribute(
      'aria-label',
      label.textContent +
        '，' +
        kTypes[n.kind] +
        ' ' +
        sourceText(labelOf(n.id)) +
        '，' +
        sourceText(n.name) +
        '，' +
        label.parentElement.dataset.status
    );
    spots.push({ x, y, a, b });
  }
  let lines = '',
    tags = '';
  const colors = ['var(--graph)', 'var(--past)', 'var(--faint)', 'var(--trace)'];
  const defs = colors
    .map(
      (color, i) =>
        '<marker id="kar' +
        i +
        '" markerWidth="7" markerHeight="7" refX="6.5" refY="3.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0 7 3.5 0 7Z" fill="' +
        color +
        '"/></marker>'
    )
    .join('');
  for (const edge of edges.slice().sort((a, b) => Number(near.includes(a)) - Number(near.includes(b)))) {
    const { from, to } = edge,
      focus = near.includes(edge);
    const p = points[from],
      q = points[to];
    const d = Math.hypot(q.x - p.x, q.y - p.y) || 1,
      ux = (q.x - p.x) / d,
      uy = (q.y - p.y) / d;
    const sx = p.x + ux * (p.r + 1),
      sy = p.y + uy * (p.r + 1),
      tx = q.x - ux * (q.r + 3),
      ty = q.y - uy * (q.r + 3);
    const bend = local && ids.length <= 9 ? 0 : curve(p, q, points, ux, uy, zoom, w, h);
    const cx = (sx + tx) / 2 - uy * bend,
      cy = (sy + ty) / 2 + ux * bend;
    const ci = (focus ? 0 : 2) + (edge.style ? 1 : 0);
    lines +=
      '<path class="wire" marker-end="url(#kar' +
      ci +
      ')" stroke="' +
      colors[ci] +
      '" stroke-width="' +
      (focus ? 1.9 : 1.2) +
      '" opacity="' +
      (focus ? 1 : 0.83) +
      '" ' +
      (edge.style ? 'stroke-dasharray="5 5"' : '') +
      ' fill="none" d="M' +
      sx +
      ' ' +
      sy +
      ' Q' +
      cx +
      ' ' +
      cy +
      ' ' +
      tx +
      ' ' +
      ty +
      '"/>';
    if (!focus) continue;
    const text = edge.tag,
      a = text.length * (w > 1090 ? 6.3 : 5.6) + 6,
      b = 10;
    for (const t of [0.5, 0.38, 0.66, 0.28, 0.75]) {
      const u = 1 - t;
      const x = u * u * sx + 2 * u * t * cx + t * t * tx,
        y = u * u * sy + 2 * u * t * cy + t * t * ty;
      if (x < a + 2 || x > w - a - 2 || y < b + 2 || y > h - b - 2 || collides(x, y, a, b, spots)) continue;
      const tone = edge.style ? 'var(--doubt)' : 'var(--pine)',
        bg = edge.style ? 'var(--gold)' : 'var(--mint)';
      tags +=
        '<g transform="translate(' +
        x +
        ' ' +
        y +
        ')"><rect x="-' +
        a +
        '" y="-10" width="' +
        2 * a +
        '" height="20" rx="5" fill="' +
        bg +
        '"/><text class="edgeTag" fill="' +
        tone +
        '">' +
        text +
        '</text></g>';
      spots.push({ x, y, a, b });
      break;
    }
  }
  $('#kWires').innerHTML = '<defs>' + defs + '</defs>' + lines + tags;
  document
    .querySelectorAll('.netTools [data-do^="scope:"]')
    .forEach((btn) => btn.setAttribute('aria-pressed', String(btn.dataset.do === 'scope:' + kState.mode)));
  $('#netStats').textContent =
    (ids.length === total ? ids.length : ids.length + ' / ' + total) + ' 个节点 · ' + edges.length + ' 条关联';
  $('#kScale').textContent = Math.round(zoom * 100) + '%';
  $('[data-do="zoom:out"]').disabled = zoom <= 1;
  $('[data-do="zoom:in"]').disabled = zoom >= 2.5;
  if (reveal || !plane.dataset.loaded) {
    const p = points[id];
    view.scrollLeft = Math.max(0, p.x - width / 2);
    view.scrollTop = Math.max(0, p.y - height / 2);
    plane.dataset.loaded = '1';
  }
  moveNodes(plane, previous);
  if (wasFocused && wasFocused.startsWith('kn-'))
    document.getElementById(wasFocused)?.focus({ preventScroll: true });
}
function kScope(mode) {
  kState.page = 0;
  kState.custom = true;
  kState.mode = mode;
  kState.zoom = 1;
  drawNetwork(true);
  $('#announce').textContent = (mode === 'global' ? '全局图，' : '只看直接关联，') + $('#netStats').textContent;
}
function kZoom(dir) {
  kState.zoom = dir === 'reset' ? 1 : Math.max(1, Math.min(2.5, kState.zoom + (dir === 'in' ? 0.25 : -0.25)));
  drawNetwork(true);
  $('#announce').textContent = '图谱缩放至 ' + $('#kScale').textContent;
}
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
      '核对模板缺项、历史记录和记忆冲突。此页只列建议，保留所有原文。',
      action('commands', icon('cmd') + '$loop-tidy')
    ) +
    '<section class="panel"><div class="panelhead spread wrap"><h2>本次发现 ' +
    changes.length +
    ' 项</h2><span class="small">未修改项目文件</span></div>' +
    (list
      ? '<ul class="reflist">' + list + '</ul>'
      : '<p class="empty muted">在已读取的记录中没有发现需要整理的项目。</p>') +
    '</section>'
  );
}
const dlg = $('#detail'),
  body = $('#detailbody');
function openDetail(title, content) {
  dlg.querySelector('[data-do=back]').hidden = detailPath.length < 2;
  $('#dialogtitle').textContent = title;
  body.innerHTML = content;
  if (!dlg.open) dlg.showModal();
  dlg.scrollTop = 0;
  dlg.querySelector('[data-do=close]').focus({ preventScroll: true });
}
function related(ids, label) {
  return ids.length ? '<h4>' + label + '</h4>' + unique(ids).map(tile).join('') : '';
}
const scopeOf = (m) => m.scope === 'project' ? '整个项目' : m.scope;
function memoryHelp() {
  openDetail('记忆如何更新？',
    '<h3>只留下能改变下次做法的内容</h3>' +
    '<p>任务保留本次目标、失败、修复和交付物。能在以后重复使用的结论才进入项目记忆。</p>' +
    '<h4>什么时候可以直接用？</h4>' +
    detailLines([['项目事实与经验', 'Codex 先验证，再记录适用范围、证据和相关文件。'],
      ['规则、偏好与决策', '需要明确的用户说明或已确认的决策依据。一次操作不会自动变成长期偏好。'],
      ['临时观察', '只作待核实的线索。原始对话、密码和临时授权不进记忆。']]) +
    '<h4>证据变了怎么办？</h4>' +
    '<p>读取时核对来源。文件变化、缺失或同一范围内的结论冲突时，暂停引用相关记忆，其他任务可继续。</p>' +
    '<p>复核后追加新版本，保留旧依据和过去的使用记录。正在执行的任务需要更新引用并重新验证。</p>' +
    '<h4>谁来整理？</h4><p>Codex 在工作中维护记录。这里是离线快照，用 $loop-tidy 预览问题，用 $loop-board 刷新。记忆不授予提交或发布权限。</p>');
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
    '<div class="spread">' + meta(s ? '原始记录' : labelOf(id)) + badgeTop + '</div><h3>' + nameOf(id) + '</h3>';
  if (m) {
    html +=
      '<p>' +
      m.desc +
      '</p>' +
      (m.why ? '<div class="callout ' + (m.state !== '生效中' ? 'warn' : '') + '">' + m.why + '</div>' : '') +
      where(m.path);
    if (m.scope) {
      html += detailLines([['适用范围', scopeOf(m)], ['类别', m.kind],
        ['记录来源', m.authority === 'human' ? '用户说明或决策记录' : '项目观察与验证'],
        ['来源文件', m.files.join('、')], ['记录日期', m.date]]);
    }
    html += related(m.origin, '依据') + related(m.successor ? [m.successor] : [], '后续版本');
    if (m.uses.length)
      html +=
        '<h4>关联的执行任务</h4>' +
        m.uses
          .map(
            (key) =>
              tile(key) + (m.useEvidence?.[key] ? '<p class="meta mono">' + m.useEvidence[key] + '</p>' : '')
          )
          .join('');
    if (m.history.length)
      html += '<h4>变更记录</h4>' + timeline(m.history.map(([date, label]) => ({ date, label, line: '' })));
    html += action('show:' + id, icon('trace') + '查看记忆脉络', 'btn solid');
  } else if (t) {
    html += taskContext(t);
    html +=
      '<h4>执行与验证记录</h4><p>' +
      (offlineTask(t) ? '本次执行尚未回报，请先核对现场。' : t.proof || '暂无可查证据。') +
      '</p>';
    if (t.proofState) html += '<p class="meta">' + proofLabel(t) + '</p>';
    if (t.next && t.next !== t.verification)
      html += '<div class="callout ' + (t.state === '受阻' ? 'warn' : '') + '">' + t.next + '</div>';
    const used = work.byTask.get(t.id) || [];
    html +=
      related(t.req ? [t.req] : [], '所属需求') +
      decisionTiles(used.filter(isDecision), '任务引用的 ADR') +
      related(used.filter((m) => !isDecision(m)).map((m) => m.id), '关联记忆');
    const log = events.filter((e) => e.id === id);
    if (log.length) html += '<h4>执行回报</h4>' + timeline(log.map((e) => ({ ...e, id: '' })));
    html += where(t.path) + where(t.detail);
    if (t.recordedState)
      html += '<p class="small">原始状态 ' + t.recordedState + (t.archived ? ' · 历史记录' : '') + '</p>';
  } else if (r) {
    html += '<p>' + (r.goal || '暂无可读取的目标说明。') + '</p>';
    if (r.handoff?.artifacts) {
      html += '<h4>本次交付</h4>' + detailLines([['交付文件', r.handoff.artifacts.join('、')],
        ['整体验证', r.handoff.verification], ['最终复核', r.handoff.review]]);
    }
    if (r.rule)
      html +=
        '<h4>' +
        (r.state === '待确认' ? '待决定事项' : '需求依据') +
        '</h4><blockquote>' +
        r.rule +
        '</blockquote>';
    const group = taskGroups.get(id) || [];
    html +=
      (group.length ? progress(id) : '') +
      featureRows(rowFeatures(r), '关联功能') +
      related(group.map((a) => a.id), '任务记录') +
      related(
        memory.filter((a) => a.origin.includes(id)).map((a) => a.id),
        '相关记忆'
      ) + where(r.path) + (r.source !== r.path ? where(r.source) : '');
  } else {
    html +=
      '<blockquote>' +
      s[3] +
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
      (e.reason ? '<p class="small">' + e.reason + '</p>' : '');
  }
  if (kState.id !== id || state.page !== 'memory' || state.view !== 'network')
    html += action('locate:' + id, icon('graph') + '在图谱中定位', 'btn');
  openDetail(titleFor(id), html);
}
function commandList() {
  detailPath = [];
  const marks = cmds
    .map(
      ([name, verb, desc, example], i) =>
        '<li><div class="spread"><div class="row"><code>$loop-' +
        name +
        '</code><b>' +
        verb +
        '</b></div>' +
        action('demo:' + i, '查看页面 ' + icon('arrow'), 'btn small') +
        '</div><p class="small">' +
        desc +
        '</p><div class="prompt"><code>$loop-' +
        name +
        '</code> ' +
        example +
        '</div></li>'
    )
    .join('');
  openDetail(
    'Codex 快捷命令',
    '<span class="prototype">Codex Skills</span><p style="margin-top:10px">安装四个入口后，在 Codex 对话中选择技能或输入下方示例。页面按钮只切换视图，不会执行命令。</p><ul class="cmds">' +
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
  document.title = title + ' · ' + sourceText(data.project) + ' · Loop for Codex';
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
      : '本地只读快照 · 运行 $loop-board 刷新，执行与授权在 Codex 中处理') +
    '</p>';
  if ($('#search')) $('#search').value = state.query;
  fillTable();
  if ($('.board')) {
    watcher.observe($('.board'));
    wires();
  }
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
    state.view = 'network';
  }
  state.page = page in pages && Object.hasOwn(pages, page) ? page : 'memory';
  if (location.hash !== '#' + state.page) history.pushState(null, '', '#' + state.page);
  render(true);
}
function choose(id, focus) {
  state.mem = id;
  render();
  if (focus === 'node') {
    $('.focal').focus({ preventScroll: true });
    $('.board').scrollIntoView({ block: 'nearest' });
  } else $('.pager [data-do=' + focus + ']')?.focus({ preventScroll: true });
  $('#announce').textContent = '正在展示 ' + sourceText(nameOf(id));
}
document.addEventListener('change', (e) => {
  if (e.target.id === 'featureFilter') state.feature = e.target.value;
  else if (e.target.id === 'stageFilter') state.filter = e.target.value;
  else return;
  fillTable();
});
document.addEventListener('input', (e) => {
  if (e.target.id === 'search') {
    state.query = e.target.value;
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
  const control = e.target.closest('[data-do]') || e.target.closest('[data-open]');
  if (!control) return;
  const [type, value] = (control.dataset.do || control.dataset.open).split(':');
  const index = memory.findIndex((m) => m.id === state.mem);
  switch (type) {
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
      go('memory', false);
      break;
    case 'locate':
      rememberOrigin();
      kState.page = 0;
      kState.id = value;
      if (kNodes.get(value).kind === 'memory') state.mem = value;
      kState.zoom = 1;
      go('memory');
      break;
    case 'pick':
      graphSelect(value, true);
      break;
    case 'slice':
      kState.page += value === 'next' ? 1 : -1;
      drawNetwork(true);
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
    case 'prev':
      choose(memory[(index + (type === 'next' ? 1 : -1) + memory.length) % memory.length].id, type);
      break;
    case 'filter':
      state.filter = value;
      document
        .querySelectorAll('.filters button')
        .forEach((b) => b.setAttribute('aria-pressed', String(b === control)));
      fillTable();
      break;
    case 'clear':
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
      kState.page = 0;
      state.view = value;
      state.query = '';
      state.filter = '全部';
      render();
      $('.switch [aria-pressed=true]').focus();
      break;
    case 'offline':
      state.offline = !state.offline;
      render();
      $('[data-do=offline]').focus({ preventScroll: true });
      $('#announce').textContent = $('.statusstrip b').textContent;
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
