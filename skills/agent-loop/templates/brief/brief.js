'use strict';

// The shared Markdown reader uses this glyph for checked list items.
function icon() {
  return '<svg class="ico" aria-hidden="true" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/></svg>';
}
for (const node of document.querySelectorAll('[data-markdown]')) {
  const html = mdBlock(escaped(node.textContent), 3);
  if (html) node.innerHTML = html;
}
document.querySelectorAll('.readTable').forEach((table, i) => {
  const title = table.closest('section, .intro').querySelector('h1, h2, h3');
  const label = document.documentElement.lang === 'en' ? 'Table ' : '表格 ';
  table.setAttribute('aria-label', label + (i + 1) + ' · ' + title.textContent);
});

const themes = document.querySelectorAll('button[data-theme]');
const system = matchMedia('(prefers-color-scheme: dark)');
let preference = 'system';
function theme() {
  document.documentElement.dataset.theme = preference === 'system' ?
    (system.matches ? 'dark' : 'light') : preference;
  for (const button of themes) button.setAttribute('aria-pressed', String(button.dataset.theme === preference));
}
for (const button of themes) button.onclick = () => {
  preference = button.dataset.theme;
  theme();
};
theme();
system.addEventListener('change', theme);
document.querySelector('.tools').hidden = false;

const controls = document.querySelector('.preview .switch');
if (controls) {
  const panels = document.querySelectorAll('[data-view]');
  const buttons = controls.querySelectorAll('button');
  function show(button) {
    const selected = button.getAttribute('aria-controls');
    for (const pane of panels) pane.hidden = !!selected && pane.id !== selected;
    for (const item of buttons) item.setAttribute('aria-pressed', String(item === button));
  }
  for (const button of buttons) button.onclick = () => show(button);
  show(buttons[0]);
  controls.hidden = false;
}
