// Run real disclosures and the Markdown reader on the exported offline notebook.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const { pathToFileURL } = require('node:url');

function exportBoard(root, host = 'codex') {
  const cli = path.join(__dirname, '../skills/agent-loop/scripts/loop.py');
  return JSON.parse(execFileSync(process.env.PYTHON || 'python3',
    ['-B', cli, 'board', '--root', root, '--host', host], { encoding: 'utf8' })).board;
}

async function checkManagedProjects(browser) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'loop-manage-'));
  const page = await browser.newPage({ offline: true, reducedMotion: 'reduce' });
  try {
    const index = path.join(root, 'agent-loop/memory/portfolio.md');
    fs.mkdirSync(path.dirname(index), { recursive: true });
    const initial = '# 工作室索引\n[普通参考](../../film/AGENTS.md)\n';
    fs.writeFileSync(index, initial);
    const url = pathToFileURL(exportBoard(root)).href;
    const requests = [], errors = [];
    page.on('request', req => { if (req.url().split('#')[0] !== url) requests.push(req.url()); });
    page.on('pageerror', err => errors.push(err.message));
    await page.goto(url);
    const entry = page.locator('aside [data-do=manage]'), panel = page.locator('#detailbody');
    assert.ok(await entry.isVisible());
    await entry.click();
    assert.match(await panel.innerText(), /未发现可显示的管理记录/);
    assert.equal(await panel.locator('.noteLink').count(), 0);
    await page.keyboard.press('Escape');
    const body = initial + '- 管理子项目 [A & B](../../hidden%20child/AGENTS.md)\n' +
      '- 管理子项目 [remove ./not-a-command](../../private/AGENTS.md)\n' +
      '- 管理子项目 [remove 微风](../../second/AGENTS.md)\n' +
      '- 管理子项目 [remove 微风](../../third/AGENTS.md)\n' +
      '## 候选项目\n- 管理子项目 [仅候选](../../fourth/AGENTS.md)\n';
    fs.writeFileSync(index, body);
    for (const [host, prefix] of [['codex', '$'], ['dsh', '/']]) {
      assert.equal(pathToFileURL(exportBoard(root, host)).href, url);
      await page.reload();
      await page.evaluate(() => Object.defineProperty(navigator, 'clipboard', {configurable: true,
        value: {writeText: async text => { window.clip = text; }}}));
      assert.match(await entry.innerText(), /3/);
      await entry.focus();
      await page.keyboard.press('Enter');
      const list = panel.locator('.noteLink');
      assert.equal(await list.count(), 3);
      assert.match(await panel.innerText(), /同名.*路径/);
      assert.doesNotMatch(await panel.innerText(), /仅候选/);
      assert.match(await list.first().innerText(), /A & B/);
      assert.match(await list.last().innerText(), /remove 微风/);
      assert.doesNotMatch(await page.content(), /hidden%20child|second\/AGENTS|not-a-command/);
      assert.equal(await panel.locator('a').count(), 0);
      const prompts = panel.locator('.commandExample');
      const cmd = prefix + 'loop-manage';
      await prompts.first().locator('button').click();
      assert.equal(await page.evaluate(() => window.clip), cmd);
      const input = panel.locator('#childPath');
      assert.equal(await input.inputValue(), '');
      for (const bad of ['../sibling', './x/../../y', 'remove ./app', './', 'https://example.org', './a\u202eb']) {
        await input.fill(bad);
        assert.equal(await panel.locator('.commandExample:visible').count(), 1);
      }
      const file = './产品/Kite Studio & QA';
      await input.fill(file);
      assert.equal(await panel.locator('.commandExample:visible').count(), 3);
      for (const [i, arg] of ['', ' ' + file, ' remove ' + file].entries()) {
        await prompts.nth(i).locator('button').click();
        assert.equal(await page.evaluate(() => window.clip), cmd + arg);
      }
      await input.fill('./<img src=x>');
      assert.equal(await panel.locator('img').count(), 0);
      await list.first().click();
      assert.match(await panel.innerText(), /工作室索引/);
      await page.keyboard.press('Escape');
      await page.locator('#openCommands').click();
      await panel.locator('[data-do=manage]').click();
      assert.equal(await input.inputValue(), '');
      await page.keyboard.press('Escape');
      assert.equal(fs.readFileSync(index, 'utf8'), body);
      assert.equal(fs.existsSync(path.join(root, 'hidden child')), false);
    }
    assert.deepEqual(requests, []);
    assert.deepEqual(errors, []);
    console.log('PASS one-way managed project list, parent-only notes, safe command copies and both host prefixes');
  } finally {
    await page.close();
    fs.rmSync(root, { recursive: true, force: true });
  }
}

