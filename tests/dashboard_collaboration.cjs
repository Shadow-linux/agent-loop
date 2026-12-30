// Exercise a real snapshot. The page only copies commands, never changes the project.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { execFileSync } = require('node:child_process');

async function checkTeamReveal(page) {
  const entry = page.locator('.collabEntry');
  const title = entry.getByText('Agent Team', {exact: true});
  await page.mouse.move(700, 100);
  const staticLabel = async () => {
    const plain = await title.evaluate(el => {
      const style = getComputedStyle(el);
      // Forced colors can override the final paint independently of the computed fill.
      return !el.getAnimations().length && style.backgroundImage === 'none' &&
        style.webkitTextFillColor !== 'rgba(0, 0, 0, 0)';
    });
    assert.ok(plain, 'The static label must be legible without a gradient');
  };
  await staticLabel();
  for (const colorScheme of ['light', 'dark']) {
    await page.emulateMedia({ colorScheme, reducedMotion: 'no-preference' });
    const motion = await title.evaluate(el => {
      const animations = el.parentElement.getAnimations({subtree: true}).filter(a =>
        a.effect.getTiming().iterations === Infinity);
      const [sweep] = animations;
      if (animations.length !== 1 || sweep.effect.target !== el) return null;
      sweep.pause();
      const sample = time => {
        sweep.currentTime = time;
        return {
          position: getComputedStyle(el).backgroundPositionX,
          rects: [...el.parentElement.children].map(child => child.getBoundingClientRect().toJSON()),
        };
      };
      return {
        period: sweep.effect.getTiming().duration,
        gradient: getComputedStyle(el).backgroundImage,
        frames: [0, 750, 1500, 4700, 5750].map(sample),
      };
    });
    assert.ok(motion, 'Only the Agent Team title should have a looping reveal');
    assert.equal(motion.period, 5000);
    assert.match(motion.gradient, /linear-gradient/);
    const [start, middle, end, held, next] = motion.frames;
    assert.deepEqual([start.position, middle.position, end.position], ['100%', '50%', '0%']);
    assert.deepEqual(end, held);
    assert.deepEqual(middle, next);
    for (const frame of motion.frames) assert.deepEqual(frame.rects, start.rects);
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await staticLabel();
  }
  await page.emulateMedia({ colorScheme: 'light', reducedMotion: 'no-preference', forcedColors: 'active' });
  await staticLabel();
  await page.emulateMedia({ media: 'print', forcedColors: 'none' });
  await staticLabel();
  await page.emulateMedia({ media: 'screen', reducedMotion: 'reduce' });
  assert.equal(await entry.getByText('已关闭').count(), 1);
  console.log('PASS Agent Team reveal, 5s period, stable layout, light/dark and static fallbacks');
}

