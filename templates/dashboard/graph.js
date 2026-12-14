'use strict';
// A cluster affects geometry only. Edges and the inspector always come from the snapshot.
function graphClusters(ids) {
  const owners = new Map(), groups = new Map();
  for (const id of ids) {
    const node = kNodes.get(id);
    if (node.kind === 'need') owners.set(id, id);
    if (node.kind === 'task' && node.row.req) owners.set(id, node.row.req);
  }
  // Put a shared rule with the requirement that cites it most often. Keep every other link.
  for (const id of ids) {
    if (kNodes.get(id).kind !== 'memory') continue;
    const votes = new Map();
    for (const peer of peersOf(id)) {
      const key = owners.get(peer);
      if (key && kNodes.get(key).kind === 'need') votes.set(key, (votes.get(key) || 0) + 1);
    }
    const best = [...votes].sort((a, b) => b[1] - a[1])[0];
    owners.set(id, best?.[0] || id);
  }
  for (const id of ids) {
    const owner = owners.get(id) || peersOf(id).map(key => owners.get(key)).find(Boolean) || id;
    if (!groups.has(owner)) groups.set(owner, [owner]);
    if (id !== owner) groups.get(owner).push(id);
    owners.set(id, owner);
  }
  // Keep connected groups adjacent without inferring links from shared words or status labels.
  const order = [], seen = new Set();
  for (const key of groups.keys()) {
    if (seen.has(key)) continue;
    const queue = [key];
    seen.add(key);
    for (let i = 0; i < queue.length; i++) {
      const group = groups.get(queue[i]);
      order.push(group);
      for (const id of group) {
        for (const peer of peersOf(id)) {
          const next = owners.get(peer);
          if (next && !seen.has(next)) {
            seen.add(next);
            queue.push(next);
          }
        }
      }
    }
  }
  return order;
}

// Divide the canvas by cluster weight, then arrange the actual nodes around their anchor.
// This deterministic layout needs no physics loop, external library or per-page slicing.
function graphLayout(groups, width, height) {
  const points = new Map();
  const weights = [0];
  for (const group of groups) weights.push(weights.at(-1) + group.length + 1);
  function place(start, end, left, top, w, h) {
    if (end - start > 1) {
      const total = weights[end] - weights[start];
      let mid = start + 1;
      const score = i => Math.abs(weights[i] - weights[start] - total / 2);
      while (mid < end - 1 && score(mid + 1) < score(mid)) mid++;
      const split = (weights[mid] - weights[start]) / total;
      if (w > h) {
        place(start, mid, left, top, w * split, h);
        place(mid, end, left + w * split, top, w * (1 - split), h);
      } else {
        place(start, mid, left, top, w, h * split);
        place(mid, end, left, top + h * split, w, h * (1 - split));
      }
      return;
    }
    const ids = groups[start], count = ids.length;
    const pitch = Math.min(Math.sqrt(w * h / count), w, h);
    const cx = left + w / 2, cy = top + h / 2;
    const rx = w / 2 - Math.min(w * .21, pitch * .4);
    const ry = h / 2 - Math.min(h * .21, pitch * .4);
    const rotation = start * 2.4 - Math.PI / 2;
    for (const [i, id] of ids.entries()) {
      if (!i && count !== 2) {
        points.set(id, { x: cx, y: cy, pitch });
        continue;
      }
      const pair = count === 2;
      const angle = pair ? (w > h ? 0 : Math.PI / 2) + i * Math.PI :
        rotation + (count <= 9 ? i * 2 * Math.PI / (count - 1) : i * 2.39996);
      const r = count <= 9 ? 1 : Math.sqrt(i / (count - 1));
      points.set(id, { x: cx + Math.cos(angle) * r * rx, y: cy + Math.sin(angle) * r * ry, pitch });
    }
  }
  if (groups.length) place(0, groups.length, 0, 0, width, height);
  return points;
}

