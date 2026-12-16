// Run real disclosures and the Markdown reader on the exported offline notebook.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { pathToFileURL } = require('node:url');

module.exports = async function reader(browser, file) {
  const url = pathToFileURL(file).href;
  for (const width of [320, 1280]) {
    const page = await browser.newPage({
      offline: true, viewport: { width, height: width === 320 ? 690 : 1160 },
      colorScheme: width === 320 ? 'dark' : 'light', reducedMotion: 'reduce',
    });
    page.setDefaultTimeout(4000);
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('request', req => { if (req.url().split('#')[0] !== url) errors.push(req.url()); });
    page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
    await page.goto(url + '#needs');
    const audit = process.env.AXE && fs.existsSync(process.env.AXE);
    if (audit) await page.evaluate(fs.readFileSync(process.env.AXE, 'utf8'));
    const check = async () => {
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
      assert.equal(await page.evaluate(() => [...document.querySelectorAll('.readSummary,.readRow,.readToggle')]
        .every(el => {
          const target = document.getElementById(el.getAttribute('aria-controls'));
          return target && !target.closest('[hidden]') === (el.getAttribute('aria-expanded') === 'true');
        })), true);
      if (audit) assert.deepEqual(await page.evaluate(async () => (await axe.run()).violations
        .map(v => [v.id, v.nodes[0].html.slice(0, 150), v.nodes[0].failureSummary])), []);
    };
    const detail = page.locator('#detail');
    const order = page.locator('.workCard').filter({ hasText: '订单列表筛选' });
    const openTasks = root => root.locator('.readSummary[aria-expanded=true] .readName').allTextContents();
    const all = detail.locator('[data-do=toggleTasks]');
    await order.locator('.cardTitle').click();
    assert.deepEqual(await openTasks(detail), ['手机布局']);
    assert.equal(await detail.locator('.markdown strong').first().textContent(), '原始排序');
    assert.equal(await detail.locator('.readAnswer code').textContent(), '390 px');
    assert.match(await detail.locator('.follow').innerText(), /320 px/);
    assert.equal(await detail.locator('.readAnswer:not([hidden]) > .follow:first-child').count(), 1);
    const top = (await all.boundingBox()).y;
    await all.press('Enter');
    assert.equal(await all.innerText(), '全部收起');
    assert.equal(await detail.locator('.readAnswer li').count(), 2);
    assert.match(await detail.locator('.evidence').innerText(), /12 笔/);
    const verified = detail.locator('.readAnswer').filter({ hasText: '12 笔' });
    assert.match(await verified.innerText(), /跨页勾选/);
    assert.doesNotMatch(await verified.innerText(), /按名称排序/);
    const history = verified.locator('details summary');
    await history.press('Enter');
    assert.equal(await verified.locator('details strong').innerText(), '原始顺序');
    await history.press('Space');
    await all.press('Space');
    assert.deepEqual(await openTasks(detail), []);
    assert.ok(Math.abs(top - (await all.boundingBox()).y) < 2);
    const headers = detail.locator('.readSummary');
    await headers.nth(0).press('Enter');
    await headers.nth(2).press('Space');
    assert.deepEqual(await openTasks(detail), ['匹配与还原', '补充使用说明']);
    await check();

    // The same requirement, controls and scroll position must survive a detour to a note.
    const link = detail.locator('.readRef');
    await link.focus();
    const y = await detail.evaluate(el => el.scrollTop);
    await link.press('Enter');
    const prose = detail.locator('#detailbody > .markdown');
    assert.equal(await prose.locator('h4').count(), 3);
    assert.equal(await prose.locator('td').count(), 9);
    assert.equal(await prose.locator('ol li').count(), 2);
    assert.equal(await prose.locator('.readCheck.checked').count(), 2);
    assert.equal(await prose.locator('code').textContent(), 'order_id');
    assert.match(await prose.locator('blockquote').innerText(), /没有取消/);
    assert.equal(await prose.locator('a,img,script,iframe,input,button').count(), 0);
    await detail.locator('.chapterRail button').last().click();
    await detail.locator('.chapterRail button[aria-current=location]').filter({ hasText: '如何核对' }).waitFor();
    assert.equal(await page.evaluate(() => document.activeElement.textContent), '如何核对');
    const trace = await detail.locator('[data-do^="show:"]').boundingBox();
    const locate = await detail.locator('[data-do^="locate:"]').boundingBox();
    assert.ok(Math.abs(trace.y - locate.y) < 1 && trace.x + trace.width < locate.x,
      'Memory shortcuts belong on the same row, with the trace first');
    assert.equal(await detail.evaluate(el => el.scrollWidth), await detail.evaluate(el => el.clientWidth));
    await check();
    await detail.locator('[data-do=back]').click();
    assert.equal(await detail.locator('.chapterRail').count(), 0);
    assert.equal(await link.evaluate(el => el === document.activeElement), true);
    assert.ok(Math.abs(y - await detail.evaluate(el => el.scrollTop)) < 2);
    assert.deepEqual(await openTasks(detail), ['匹配与还原', '补充使用说明']);
    await page.keyboard.press('Escape');
    await detail.waitFor({ state: 'hidden' });

    await order.locator('.readToggle').click();
    assert.deepEqual(await openTasks(order), ['手机布局']);
    await order.locator('.readSummary').first().click();
    await order.locator('.evidence').click();
    await order.locator('.inlineRecord details summary').click();
    assert.match(await order.innerText(), /按名称排序/);
    assert.equal(await detail.isVisible(), false);
    await check();
    await page.locator('[data-do="layout:list"]').click();
    const line = page.locator('tr.recordLine:not([hidden]) .inlineRecord');
    assert.deepEqual(await openTasks(line), ['匹配与还原', '手机布局']);
    assert.equal(await line.locator('details summary').count(), 1);
    assert.ok((await line.boundingBox()).width >= 200);
    await check();
    await page.locator('[data-do="layout:board"]').click();
    const card = await order.boundingBox();
    assert.ok(card.x >= 0 && card.x + card.width <= width);
    assert.deepEqual(await openTasks(order), ['匹配与还原', '手机布局']);
    await page.locator('[data-do="layout:list"]').click();
    await page.locator('.readRow[aria-expanded=true]').press('Enter');
    assert.equal(await line.count(), 0);
    await page.locator('a[href="#tasks"]').click();
    const mobile = page.locator('.workCard').filter({ hasText: '手机布局' });
    await mobile.locator('.readToggle').click();
    assert.match(await mobile.locator('.inlineRecord').innerText(), /焦点位置/);
    await mobile.locator('.readMore').click();
    assert.match(await detail.innerText(), /手机布局/);
    await detail.locator('[data-do=close]').click();
    assert.equal(await mobile.locator('.inlineRecord').isVisible(), true);
    assert.deepEqual(errors, []);
    await page.close();
    console.log('PASS Markdown and inline records at ' + width + 'px');
  }
};
