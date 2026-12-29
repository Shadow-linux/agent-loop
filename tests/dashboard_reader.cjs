// Run real disclosures and the Markdown reader on the exported offline notebook.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const { pathToFileURL } = require('node:url');

async function checkHandoffs(browser) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'loop-delivery-'));
  const page = await browser.newPage({ offline: true, reducedMotion: 'reduce' });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.setDefaultTimeout(4000);
  try {
    const goals = path.join(root, '.agent-loop/goals');
    fs.mkdirSync(goals, { recursive: true });
    fs.writeFileSync(path.join(goals, 'orders.md'),
      '# 订单\n已交付：已交给用户。\n## 标签\n已交付：修正文案。\n## 筛选\n已核验：清空保序。\n');
    const cli = path.join(__dirname, '../skills/agent-loop/scripts/loop.py');
    const exportBoard = () => JSON.parse(execFileSync(process.env.PYTHON || 'python3',
      ['-B', cli, 'board', '--root', root], { encoding: 'utf8' })).board;
    const board = exportBoard();
    await page.goto(pathToFileURL(board).href + '#tasks');
    const title = page.locator('.lane[aria-label="已交付"] .cardTitle');
    assert.equal(await title.innerText(), '标签');
    assert.equal(await page.locator('.lane[aria-label="已核验"] .cardTitle').innerText(), '筛选');
    await title.click();
    assert.match(await page.locator('#detail .handoff').innerText(), /修正文案/);
    assert.equal(await page.locator('#detail .evidence').count(), 0);
    await page.keyboard.press('Escape');
    await page.selectOption('#stageFilter', '已交付');
    await page.locator('[data-do="layout:list"]').click();
    assert.equal(await page.locator('.rowbutton').count(), 1);
    assert.match(await page.locator('#table').innerText(), /已交付/);
    await page.locator('a[href="#needs"]:visible').first().click();
    const bar = page.locator('.workCard progress');
    assert.equal(await bar.getAttribute('value'), '2');
    assert.equal(await bar.getAttribute('max'), '2');
    assert.match(await bar.getAttribute('aria-label'), /已交付 1 项.*已核验 1 项/);
    const memory = path.join(root, '.agent-loop/memory');
    fs.mkdirSync(memory);
    fs.writeFileSync(path.join(memory, 'order.md'), '# 规则\n[订单](../goals/orders.md)\n');
    fs.writeFileSync(path.join(goals, 'orders.md'),
      '# 订单\n## 标签\n已核验：上期样张。\n已交付：本期新稿。' + '字'.repeat(500) +
      '审批附件。\n## 筛选\n已核验：旧版通过。\n- [ ] 等待签字\n');
    exportBoard();
    await page.reload();
    await page.locator('a[href="#memory"]:visible').first().click();
    for (const [query, current] of [['审批附件', '本期新稿'], ['等待签字', '等待签字']]) {
      await page.fill('#kSearch', query);
      await page.locator('#kSearch').press('Enter');
      await page.locator('#kInspector').getByText(current, { exact: false }).first().waitFor();
    }
    fs.writeFileSync(path.join(goals, 'orders.md'),
      '# 订单\n已交付：完成旧版。\n\n### 本期要求\n- [x] 区分 007 和 7。\n' +
      '- [ ] 取消后**不再发送**。\n- 沿用用户时区。\n\n## 标签\n已核验：2026-11-16 09:20 +08:00 标签准确。\n');
    exportBoard();
    await page.goto(pathToFileURL(board).href + '#needs');
    await page.reload();
    await page.locator('[data-do="layout:board"]').click();
    const goal = page.locator('.workCard');
    assert.match(await goal.innerText(), /要求 1 \/ 3/);
    assert.match(await goal.innerText(), /1 \/ 1 项已核验/);
    await goal.locator('.readToggle').click();
    const checklist = goal.locator('.readRequirements');
    assert.equal(await checklist.locator('li').count(), 3);
    assert.equal(await checklist.locator('li strong').first().innerText(), '不再发送');
    assert.match(await checklist.innerText(), /待核对/);
    assert.match(await checklist.innerText(), /待落实/);
    assert.equal(await goal.locator('.inlineRecord .follow').count(), 0);
    await goal.locator('.cardTitle').click();
    assert.equal(await page.locator('#detail .readRequirements li').count(), 3);
    await page.keyboard.press('Escape');
    await page.locator('a[href="#tasks"]:visible').first().click();
    assert.equal(await page.locator('#table td time').first().getAttribute('datetime'), '2026-11-16T01:20:00Z');
    await page.locator('[data-do="layout:board"]').click();
    assert.equal(await page.locator('.workCard time').first().getAttribute('datetime'), '2026-11-16T01:20:00Z');
    await page.locator('a[href="#overview"]:visible').first().click();
    assert.match(await page.locator('.goalSummary').innerText(), /要求 1 \/ 3/);
    assert.match(await page.locator('.nextNotes').innerText(), /不再发送/);
    assert.equal(await page.locator('.timeline li').count(), 1);
    const current = '# 订单\n已交付：预览。\n## 筛选\n已核验：原版顺序正确。\n' +
      '已核验：pilot=True PRIVATE_INPUT\n';
    fs.writeFileSync(path.join(goals, 'orders.md'), current);
    exportBoard();
    assert.doesNotMatch(fs.readFileSync(board, 'utf8'), /PRIVATE_INPUT/);
    await page.goto(pathToFileURL(board).href + '#tasks');
    await page.reload();
    const card = page.locator('.workCard').filter({ hasText: '筛选' });
    assert.match(await card.innerText(), /核验说明已隐藏/);
    await card.locator('.cardTitle').click();
    const detail = page.locator('#detail');
    assert.match(await detail.innerText(), /核验说明已隐藏/);
    assert.doesNotMatch(await detail.innerText(), /原版顺序正确/);
    await detail.locator('details.readHistory summary').click();
    assert.match(await detail.innerText(), /原版顺序正确/);
    fs.writeFileSync(path.join(goals, 'orders.md'), current + '已核验：新版也保留原序。\n');
    exportBoard();
    await page.reload();
    assert.match(await page.locator('.lane[aria-label="已核验"]').innerText(), /新版也保留原序/);
    assert.doesNotMatch(await card.innerText(), /核验说明已隐藏/);
    assert.deepEqual(errors, []);
    console.log('PASS independent handoffs, progress, requirements, action dates, graph summaries and search');
  } finally {
    await page.close();
    fs.rmSync(root, { recursive: true, force: true });
  }
}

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
    await page.locator('a[href="#overview"]:visible').first().click();
    const inlineSize = page.locator('.noteLink > span > span strong').filter({ hasText: '320 px' });
    assert.equal(await inlineSize.evaluate(el => getComputedStyle(el).display), 'inline');
    await page.locator('a[href="#needs"]:visible').first().click();
    await order.locator('.cardTitle').click();
    assert.deepEqual(await openTasks(detail), ['手机布局']);
    assert.equal(await detail.locator('.markdown strong').first().textContent(), '原始排序');
    assert.equal(await detail.locator('.readAnswer code').textContent(), '390 px');
    assert.match(await detail.locator('.follow').innerText(), /320 px/);
    assert.equal(await detail.locator('.readAnswer:not([hidden]) > .follow:first-child').count(), 1);
    const top = (await all.boundingBox()).y;
    await all.press('Enter');
    assert.equal(await all.innerText(), '全部收起');
    assert.ok(Math.abs(top - (await all.boundingBox()).y) < 2);
    assert.equal(await detail.locator('.readAnswer li').count(), 2);
    assert.match(await detail.locator('.evidence').innerText(), /12 笔/);
    const verified = detail.locator('.readAnswer').filter({ hasText: '12 笔' });
    assert.match(await verified.innerText(), /跨页勾选/);
    assert.doesNotMatch(await verified.innerText(), /按名称排序/);
    const history = verified.locator('details summary');
    await history.press('Enter');
    assert.equal(await verified.locator('details strong').innerText(), '原始顺序');
    await history.press('Space');
    // Moving focus back from a distant history item can scroll a long dialog.
    // Folding it should still leave the newly focused control in place.
    await all.focus();
    const beforeFold = (await all.boundingBox()).y;
    await all.press('Space');
    assert.deepEqual(await openTasks(detail), []);
    assert.ok(Math.abs(beforeFold - (await all.boundingBox()).y) < 2);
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
  await checkHandoffs(browser);
};