// Index occupied boxes locally so labeling a busy archive does not scan the entire graph per label.
function graphLabels(points, bounds) {
  const cells = new Map(), size = 90;
  function fit(x, y, a, b, force = false) {
    const keys = [];
    for (let i = Math.floor((x - a) / size); i <= Math.floor((x + a) / size); i++) {
      for (let j = Math.floor((y - b) / size); j <= Math.floor((y + b) / size); j++) {
        const key = i + ',' + j;
        const boxes = cells.get(key) || [];
        if (!force && boxes.some(r => Math.abs(x - r.x) < a + r.a && Math.abs(y - r.y) < b + r.b)) return false;
        keys.push(key);
      }
    }
    for (const key of keys) {
      if (!cells.has(key)) cells.set(key, []);
      cells.get(key).push({x, y, a, b});
    }
    return true;
  }
  const nodes = [...points.values()];
  for (const p of nodes) {
    const radius = p.r + (p.selected ? 6 : 2);
    fit(p.x, p.y, radius, radius, true);
  }
  const priority = p => p.selected ? 0 : p.near ? 1 : p.node.kind === 'memory' ? 2 : p.node.kind === 'need' ? 3 : 4;
  for (const p of nodes.sort((a, b) => priority(a) - priority(b))) {
    if ((p.pitch < 74 && priority(p) > 2) || (p.pitch < 40 && !p.selected && !p.near)) continue;
    const half = p.width / 2 + 2, gap = p.r + (p.selected ? 24 : 19);
    const tx = Math.max(bounds.left + half, Math.min(bounds.right - half, p.x));
    const candidates = [[tx, p.y + gap], [tx, p.y - gap], [p.x + gap + half - 10, p.y], [p.x - gap - half + 10, p.y]];
    if (p.selected || p.node.kind === 'memory') {
      for (const dx of [-half * .7, half * .7]) {
        candidates.push([tx + dx, p.y - gap], [tx + dx, p.y + gap]);
      }
    }
    for (const [x, y] of candidates) {
      if (x - half < bounds.left || x + half > bounds.right || y < bounds.top + 14 || y > bounds.bottom - 14) continue;
      if (!fit(x, y, half, 14)) continue;
      p.label = [x - p.x, y - p.y];
      break;
    }
  }
  return fit;
}

function nodeMarkup(p) {
  const { node: n, selected, near, label, r } = p;
  const status = n.kind === 'record' ? sources[n.id][1] : stage(n.row);
  const symbol = n.kind === 'memory' ? (n.row.note ? 'graph' : 'clock') :
    n.kind === 'task' ? (done(n.row) ? 'done' : status === '有进展' ? 'pulse' : 'task') :
    n.kind === 'need' ? 'file' : n.id.startsWith('ADR') ? 'shield' : 'proof';
  const style = 'left:' + p.x + 'px;top:' + p.y + 'px;--diam:' + (2 * r) + 'px;--hit:' +
    Math.max(2 * r, Math.min(44, Math.round(p.pitch * .68))) + 'px;--labelW:' + p.width + 'px' +
    (label ? ';--lx:' + label[0] + 'px;--ly:' + label[1] + 'px' : '');
  const attrs = 'id="kn-' + n.id + '" style="' + style + '" data-level="' +
    (selected ? 'chosen' : near ? 'neighbor' : 'other') + '" data-kind="' + n.kind +
    '" data-status="' + status + '" aria-pressed="' + selected + '" title="' + n.name +
    '" aria-label="' + n.short + '，' + kTypes[n.kind] + ' ' + labelOf(n.id) + '，' + n.name + '，' + status + '"';
  return action('pick:' + n.id, '<span class="orb">' + (r >= 10 ? icon(symbol) : '') +
    '</span><span class="kLabel">' + n.short + '</span>', 'kNode' +
    (label ? '' : ' unlabeled') + (r < 10 ? ' smallOrb' : ''), attrs);
}