async function checkProjectLinks(browser) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'loop-links-'));
  const page = await browser.newPage({ offline: true, reducedMotion: 'reduce' });
  try {
    const notes = path.join(root, '.agent-loop');
    fs.mkdirSync(path.join(notes, 'memory'), { recursive: true });
    fs.writeFileSync(path.join(notes, 'memory', 'studio.md'),
      '# 工作室索引\n查[剪辑规范](../../film/agent-loop/memory/captions.md#rules)。\n');
    const url = pathToFileURL(exportBoard(root)).href;
    const requests = [];
    page.on('request', req => { if (req.url().split('#')[0] !== url) requests.push(req.url()); });
    await page.goto(url);
    assert.match(await page.locator('#content').innerText(), /关联项目线索/);
    assert.doesNotMatch(await page.locator('.goalSummary').innerText(), /从一个目标开始/);
    await page.getByRole('button', { name: /工作室索引/ }).click();
    assert.match(await page.locator('#detailbody').innerText(), /剪辑规范/);
    assert.equal(await page.locator('#detailbody a').count(), 0);
    assert.doesNotMatch(await page.content(), /captions\.md/);
    await page.keyboard.press('Escape');
    fs.mkdirSync(path.join(notes, 'goals'));
    fs.writeFileSync(path.join(notes, 'goals', 'theme.md'),
      '# 配色\n已暂停，等待试用。\n## 横幅\n下一步：调整绿色。\n');
    exportBoard(root);
    await page.reload();
    assert.doesNotMatch(await page.locator('.goalSummary').innerText(), /关注目标|当前优先/);
    assert.match(await page.locator('.nextNotes').innerText(), /按时间|按记录时间/);
    assert.match(await page.locator('.nextNotes').innerText(), /优先级/);
    assert.equal(await page.getByRole('button', { name: /工作室索引/ }).count(), 1);
    for (let i = 1; i <= 3; i++) {
      fs.writeFileSync(path.join(notes, 'goals', 'item-' + i + '.md'),
        '# 协作 ' + i + '\n## [手册](../../remote/AGENTS.md)\n仅供查阅。\n');
    }
    exportBoard(root);
    await page.reload();
    const links = page.locator('.projectLinks');
    await links.locator('summary').focus();
    assert.equal(await links.getByRole('button').count(), 0);
    await page.keyboard.press('Enter');
    assert.equal(await links.getByRole('button').count(), 4);
    await links.getByRole('button', { name: /协作 2/ }).click();
    assert.match(await page.locator('#detailbody').innerText(), /手册/);
    assert.doesNotMatch(await page.content(), /remote\/AGENTS/);
    assert.deepEqual(requests, []);
    console.log('PASS local-only cross-project hints, keyboard access and recorded next steps');
  } finally {
    await page.close();
    fs.rmSync(root, { recursive: true, force: true });
  }
}

