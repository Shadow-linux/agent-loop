// Exercise an offline project round trip. Intercept the draft, never launch an app.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { execFileSync } = require('node:child_process');

module.exports = async function collaboration(browser) {
  const tmp = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'loop-collab-')));
  const root = path.join(tmp, '订单 & 导出 #1');
  const skill = path.resolve(__dirname, '../skills/agent-loop');
  const guide = path.join(root, 'AGENTS.md');
  const cli = cmd => JSON.parse(execFileSync(process.env.PYTHON || 'python3',
    ['-B', path.join(skill, 'scripts/loop.py'), cmd, '--root', root], {encoding: 'utf8'}));
  const page = await browser.newPage({ offline: true, reducedMotion: 'reduce' });
  page.setDefaultTimeout(4000);
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('request', req => { if (!req.url().startsWith('file:')) errors.push(req.url()); });
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'clipboard', { value: {writeText: text => {window.copied = text;}} });
    Object.defineProperty(window, 'localStorage', { get() { throw Error('disabled'); } });
  });
  const control = page.getByRole('switch', { name: '子 Agent 协作' });
  const draft = page.locator('#collabResponse');
  const enter = async (mode, width) => {
    const result = cli('board');
    assert.equal(result.collaboration.mode, mode);
    await page.setViewportSize({width, height: 810});
    await page.emulateMedia({ colorScheme: width < 900 ? 'dark' : 'light' });
    await page.goto(pathToFileURL(result.board).href);
    if (width < 900) await page.locator('[data-do=commands]:visible').first().click();
    await page.locator('[data-do=collaboration]:visible').first().click();
    assert.equal(await control.getAttribute('aria-checked'), String(mode === 'on'));
    return result;
  };
  try {
    fs.mkdirSync(root);
    const original = fs.readFileSync(path.join(skill, 'templates/root-AGENTS.md'), 'utf8');
    for (const [mode, width] of [['unset', 1280], ['on', 320], ['off', 1280]]) {
      const result = await enter(mode, width);
      const target = mode === 'on' ? 'off' : 'on';
      await control.press('Space');
      assert.equal(await control.getAttribute('aria-checked'), String(target === 'on'));
      assert.match(await draft.innerText(), /待应用/);
      assert.equal(await page.locator('#detail').evaluate(d => d.scrollWidth <= d.clientWidth), true);
      const url = new URL(await draft.locator('a').getAttribute('href'));
      assert.equal(url.protocol, 'codex:');
      assert.equal(url.hostname, 'new');
      assert.equal(url.searchParams.get('path'), root.split(path.sep).join('/'));
      await draft.locator('[data-do=copyPrompt]').click();
      const copied = await page.evaluate(() => window.copied);
      assert.equal(copied, url.searchParams.get('prompt'));
      assert.ok(copied.startsWith('$agent-loop ') && copied.includes(result.collaboration.key));
      assert.ok(copied.includes('check --collaboration'));
      assert.ok(copied.includes('保存为 ' + target));
      assert.deepEqual(cli('start').collaboration, result.collaboration);
      await control.press('Enter');
      assert.equal(await draft.locator('a').count(), 0);
      await page.keyboard.press('Escape');
      // Simulate the authorized Codex edit, separately from page interaction.
      if (mode !== 'off') fs.writeFileSync(guide, original.replace('collaboration: off', 'collaboration: ' + target));
    }
    // The regular Git path works too. A same-named copy can only copy the original request.
    fs.mkdirSync(path.join(root, '.git'));
    const git = await enter('off', 1280);
    await control.click();
    assert.equal(new URL(await draft.locator('a').getAttribute('href')).searchParams.get('path'),
      root.split(path.sep).join('/'));
    const other = path.join(tmp, 'copy', path.basename(root), '.git', 'agent-loop', 'dashboard.html');
    fs.mkdirSync(path.dirname(other), {recursive: true});
    fs.copyFileSync(git.board, other);
    await page.goto(pathToFileURL(other).href);
    await page.locator('.collabEntry').click();
    await control.click();
    assert.equal(await page.evaluate(() => localWorkspace()), '');
    assert.equal(await draft.locator('a').count(), 0);
    assert.ok((await draft.locator('.prompt').innerText()).includes(git.collaboration.key));
    await page.reload();
    await page.locator('.collabEntry').click();
    assert.equal(await control.getAttribute('aria-checked'), 'false');
    assert.equal(await draft.locator('.prompt').count(), 0);

    // Example data cannot hand off a request, even if a guide was included.
    const demo = path.join(tmp, 'example.html');
    fs.writeFileSync(demo, fs.readFileSync(git.board, 'utf8').replace(
      'id="board-data" type="application/json">{', 'id="board-data" type="application/json">{"example":true,'));
    await page.goto(pathToFileURL(demo).href);
    await page.locator('.collabEntry').click();
    await control.click();
    assert.match(await draft.innerText(), /示例/);
    assert.equal(await draft.locator('a,button').count(), 0);

    fs.writeFileSync(path.join(root, 'AGENTS.override.md'), 'Team rule. \n'.repeat(4000) + original);
    await enter('off', 1280);
    assert.match(await page.locator('#detail').innerText(), /引导较长/);
    await page.keyboard.press('Escape');
    fs.writeFileSync(path.join(root, 'AGENTS.override.md'), '');
    await enter('unknown', 1280);
    assert.equal(await control.isDisabled(), true);
    assert.equal(await draft.locator('a,button').count(), 0);
    assert.deepEqual(errors, []);
    console.log('PASS collaboration drafts, project readback, copied and example pages, disabled storage and ambiguous override');
  } finally {
    await page.close();
    fs.rmSync(tmp, {recursive: true, force: true});
  }
};