function wireMarkup(points, edges, selected, reserve, bounds) {
  const colors = ['var(--graph)', 'var(--past)', 'var(--faint)', 'var(--trace)'];
  const defs = colors.map((color, i) =>
    '<marker id="kar' + i + '" markerWidth="7" markerHeight="7" refX="6.5" refY="3.5" ' +
    'orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0 7 3.5 0 7Z" fill="' + color + '"/></marker>').join('');
  let rear = '', front = '', tags = '';
  for (const edge of edges) {
    const p = points.get(edge.from), q = points.get(edge.to);
    const focus = p.selected || q.selected;
    const d = Math.hypot(q.x - p.x, q.y - p.y) || 1;
    const ux = (q.x - p.x) / d, uy = (q.y - p.y) / d;
    const a = Math.min(p.r + 2, d / 2), b = Math.min(q.r + 3, d / 2);
    const sx = p.x + ux * a, sy = p.y + uy * a, tx = q.x - ux * b, ty = q.y - uy * b;
    const bend = Math.min(58, d * .115);
    const cx = (sx + tx) / 2 - uy * bend, cy = (sy + ty) / 2 + ux * bend;
    const ci = (focus ? 0 : 2) + (edge.style ? 1 : 0);
    const arrow = d - a - b > 27 ? 'marker-end="url(#kar' + ci + ')" ' : '';
    const path = '<path class="wire" ' + arrow + 'stroke="' + colors[ci] + '" stroke-width="' +
      (focus ? 1.9 : 1.15) + '" opacity="' + (focus ? 1 : .74) + '" ' +
      (edge.style ? 'stroke-dasharray="5 5"' : '') + ' fill="none" d="M' +
      sx + ' ' + sy + ' Q' + cx + ' ' + cy + ' ' + tx + ' ' + ty + '"/>';
    if (!focus) {
      rear += path;
      continue;
    }
    front += path;
    if (d < 100 || kNear(selected).length > 14) continue;
    const half = edge.tag.length * 6.4 + 7;
    for (const t of [.5, .32, .68]) {
      const u = 1 - t;
      const x = u*u*sx + 2*u*t*cx + t*t*tx, y = u*u*sy + 2*u*t*cy + t*t*ty;
      if (x - half < bounds.left || x + half > bounds.right || y < bounds.top + 12 || y > bounds.bottom - 12) continue;
      if (!reserve(x, y, half + 2, 12)) continue;
      tags += '<g transform="translate(' + x + ' ' + y + ')"><rect x="-' + half + '" y="-10" width="' +
        2 * half + '" height="20" rx="5" fill="' + (edge.style ? 'var(--gold)' : 'var(--mint)') +
        '"/><text class="edgeTag" fill="' + (edge.style ? 'var(--doubt)' : 'var(--pine)') + '">' + edge.tag + '</text></g>';
      break;
    }
  }
  return '<svg aria-hidden="true" id="kWires"><defs>' + defs + '</defs>' + rear + front + tags + '</svg>';
}

