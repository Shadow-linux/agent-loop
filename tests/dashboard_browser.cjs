// Optional UI smoke test. Run with Playwright and a local Chromium installation.
// node tests/dashboard_browser.cjs <output of examples/autonomous_delivery.py --board>
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

async function main() {
  const html = fs.readFileSync(process.argv[2], 'utf8');
  const url = pathToFileURL(process.argv[2]).href;
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  const errors = [];
  try {
    for (const width of [320, 390, 820, 1280, 1440, 1990]) {
      const system = width === 390 || width === 1440 ? 'dark' : 'light';
      const page = await browser.newPage({
        viewport: { width, height: 990 },
        offline: true,
        colorScheme: system,
        reducedMotion: 'reduce',
      });
      page.on('pageerror', err => errors.push(err.message));
      page.on('request', req => {
        if (req.url().split('#')[0] !== url) errors.push(req.url());
      });
      page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
      page.setDefaultTimeout(3500);
      // about:blank has no storage origin. Also exercise preference persistence on a real file.
      if (width === 320) await page.setContent(html);
      else await page.goto(url);
      const view = async name => {
        await page.locator('a[href="#' + name + '"]').click();
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
      };
      const click = key => page.locator('[data-do="' + key + '"]:visible').first().click();
      const detail = page.locator('#detail');
      const currentTheme = () => page.locator('html').getAttribute('data-theme');
      const appearance = async value => {
        await click('appearance');
        await click('theme:' + value);
      };
      assert.match(await page.locator('#content').innerText(), /2 \/ 2 项已验证/);
      assert.equal(await currentTheme(), system);
      await click('appearance');
      await page.keyboard.press('Escape');
      assert.equal(await page.locator('.themeMenu:visible').count(), 0);
      await appearance('dark');
      assert.equal(await currentTheme(), 'dark');
      await page.emulateMedia({ colorScheme: 'light' });
      assert.equal(await currentTheme(), 'dark');
      await appearance('light');
      await page.emulateMedia({ colorScheme: 'dark' });
      assert.equal(await currentTheme(), 'light');
      await view('tasks');
      assert.equal(await page.locator('.lane').count(), 5);
      assert.equal(await page.locator('.workCard').count(), 3);
      assert.equal(await page.locator('.workCard:visible').count(), 2);
      assert.equal(await page.locator('.lanes').evaluate(el => el.scrollWidth > el.clientWidth), width < 1000);
      if (width < 1000) {
        await click('lane:0');
        assert.equal(await page.locator('.lanes').evaluate(el => el.scrollLeft), 0);
        await click('lane:4');
        assert.ok(await page.locator('.lanes').evaluate(el => el.scrollLeft > 0));
      }
      await page.fill('#search', 'T001');
      assert.equal(await page.locator('.workCard:visible').count(), 2);
      await click('layout:list');
      assert.equal(await page.locator('.rowbutton').count(), 2);
      await page.locator('.tableview .featureLink').filter({ hasText: '充值入账' }).click();
      assert.match(await detail.innerText(), /功能详情/);
      await page.keyboard.press('Escape');
      assert.equal(await page.inputValue('#search'), 'T001');
      await page.selectOption('#stageFilter', '已归档');
      assert.equal(await page.locator('.rowbutton').count(), 1);
      await click('layout:board');
      assert.match(await page.locator('.workCard').innerText(), /展示已确认的账户余额/);
      await page.selectOption('#stageFilter', '全部');
      await page.selectOption('#featureFilter', { label: '充值入账' });
      assert.equal(await page.locator('.workCard').count(), 1);
      await page.fill('#search', 'ADR-0001');
      assert.equal(await page.locator('.workCard').count(), 2);
      await page.locator('.cardTitle').filter({ hasText: '未知状态可查询恢复' }).click();
      assert.match(await detail.innerText(), /前置依赖/);
      assert.match(await detail.innerText(), /从未知状态恢复到成功/);
      assert.match(await detail.innerText(), /本轮已验证/);
      await detail.locator('.tile').filter({ hasText: '充值成功后只入账一次' }).click();
      assert.match(await detail.innerText(), /AC1 · 充值成功后只入账一次/);
      assert.doesNotMatch(await detail.innerText(), /账户余额/);
      await click('back');
      await detail.locator('.featureTile').click();
      assert.match(await detail.innerText(), /AC2 · US1/);
      assert.match(await detail.innerText(), /功能内的设计决策/);
      await detail.locator('.decision').click();
      assert.match(await page.locator('#kInspector').innerText(), /ADR-0001/);
      await click('workBack');
      await page.locator('#detail[open]').waitFor();
      assert.match(await detail.innerText(), /功能详情/);
      assert.equal(await page.inputValue('#search'), 'ADR-0001');
      assert.equal(await page.locator('#featureFilter option:checked').innerText(), '充值入账');
      await click('back');
      assert.match(await detail.innerText(), /AC2 · 未知状态可查询恢复/);
      await page.keyboard.press('Escape');
      await click('layout:list');
      if (width !== 320) {
        await page.reload();
        assert.equal(await currentTheme(), 'light');
        assert.equal(await page.locator('.rowbutton').count(), 3);
        assert.equal(await page.inputValue('#search'), '');
      }
      await appearance('system');
      assert.equal(await currentTheme(), 'dark');
      await page.emulateMedia({ colorScheme: 'light' });
      await page.waitForFunction(() => document.documentElement.dataset.theme === 'light');
      await view('needs');
      assert.equal(await page.locator('.lane').count(), 5);
      await page.locator('.cardTitle').filter({ hasText: 'Account Recharge' }).click();
      await detail.locator('.featureTile').click();
      assert.match(await detail.innerText(), /充值入账/);
      await click('back');
      assert.match(await detail.innerText(), /关联功能/);
      await page.keyboard.press('Escape');
      await click('layout:list');
      assert.equal(await page.locator('.rowbutton').count(), 2);
      await click('layout:board');
      await view('tasks');
      assert.equal(await page.locator('.rowbutton').count(), 3);
      await page.fill('#search', 'no matches');
      await click('clear');
      assert.equal(await page.locator('.rowbutton').count(), 3);
      await view('memory');
      await page.fill('#kSearch', 'ADR-0001');
      await page.keyboard.press('Enter');
      assert.match(await page.locator('#kInspector').innerText(), /ADR-0001/);
      await click('scope:local');
      assert.equal(await page.locator('.kNode[data-kind=task]').count(), 2);
      await click('zoom:in');
      assert.equal(await page.locator('#kScale').innerText(), '125%');
      await click('view:map');
      assert.equal(await page.locator('.uses .tile').count(), 2);
      await page.locator('.focal').click();
      assert.match(await page.locator('dialog').innerText(), /T001 · Memory/);
      await page.keyboard.press('Escape');
      await click('view:history');
      await click('view:list');
      await click('filter:待核实');
      assert.equal(await page.locator('.rowbutton').count(), 1);
      await view('tidy');
      await page.keyboard.press('Control+k');
      assert.equal(await page.locator('dialog .cmds li').count(), 4);
      assert.equal(await page.evaluate(() => document.getAnimations().length), 0);
      await page.keyboard.press('Escape');
      await page.emulateMedia({ reducedMotion: 'no-preference' });
      const moving = await page.evaluate(() => {
        document.querySelector('a[href="#overview"]').click();
        return document.getAnimations().some(a => a.effect.getTiming().duration > 0);
      });
      assert.ok(moving);
      await page.close();
    }
    // A long feature name cannot set the table's minimum width or hide part of the page.
    const longPage = await browser.newPage({ offline: true, reducedMotion: 'reduce' });
    longPage.on('pageerror', err => errors.push(err.message));
    await longPage.setContent(html.replace('"title":"充值入账"', '"title":"' + 'feature-name'.repeat(25) + '"'));
    for (const key of ['needs', 'tasks']) {
      await longPage.locator('a[href="#' + key + '"]').click();
      await longPage.locator('[data-do="layout:list"]').click();
      assert.match(await longPage.locator('.tableview').innerText(), /feature-name/);
      for (const width of [390, 1024, 1440]) {
        await longPage.setViewportSize({ width, height: 960 });
        assert.equal(await longPage.evaluate(() => document.documentElement.scrollWidth), width);
      }
    }
    await longPage.close();
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