async function checkTimes(browser) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'loop-times-'));
  try {
    const notes = path.join(root, '.agent-loop');
    for (const dir of ['goals', 'memory']) fs.mkdirSync(path.join(notes, dir), { recursive: true });
    const write = (name, text) => {
      const file = path.join(notes, name);
      fs.writeFileSync(file, text);
      const edited = new Date('2018-08-08T12:00:00');
      fs.utimesSync(file, edited, edited);
    };
    write('goals/orders.md', '# 订单\n创建：2026-11-16 08:00 +08:00\n已交付：2026-11-16 09:00 +08:00 首稿。\n' +
      '## 界面\nCreated: 2026-11-16T00:45:00Z\n进展：2026-11-16 08:50 +08:00 调整文案。\n' +
      '已交付：2026-11-16 09:10 +08:00 预览已发。\n已核验：2026-11-16 09:20 +08:00 标签准确。\n' +
      '## 说明\n创建：2026-11-16 08:55 +08:00\n## 旧稿\n下一步：2028-01-01 再看。\n' +
      '## 返工\n已核验：2026-11-16 08:10 +08:00 旧稿通过。\n进展：2026-11-16 08:40 +08:00 修改新稿。\n');
    write('goals/items.md', '# 商品\n更新：2026-11-16 08:30 +08:00 缩小范围。\n');
    write('memory/policy.md', '# 规则\n创建：2026-11-16 08:00 +08:00\n保留例外。\n## 变更记录\n' +
      '- 2026-11-14 增加说明。\n- 2026-11-16 09:20 +08:00 说明适用范围。\n');
    write('memory/new.md', '# 编号\n创建：2026-11-16 08:00 +08:00\n保留前导零。\n');
    write('memory/old.md', '# 旧约定\n按原文复查。\n');
    const board = exportBoard(root);
    for (const [width, timezoneId, local] of [
      [320, 'America/Los_Angeles', '2026/11/15 17:20'], [1280, 'Asia/Shanghai', '2026/11/16 09:20'],
    ]) {
      const page = await browser.newPage({ offline: true, reducedMotion: 'reduce', timezoneId,
        viewport: { width, height: 900 }, colorScheme: width === 320 ? 'dark' : 'light' });
      page.setDefaultTimeout(4000);
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      const card = name => page.locator('.workCard').filter({ has: page.getByText(name, { exact: true }) });
      const row = name => page.locator('tr[data-open]').filter({ has: page.getByText(name, { exact: true }) });
      const detail = page.locator('#detailbody > .actionDate');
      const stamp = async (scope, label, hm) => {
        const time = scope.locator('time[datetime="2026-11-16T' + hm + ':00Z"]');
        assert.equal(await time.count(), 1, label + ' ' + hm);
        assert.ok((await time.locator('..').innerText()).includes(label));
        if (hm === '01:20') assert.equal(await time.innerText(), local);
      };
      const fits = async () => assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
      await page.goto(pathToFileURL(board).href + '#overview');
      assert.equal(await page.locator('.timeline li').count(), 7, 'creation is not progress');
      assert.doesNotMatch(await page.locator('.goalSummary .callout').innerText(), /\+08:00/);
      await page.locator('a[href="#needs"]:visible').first().click();
      await stamp(card('订单').locator('.cardTop'), '子任务', '01:20');
      await stamp(card('商品').locator('.cardTop'), '更新', '00:30');
      await card('订单').locator('.cardTitle').click();
      await stamp(detail, '创建', '00:00');
      await stamp(detail, '交付', '01:00');
      await stamp(detail, '子任务', '01:20');
      assert.doesNotMatch(await detail.innerText(), /核验|文件/);
      await page.keyboard.press('Escape');
      await page.locator('a[href="#tasks"]:visible').first().click();
      await stamp(card('界面').locator('.cardTop'), '核验', '01:20');
      await stamp(card('返工').locator('.cardTop'), '进展', '00:40');
      assert.match(await card('返工').locator(':scope > p').innerText(), /08:10 \+08:00 旧稿通过/);
      assert.equal(await card('界面').locator(':scope > p').innerText(), '标签准确。');
      await stamp(card('说明').locator('.cardTop'), '创建', '00:55');
      assert.equal(await page.locator('.lane[aria-label="待推进"] .cardTitle').count(), 2);
      assert.equal(await card('旧稿').locator('time').count(), 0);
      await card('旧稿').locator('.readToggle').click();
      assert.match(await card('旧稿').innerText(), /创建时间未记录/);
      assert.doesNotMatch(await card('旧稿').innerText(), /2018-08-08/);
      await card('界面').locator('.readToggle').click();
      const dates = card('界面').locator('.actionDate');
      assert.match(await dates.innerText(), /本机时间/);
      assert.match(await card('界面').locator('.evidence').innerText(), /09:20 \+08:00 标签准确/);
      await stamp(dates, '创建', '00:45');
      await stamp(dates, '进展', '00:50');
      await stamp(dates, '交付', '01:10');
      await stamp(dates, '核验', '01:20');
      await fits();
      await page.locator('[data-do="layout:list"]').click();
      await stamp(row('界面'), '核验', '01:20');
      await stamp(row('说明'), '创建', '00:55');
      await fits();
      await page.locator('a[href="#memory"]:visible').first().click();
      await page.locator('[data-do="view:list"]').click();
      assert.deepEqual(await page.locator('#table .rowbutton .mono').allTextContents(), ['policy', 'new', 'old']);
      await stamp(row('规则'), '变更', '01:20');
      await stamp(row('编号'), '创建', '00:00');
      assert.match(await row('旧约定').innerText(), /2018-08-08（文件修改）/);
      await row('规则').locator('.rowbutton').click();
      await stamp(detail, '创建', '00:00');
      await stamp(detail, '变更', '01:20');
      assert.equal(await page.locator('#detail time[datetime="2026-11-14"]').innerText(), '2026-11-14');
      await page.keyboard.press('Escape');
      await page.locator('[data-do="view:history"]').click();
      const history = page.locator('#content .timeline');
      assert.equal(await history.first().getByText('创建记忆').count(), 2);
      assert.equal(await history.last().locator('li').count(), 1);
      assert.match(await history.last().innerText(), /旧约定/);
      await fits();
      assert.deepEqual(errors, []);
      await page.close();
    }
    console.log('PASS separate creation, activity, task and file dates across time zones');
  } finally {
    fs.rmSync(root, { recursive: true, force: true });
  }
}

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
    const board = exportBoard(root);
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
    exportBoard(root);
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
    exportBoard(root);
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
    exportBoard(root);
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
    exportBoard(root);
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
    // A longer goal can put this button below the fold. Measure the disclosure after keyboard focus.
    await all.focus();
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
  await checkTimes(browser);
  await checkProjectLinks(browser);
  await checkManagedProjects(browser);
};