function drawNetwork(reveal, anchor) {
  const view = $('#kViewport'), plane = $('#kPlane');
  if (!view || !view.clientWidth) return;
  const { id, zoom, loose } = kState;
  const local = kState.mode === 'local';
  const peers = new Set(peersOf(id));
  const ids = local ? [id, ...peers] : [...kNodes.keys()].filter(key => loose || !looseTasks.has(key));
  const edges = local ? kNear(id) : kEdges;
  const previous = reveal && ids.length < 90 && plane.childElementCount < 92 ? rememberNodes(plane) : null;
  const width = view.clientWidth, height = view.clientHeight;
  const pad = Math.min(width * .12, 38);
  const resized = plane.dataset.box !== width + 'x' + height;
  plane.dataset.box = width + 'x' + height;
  const w = (width - pad * 2) * zoom, h = (height - 60) * zoom;
  const left = width / 2, top = height / 2;
  const bounds = {left: left - pad + 3, right: left + w + pad - 3, top: top - 27, bottom: top + h + 27};
  const layout = graphLayout(local ? [ids] : graphClusters(ids), w, h);
  const points = new Map();
  for (const key of ids) {
    const node = kNodes.get(key), pos = layout.get(key), selected = key === id, near = peers.has(key);
    const memory = node.kind === 'memory', pitch = pos.pitch;
    const limit = selected ? 25 : memory ? 18 : near ? 15 : 12;
    const r = Math.round(Math.min(limit, Math.max(selected ? 10 : memory ? 5 : 3,
      pitch * (selected ? .23 : memory ? .17 : near ? .13 : .096))));
    const characters = Array.from(sourceText(node.short)).reduce((sum, c) => sum + (c.charCodeAt(0) < 128 ? .6 : 1), 0);
    const labelWidth = Math.ceil(characters * (selected ? 16 : memory ? 15 : 13)) + (selected ? 26 : 14);
    points.set(key, { node, x: pos.x + left, y: pos.y + top, pitch, selected, near, r, width: labelWidth });
  }
  const reserve = graphLabels(points, bounds);
  const focus = document.activeElement?.id;
  plane.style.width = Math.round(w + width) + 'px';
  plane.style.height = Math.round(h + height) + 'px';
  plane.innerHTML = wireMarkup(points, edges, id, reserve, bounds) + Array.from(points.values(), nodeMarkup).join('');
  const selected = points.get(id);
  if (anchor) {
    view.scrollLeft = left + w * anchor.x - anchor.cx;
    view.scrollTop = top + h * anchor.y - anchor.cy;
  } else if (reveal || resized) {
    view.scrollLeft = zoom > 1 ? selected.x - left : w / 2;
    view.scrollTop = zoom > 1 ? selected.y - top : h / 2;
  }
  document.querySelectorAll('.netTools [data-do^="scope:"]').forEach(btn =>
    btn.setAttribute('aria-pressed', String(btn.dataset.do === 'scope:' + kState.mode)));
  const toggle = $('[data-do="loose"]');
  if (toggle) {
    toggle.hidden = local;
    toggle.setAttribute('aria-expanded', String(loose));
    toggle.textContent = (loose ? '收起' : '展开') + ' ' + looseTasks.size + ' 项未关联历史任务';
  }
  $('#netStats').textContent = ids.length + ' 个节点 · ' + edges.length + ' 条关联';
  $('#kScale').textContent = Math.round(zoom * 100) + '%';
  $('[data-do="zoom:out"]').disabled = zoom <= .6;
  $('[data-do="zoom:in"]').disabled = zoom >= maxGraphZoom();
  moveNodes(plane, previous);
  if (focus?.startsWith('kn-')) document.getElementById(focus)?.focus({ preventScroll: true });
}

function maxGraphZoom() {
  return Math.max(4, Math.ceil(Math.sqrt(kNodes.size) / 1.5));
}

function kZoom(dir, cx, cy) {
  const view = $('#kViewport');
  if (!view) return;
  if (dir === 'reset') {
    kState.zoom = 1;
    drawNetwork(true);
  } else {
    const left = view.clientWidth / 2, top = view.clientHeight / 2;
    const w = (2 * left - Math.min(.24 * left, 38) * 2) * kState.zoom;
    const h = (2 * top - 60) * kState.zoom;
    const factor = typeof dir === 'number' ? dir : dir === 'in' ? 1.35 : 1 / 1.35;
    const zoom = Math.min(maxGraphZoom(), Math.max(.6, kState.zoom * factor));
    if (zoom === kState.zoom) return;
    cx ??= left;
    cy ??= top;
    kState.zoom = zoom;
    drawNetwork(false, { cx, cy, x: (view.scrollLeft + cx - left) / w, y: (view.scrollTop + cy - top) / h });
  }
  $('#announce').textContent = '图谱缩放至 ' + $('#kScale').textContent;
}