module.exports = async function collaboration(browser) {
  const tmp = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'loop-collab-')));
  const root = path.join(tmp, '订单 & 导出 #1');
  const skill = path.resolve(__dirname, '../skills/agent-loop');
  const guide = path.join(root, 'AGENTS.md');
  const cli = (cmd, ...args) => JSON.parse(execFileSync(process.env.PYTHON || 'python3',
    ['-B', path.join(skill, 'scripts/loop.py'), cmd, '--root', root, ...args], {encoding: 'utf8'}));
  const page = await browser.newPage({ offline: true, reducedMotion: 'reduce' });
  page.setDefaultTimeout(4000);
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('request', req => { if (!req.url().startsWith('file:')) errors.push(req.url()); });
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'clipboard', { value: {writeText: text => {window.copied = text;}} });
    Object.defineProperty(window, 'localStorage', { get() { throw Error('disabled'); } });
  });
  const draft = page.locator('#collabResponse');
  const status = page.locator('.collabPanel .pill');
  const enter = async (mode, width) => {
    const result = cli('board');
    assert.equal(result.collaboration.mode, mode);
    await page.setViewportSize({width, height: 810});
    await page.emulateMedia({ colorScheme: width < 900 ? 'dark' : 'light' });
    await page.goto(pathToFileURL(result.board).href);
    assert.match(await page.locator('.collabEntry').textContent(), /Agent Team/);
    if (width <= 960) {
      await page.locator('[data-do=commands]:visible').first().click();
      const teamCommand = page.locator('.cmds li').filter({hasText: '$loop-team'});
      assert.equal(await teamCommand.locator('b').innerText(), 'Loop Team');
      assert.match(await teamCommand.innerText(), /on 2/);
      assert.equal(await teamCommand.locator('.prompt').innerText(), '$loop-team');
    }
    await page.locator('[data-do=collaboration]:visible').first().click();
    assert.equal(await page.locator('.collabPanel h3').innerText(), 'Agent Team');
    assert.equal(await page.locator('.collabPanel').getByRole('switch').count(), 0);
    assert.ok((await page.locator('.collabPanel').innerText()).includes(path.basename(root)));
    const badge = page.locator('[data-collab-mode]');
    const label = {on: '已开启', off: '已关闭', unset: '未设置', unknown: '待核对'}[mode];
    assert.equal(await badge.textContent(), label);
    assert.equal(await status.textContent(), label);
    const colors = el => [getComputedStyle(el).color, getComputedStyle(el).backgroundColor];
    const palette = await badge.evaluate(colors);
    assert.deepEqual(palette, await status.evaluate(colors));
    assert.notEqual(palette[1], 'rgba(0, 0, 0, 0)');
    if (mode === 'on' || mode === 'off') {
      const [red, green] = palette[0].match(/\d+/g).map(Number);
      assert.ok(mode === 'on' ? green > red : red > green);
    }
    if (width > 960) {
      assert.ok(await badge.isVisible());
      assert.ok(await page.locator('aside').evaluate(el => el.scrollWidth <= el.clientWidth));
      assert.ok(await page.locator('.collabEntry').evaluate(el =>
        [el, ...el.children].every(child => child.scrollWidth <= child.clientWidth)));
    }
    assert.equal(await draft.locator('a').count(), 0);
    return result;
  };
  const commands = draft.locator('.commandExample');
  const enable = ['$loop-team on 2', '$loop-team on'];
  try {
    fs.mkdirSync(root);
    const original = fs.readFileSync(path.join(skill, 'templates/root-AGENTS.md'), 'utf8');
    for (const [mode, width] of [['unset', 1280], ['on', 1280], ['off', 320]]) {
      const result = await enter(mode, width);
      const target = mode === 'on' ? 'off' : 'on';
      const expected = target === 'on' ? enable : ['$loop-team off'];
      assert.deepEqual(await commands.locator('.prompt').allTextContents(), expected);
      if (target === 'on') {
        const hint = await commands.first().innerText();
        assert.match(hint, /最多同时使用 2 个子 Agent/);
        assert.match(hint, /不含主 Agent/);
        assert.match(await commands.last().innerText(), /沿用 Codex 当前的并发上限/);
      } else {
        assert.match(await commands.first().innerText(), /保留.*并发上限/);
      }
      assert.doesNotMatch(await draft.innerText(), /核对码|loop\.py/);
      assert.equal(await draft.locator('button').count(), expected.length);
      for (const [i, command] of expected.entries()) {
        const row = commands.nth(i);
        assert.ok(await row.locator('.prompt').isVisible());
        await row.getByRole('button', {name: /复制/}).press('Enter');
        assert.equal(await page.evaluate(() => window.copied), command);
      }
      assert.equal(await page.locator('#detail').evaluate(d => d.scrollWidth <= d.clientWidth), true);
      assert.deepEqual(cli('check', '--collaboration').collaboration, result.collaboration);
      assert.deepEqual(cli('start').collaboration, result.collaboration);
      assert.ok(!fs.existsSync(path.join(root, '.codex')));
      await page.keyboard.press('Escape');
      // Simulate the authorized Codex edit, separately from page interaction.
      if (mode !== 'off') {
        fs.writeFileSync(guide, original.replace('collaboration: off', 'collaboration: ' + target));
        assert.notEqual(cli('check', '--collaboration').collaboration.key, result.collaboration.key);
      }
    }
    // Copying a snapshot cannot bind either command to a different project.
    fs.mkdirSync(path.join(root, '.git'));
    const initial = await enter('off', 961);
    assert.deepEqual(await commands.locator('.prompt').allTextContents(), enable);
    const other = path.join(tmp, 'copy', path.basename(root), '.git', 'agent-loop', 'dashboard.html');
    fs.mkdirSync(path.dirname(other), {recursive: true});
    fs.copyFileSync(initial.board, other);
    await page.goto(pathToFileURL(other).href);
    await page.locator('.collabEntry').click();
    assert.equal(await draft.locator('a').count(), 0);
    // Clipboard denied. The manual selection must match exactly.
    await page.evaluate(() => { navigator.clipboard.writeText = () => Promise.reject(Error('denied')); });
    for (const [i, command] of enable.entries()) {
      await commands.nth(i).getByRole('button', {name: /复制/}).click();
      await commands.nth(i).getByText('请手动复制').waitFor();
      assert.equal(await page.evaluate(() => window.getSelection().toString()), command);
    }
    await page.reload();
    await page.locator('.collabEntry').click();
    assert.equal(await status.textContent(), '已关闭');
    assert.deepEqual(await commands.locator('.prompt').allTextContents(), enable);

    // The snapshot reports a saved project limit, never the number of live agents.
    const config = path.join(root, '.codex', 'config.toml');
    fs.mkdirSync(path.dirname(config));
    const configText = '[agents]\nmax_concurrent_threads_per_session = 1\n';
    fs.writeFileSync(config, configText);
    const hasToml = execFileSync(process.env.PYTHON || 'python3',
      ['-B', '-c', 'import sys; print(int(sys.version_info >= (3, 11)))'], {encoding: 'utf8'}).trim() === '1';
    const capped = await enter('off', 1280);
    assert.equal(capped.collaboration.projectLimit, hasToml ? 1 : undefined);
    assert.deepEqual(await commands.locator('.prompt').allTextContents(), enable);
    if (hasToml) assert.match(await commands.first().innerText(), /保留.*1 个/);
    fs.writeFileSync(config, '[agents]\nmax_threads = 4\n');
    await enter('off', 1280);
    if (hasToml) assert.match(await commands.last().innerText(), /4 个子 Agent/);
    fs.writeFileSync(config, configText);
    fs.writeFileSync(guide, original.replace('collaboration: off', 'collaboration: on'));
    await enter('on', 1280);
    assert.equal(await draft.locator('.prompt').innerText(), '$loop-team off');
    if (hasToml) {
      assert.match(await page.locator('.collabPanel').innerText(), /项目.*上限.*1 个子 Agent/);
    }
    assert.equal(fs.readFileSync(config, 'utf8'), configText);
    // A single notebook can be reopened in Harness. Its commands must never offer Codex settings.
    for (const mode of ['on', 'off']) {
      fs.writeFileSync(guide, original.replace('collaboration: off', 'collaboration: ' + mode));
      const harness = cli('board', '--host', 'dsh');
      assert.equal(harness.board, capped.board);
      await page.goto(pathToFileURL(harness.board).href);
      assert.match(await page.locator('.legal').innerText(), /\/loop-board/);
      await page.locator('#openCommands').click();
      const menu = page.locator('#detail');
      assert.match(await menu.innerText(), /DeepSeek Harness/);
      assert.equal(await menu.locator('.cmds li').filter({hasText: '/loop-team'}).locator('b').innerText(), 'Loop Team');
      assert.doesNotMatch(await menu.innerText(), /Codex|on 2|\$loop-/);
      const prompts = await menu.locator('.prompt').allTextContents();
      assert.deepEqual(prompts.map(p => p.split(' ')[0]), [
        '/agent-loop', '/agent-loop', '/loop-start', '/loop-check', '/loop-tidy', '/loop-board', '/loop-team', '/loop-manage',
      ]);
      await menu.locator('[data-do=collaboration]').click();
      assert.equal(await menu.locator('.collabPanel h3').innerText(), 'Agent Team');
      assert.doesNotMatch(await menu.innerText(), /Codex|on 2|1 个子 Agent/);
      const command = '/loop-team ' + (mode === 'on' ? 'off' : 'on');
      assert.deepEqual(await commands.locator('.prompt').allTextContents(), [command]);
      await commands.getByRole('button', {name: /复制/}).click();
      assert.equal(await page.evaluate(() => window.copied), command);
      assert.equal(fs.readFileSync(config, 'utf8'), configText);
      await page.keyboard.press('Escape');
    }
    fs.unlinkSync(config);
    fs.writeFileSync(guide, original);
    const git = await enter('off', 1280);
    await page.keyboard.press('Escape');
    await checkTeamReveal(page);

    // Example data cannot hand off a request, even if a guide was included.
    const demo = path.join(tmp, 'example.html');
    fs.writeFileSync(demo, fs.readFileSync(git.board, 'utf8').replace(
      'id="board-data" type="application/json">{', 'id="board-data" type="application/json">{"example":true,'));
    await page.goto(pathToFileURL(demo).href);
    await page.locator('.collabEntry').click();
    assert.match(await draft.innerText(), /示例/);
    assert.equal(await draft.locator('a,button').count(), 0);

    // A damaged snapshot must not offer a request even if a value coerces to a known mode.
    for (const [field, invalid] of [['key', 'invalid'], ['mode', ['unknown']], ['mode', ['on']]]) {
      const broken = path.join(tmp, field + '-' + invalid + '.html');
      const settings = JSON.stringify(git.collaboration);
      fs.writeFileSync(broken, fs.readFileSync(git.board, 'utf8').replace(settings,
        JSON.stringify({...git.collaboration, [field]: invalid})));
      await page.goto(pathToFileURL(broken).href);
      await page.locator('.collabEntry').click();
      assert.match(await draft.innerText(), /核对/);
      assert.equal(await draft.locator('a,button,.prompt').count(), 0);
    }

    fs.writeFileSync(path.join(root, 'AGENTS.override.md'), 'Team rule. \n'.repeat(4000) + original);
    await enter('off', 1280);
    assert.match(await page.locator('#detail').innerText(), /引导较长/);
    await page.keyboard.press('Escape');
    fs.writeFileSync(path.join(root, 'AGENTS.override.md'), '');
    await enter('unknown', 1280);
    assert.equal(await draft.locator('a,button').count(), 0);
    assert.deepEqual(errors, []);
    console.log('PASS team badges and copy-only commands, project readback, clipboard fallback, demo and ambiguous override');
  } finally {
    await page.close();
    fs.rmSync(tmp, {recursive: true, force: true});
  }
};
