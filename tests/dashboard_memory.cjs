// Exercise the same offline bundle with a larger synthetic data set. No user data, network or extra dependencies.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');

function archive(input) {
  return input.replace(/(<script id="board-data" type="application\/json">)(.*?)(<\/script>)/s,
    (_, start, json, end) => {
      const data = JSON.parse(json);
      const need = data.needs[0], task = data.tasks[0], note = data.memory[0];
      data.needs = [{ ...need, id: 'R1' }];
      data.tasks = Array.from({ length: 110 }, (_, i) => ({
        ...task, id: 'T' + i, ref: 'T' + i, title: '样例任务 ' + i,
        req: i < 90 ? 'R1' : '', archived: i >= 90, note: i < 90,
      }));
      data.memory = Array.from({ length: 29 }, (_, i) => ({
        ...note, id: 'M' + i, ref: 'M' + i, name: '门店规则 ' + i, desc: '按门店时区分组',
        state: i < 26 ? '项目笔记' : '历史参考', note: i < 26, origin: ['R1'],
        uses: i ? ['T' + i] : data.tasks.slice(0, 86).map(t => t.id),
        history: [['2026-03-01', '形成：按原件核对。'], ['2026-03-04', '修正：改为本地时间。']],
      }));
      data.relations = [];
      data.events = [];
      return start + JSON.stringify(data).replaceAll('<', '\\u003c') + end;
    });
}

module.exports = async (browser, source) => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'loop-memory-'));
  const file = path.join(dir, 'book.html'), url = pathToFileURL(file).href;
  try {
    fs.writeFileSync(file, archive(fs.readFileSync(source, 'utf8')));
    for (const width of [390, 1440]) {
      const tab = await browser.newPage({ offline: true, viewport: {width, height: 960},
        reducedMotion: 'reduce', colorScheme: width === 390 ? 'dark' : 'light' });
      tab.setDefaultTimeout(4000);
      const errors = [];
      tab.on('pageerror', e => errors.push(e.message));
      tab.on('request', r => { if (r.url().split('#')[0] !== url) errors.push(r.url()); });
      const click = action => tab.locator('[data-do="' + action + '"]:visible').first().click();
      const fits = async () => assert.equal(await tab.evaluate(() => document.documentElement.scrollWidth), width);
      const nodes = () => tab.locator('.kNode').count();
      await tab.goto(url + '#memory');
      await click('scope:global');
      assert.equal(await nodes(), 120, 'one unpaged graph including every connected node');
      assert.equal(await tab.locator('#kWires .wire').count(), 233);
      assert.equal(await tab.locator('#kPages').count(), 0);
      await fits();
      if (width === 1440) {
        // Resize the same graph with a long list of links in the side pane.
        for (const [w, h] of [[2048, 1306], [1280, 720], [1440, 1600], [width, 960]]) {
          await tab.setViewportSize({ width: w, height: h });
          await tab.waitForFunction(() => {
            const view = document.querySelector('#kViewport');
            return document.querySelector('#kPlane').dataset.box === view.clientWidth + 'x' + view.clientHeight;
          });
          const layout = await tab.evaluate(() => {
            const rect = selector => document.querySelector(selector).getBoundingClientRect();
            const side = document.querySelector('#kInspector');
            return {
              gap: innerHeight - rect('.network').bottom,
              aligned: Math.abs(rect('.kBottom').bottom - rect('#kInspector').bottom) <= 1,
              scrollable: side.scrollHeight > side.clientHeight,
              overflow: document.documentElement.scrollHeight - innerHeight,
            };
          });
          assert.ok(layout.gap >= 0 && layout.gap <= 64, 'graph should leave room only for the footer at ' + w + 'x' + h);
          assert.ok(layout.aligned && layout.scrollable, 'inspector should scroll within the graph height');
          assert.equal(layout.overflow, 0, 'graph controls and footer should fit without page scrolling');
        }
      }
      await click('loose');
      assert.equal(await nodes(), 140);
      await click('loose');
      assert.equal(await nodes(), 120);
      await click('scope:local');
      assert.equal(await nodes(), 88, 'direct peers are never sliced at 63');
      await click('scope:global');
      const viewport = tab.locator('#kViewport');
      await viewport.focus();
      await tab.keyboard.press('+');
      assert.notEqual(await tab.locator('#kScale').innerText(), '100%');
      await click('zoom:reset');
      assert.equal(await tab.locator('#kScale').innerText(), '100%');
      await tab.fill('#kSearch', '样例任务 109');
      await tab.locator('#kSearch').press('Enter');
      assert.equal(await tab.locator('#kn-T109').getAttribute('aria-pressed'), 'true');
      await click('loose');
      assert.equal(await nodes(), 120);
      assert.equal(await tab.locator('.kNode[aria-pressed=true]').count(), 1);
      await tab.fill('#kSearch', '门店规则 28');
      await tab.locator('#kSearch').press('Enter');
      assert.equal(await tab.locator('#kn-M28').getAttribute('aria-pressed'), 'true');
      await click('trace:M28');
      assert.equal(await tab.locator('.focal').getAttribute('data-do'), 'item:M28');
      assert.ok(await tab.locator('[data-do="choose:M28"]').isVisible());
      await click('filter:历史参考');
      await click('next');
      assert.equal(await tab.locator('.focal').getAttribute('data-do'), 'item:M26');
      await tab.fill('#search', '门店规则 27');
      assert.equal(await tab.locator('.focal').getAttribute('data-do'), 'item:M27');
      assert.equal(await tab.locator('[data-do="next"]').isDisabled(), true);
      await click('view:list');
      await tab.locator('#memorySize').selectOption('20');
      await click('memoryPage:next');
      assert.equal(await tab.locator('.rowbutton').count(), 9);
      assert.ok(await tab.locator('[data-do="memoryPage:next"]').isDisabled());
      await tab.locator('#memorySize').selectOption('50');
      assert.equal(await tab.locator('.rowbutton').count(), 29);
      assert.equal(await tab.locator('[data-do="memoryPage:next"]').count(), 0);
      await tab.locator('#memorySize').selectOption('10');
      await click('memoryPage:next');
      assert.equal(await tab.locator('.rowbutton').count(), 10);
      assert.equal(await tab.locator('.rowbutton').first().getAttribute('data-do'), 'item:M10');
      await tab.fill('#search', '门店规则 28');
      assert.equal(await tab.locator('.rowbutton').count(), 1);
      await tab.fill('#search', '');
      await click('filter:历史参考');
      assert.equal(await tab.locator('.rowbutton').count(), 3);
      await fits();
      await click('view:history');
      assert.match(await tab.locator('.timeline li').first().innerText(), /修正：改为本地时间/);
      await click('memoryHelp');
      assert.match(await tab.locator('#detail').innerText(), /历史任务/);
      await tab.keyboard.press('Escape');
      await fits();
      assert.deepEqual(errors, []);
      await tab.close();
      console.log('PASS offline memory, 140 nodes at ' + width + 'px');
    }
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
};
