// Run on an exported copy of examples/notebook using local Playwright and Chromium.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

async function run() {
  const url = pathToFileURL(process.argv[2]).href;
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  const errors = [];
  try {
    for (const width of [320, 390, 820, 1280, 1990]) {
      const system = width === 390 ? 'dark' : 'light';
      const page = await browser.newPage({
        viewport: { width, height: 980 }, offline: true, colorScheme: system,
        reducedMotion: width === 1280 ? 'no-preference' : 'reduce',
      });
      page.on('pageerror', err => errors.push(err.message));
      page.on('request', req => { if (req.url().split('#')[0] !== url) errors.push(req.url()); });
      page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
      page.setDefaultTimeout(4500);
      await page.goto(url);
      const fits = async () => assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
      const view = async name => {
        await page.locator('a[href="#' + name + '"]').click();
        await fits();
      };
      const click = key => page.locator('[data-do="' + key + '"]:visible').first().click();
      const theme = () => page.locator('html').getAttribute('data-theme');
      const content = page.locator('#content');
      const detail = page.locator('#detail');
      assert.match(await content.innerText(), /交付概览/);
      const snapshot = page.locator('#snapshot-time');
      const generated = await snapshot.getAttribute('datetime');
      assert.ok(Number.isFinite(Date.parse(generated)));
      assert.match(await snapshot.textContent(), /\d{4}.*\d{2}:\d{2}/);
      if (width >= 1280) {
        assert.ok(await snapshot.isVisible());
        assert.match(await page.locator('.legal').innerText(), /\$loop-board/);
        await page.reload();
        assert.equal(await snapshot.getAttribute('datetime'), generated);
      }
      assert.equal(await theme(), system);
      await click('appearance');
      await click('theme:dark');
      await page.emulateMedia({ colorScheme: 'light' });
      assert.equal(await theme(), 'dark');
      await click('appearance');
      await click('theme:light');
      assert.equal(await theme(), 'light');
      await click('appearance');
      await click('theme:system');
      await page.emulateMedia({ colorScheme: system });
      await page.waitForFunction(s => document.documentElement.dataset.theme === s, system);
      for (const [tab, count] of [['needs', 3], ['tasks', 6]]) {
        await view(tab);
        assert.equal(await page.locator('.workCard').count(), count);
        await click('layout:list');
        assert.equal(await page.locator('.rowbutton').count(), count);
        await click('layout:board');
        await fits();
      }
      await page.fill('#search', '按名称排序');
      assert.equal(await page.locator('.workCard .cardTitle').innerText(), '匹配与还原');
      await page.fill('#search', '匹配与还原');
      assert.equal(await page.locator('.workCard').count(), 1);
      await page.locator('.cardTitle').click();
      assert.match(await detail.innerText(), /12 笔/);
      assert.match(await detail.innerText(), /跨页勾选/);
      assert.doesNotMatch(await detail.innerText(), /按名称排序/);
      await detail.locator('details summary').click();
      assert.match(await detail.innerText(), /按名称排序/);
      assert.match(await detail.innerText(), /清空筛选保留原顺序/);
      await detail.locator('[data-do^="locate:"]').click();
      await page.locator('.kNode').first().waitFor();
      await click('workBack');
      assert.match(await detail.innerText(), /12 笔/);
      await page.keyboard.press('Escape');
      assert.equal(await page.inputValue('#search'), '匹配与还原');
      await view('memory');
      await click('view:network');
      await click('scope:global');
      await page.waitForFunction(() => document.querySelectorAll('.kNode').length === 12);
      for (const [query, title] of [['320 px', '手机布局'], ['同一批 12 笔订单', '匹配与还原'],
        ['交由负责人核对', '重传沿用扫码编号'], ['跨日与重复扫码均已核对', '导出客户日报']]) {
        await page.fill('#kSearch', query);
        const matches = page.locator('#kHits [data-do^="pick:"]');
        assert.equal(await matches.count(), 1, query);
        assert.ok((await matches.innerText()).includes(title), query);
      }
      await page.fill('#kSearch', '');
      await click('zoom:in');
      await click('zoom:reset');
      for (const mode of ['map', 'list', 'history']) {
        await click('view:' + mode);
        if (mode === 'list') {
          const recorded = page.locator('tr').filter({ hasText: '重传沿用扫码编号' });
          assert.match(await recorded.innerText(), /2026-12-10/);
          assert.equal(await page.locator('td').filter({ hasText: /（文件修改）/ }).count(), 2);
        }
        await fits();
      }
      const timelines = page.locator('.timeline');
      assert.equal(await timelines.count(), 2);
      assert.match(await timelines.first().locator('li').first().innerText(), /修正：同号/);
      assert.equal(await timelines.last().locator('li').count(), 2);
      assert.match(await timelines.last().innerText(), /文件最近修改/);
      await timelines.last().locator('.event-title').first().click();
      assert.match(await detail.innerText(), /文件最近修改于/);
      assert.doesNotMatch(await detail.innerText(), /变更记录/);
      await page.keyboard.press('Escape');
      await view('tidy');
      await click('commands');
      const shortcuts = ['start', 'check', 'tidy', 'board', 'team', 'manage', 'maintain'];
      assert.equal(await detail.locator('.cmds li').count(), shortcuts.length);
      for (const cmd of shortcuts)
        assert.ok((await detail.innerText()).includes('$loop-' + cmd));
      const examples = detail.locator('.commandExample');
      const skills = ['agent-loop', 'agent-loop', ...shortcuts.map(cmd => 'loop-' + cmd)];
      assert.equal(await examples.count(), skills.length);
      await page.evaluate(() => Object.defineProperty(navigator, 'clipboard', {configurable: true,
        value: {writeText: async text => { window.lastExample = text; }}}));
      for (const [i, skill] of skills.entries()) {
        const example = examples.nth(i);
        await example.locator('button').click();
        const copied = await page.evaluate(() => window.lastExample);
        if (['loop-team', 'loop-manage', 'loop-maintain'].includes(skill)) assert.equal(copied, '$' + skill);
        else assert.ok(copied.startsWith('$' + skill + ' '));
        assert.equal(copied, await example.locator('.prompt').textContent());
      }
      await page.evaluate(() => Object.defineProperty(navigator, 'clipboard', {value: undefined}));
      await examples.first().locator('button').click();
      assert.equal(await page.evaluate(() => window.getSelection().toString()), await examples.first().locator('.prompt').textContent());
      assert.ok(await detail.evaluate(el => el.scrollWidth <= el.clientWidth));
      await fits();
      await page.keyboard.press('Escape');
      if ([390, 1280].includes(width) && process.env.AXE && fs.existsSync(process.env.AXE)) {
        // Run the local audit in Playwright, keeping the shipped CSP intact.
        await page.evaluate(fs.readFileSync(process.env.AXE, 'utf8'));
        for (const tab of ['overview', 'needs', 'tasks', 'memory', 'tidy']) {
          await view(tab);
          if (tab === 'memory') await click('view:network');
          await page.evaluate(() => Promise.allSettled(document.getAnimations()
            .filter(a => a.effect.getTiming().iterations !== Infinity).map(a => a.finished)));
          const violations = await page.evaluate(async () => (await axe.run()).violations
            .map(v => [v.id, v.nodes[0].html.slice(0, 260), v.nodes[0].failureSummary]));
          assert.deepEqual(violations, []);
        }
      }
      assert.deepEqual(errors, []);
      await page.close();
      console.log('PASS offline notebook at ' + width + 'px');
    }
    await require('./dashboard_reader.cjs')(browser, process.argv[2]);
    await require('./dashboard_memory.cjs')(browser, process.argv[2]);
    await require('./dashboard_collaboration.cjs')(browser);
  } finally {
    await browser.close();
  }
}
run().catch(e => { console.error(e); process.exitCode = 1; });
