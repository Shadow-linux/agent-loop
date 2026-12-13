// Use the dashboard printed by examples/local_delivery.py --media --out <new folder>.
'use strict';
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

async function cancelledHistory(browser, errors) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'loop-cancel-'));
  const cli = path.resolve(__dirname, '../scripts/loop.py');
  const call = (args, payload) => JSON.parse(execFileSync(
    process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3'),
    ['-B', cli, ...args, '--root', root], { cwd: root, input: JSON.stringify(payload), encoding: 'utf8' }
  ));
  try {
    let { work } = call(['start', '--plan', '-'], {
      goal: '交付预告', tasks: [{ check: '清单可用' }, { check: '核对配音' }]
    });
    const report = payload => {
      work = call(['report', '--work', work.id, '--revision', String(work.revision)], payload).work;
    };
    fs.writeFileSync(path.join(root, 'preview.txt'), 'preview');
    report({ result: 'pass', task: 'T001', before: 'initially missing', files: ['preview.txt'],
      verification: '检查清单成功', review: '已复核清单', drift: 'none' });
    report({ result: 'blocked', task: 'T002', evidence: '还需确认配音' });
    report({ result: 'cancel', authority: 'human', evidence: '用户明确撤销预告' });
    const url = pathToFileURL(call(['board']).board).href;
    for (const width of [390, 1440]) {
      const page = await browser.newPage({ offline: true, reducedMotion: 'reduce', viewport: { width, height: 940 } });
      page.setDefaultTimeout(4000);
      page.on('pageerror', e => errors.push(e.message));
      page.on('request', r => { if (r.url().split('#')[0] !== url) errors.push(r.url()); });
      await page.goto(url + '#tasks');
      const cards = page.locator('.workExtra[data-group="历史"] .workCard');
      assert.equal(await cards.count(), 2);
      for (const id of ['T001', 'T002']) {
        const card = cards.filter({ hasText: id });
        assert.match(await card.innerText(), /已撤销/);
        await card.locator('.cardTitle').click();
        const detail = await page.locator('#detail').innerText();
        assert.doesNotMatch(detail, /需要复验|本轮已验证|本轮尚未验证/);
        assert.equal(await page.locator('#detail .callout').count(), 0);
        if (id === 'T001') {
          assert.match(detail, /检查清单成功/);
          assert.match(detail, /撤销前的验证记录/);
          assert.match(await card.innerText(), /撤销前的验证记录/);
        } else {
          assert.match(detail, /撤销时没有验证记录/);
          assert.match(detail, /执行回报[\s\S]*受阻[\s\S]*还需确认配音/);
        }
        await page.locator('[data-do="close"]:visible').first().click();
      }
      await page.locator('a[href="#overview"]').click();
      assert.match(await page.locator('#content').innerText(), /已撤销的验收项/);
      assert.doesNotMatch(await page.locator('#content').innerText(), /[12] \/ 2 项已验证|各项结果已验证/);
      await page.close();
      console.log('PASS · cancelled history · ' + width);
    }
  } finally {
    fs.rmSync(root, { recursive: true, force: true });
  }
}

async function longNodeDetails(page, width) {
  // A real clip request wrapped beyond three lines. Keyboard users must be
  // able to read both the full title and the evidence, then select a peer.
  const panel = page.locator('#kInspector');
  await panel.evaluate(el => {
    el.querySelector('.bio h3').textContent = '按指定顺序剪辑 source.mp4，保留原始尺寸和帧率并核对音量。'.repeat(4);
    el.querySelector('.bio p').textContent = '原片与成片逐帧核对，复查交接证据和相关任务。'.repeat(50);
  });
  const clipped = await panel.locator('.bio h3, .bio p').evaluateAll(nodes =>
    nodes.filter(el => el.scrollHeight > el.clientHeight + 1).map(el => el.tagName));
  assert.deepEqual(clipped, [], 'No separate scrollers for node titles or paragraphs');
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
  if (width < 1280) return;
  await panel.focus();
  assert.equal(await panel.evaluate(el => document.activeElement === el), true);
  await page.keyboard.press('PageDown');
  await page.waitForFunction(() => document.querySelector('#kInspector').scrollTop > 0);
  await page.keyboard.press('Tab');
  assert.equal(await panel.locator('.switchLinks button').first().evaluate(el => document.activeElement === el), true);
  await panel.locator('.links button').first().click();
  assert.doesNotMatch(await panel.locator('h3').innerText(), /剪辑 source\.mp4/);
  assert.equal(await panel.evaluate(el => el.scrollTop), 0);
}

async function main() {
  const url = pathToFileURL(process.argv[2]).href;
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  const errors = [];
  try {
    for (const width of [320, 390, 820, 1280, 1990]) {
      const page = await browser.newPage({ offline: true, colorScheme: width % 3 ? 'light' : 'dark',
        reducedMotion: 'reduce', viewport: { width, height: 930 } });
      page.setDefaultTimeout(4000);
      page.on('pageerror', e => errors.push(e.message));
      page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
      page.on('request', r => { if (r.url().split('#')[0] !== url) errors.push(r.url()); });
      const detail = page.locator('#detail');
      const click = key => page.locator('[data-do="' + key + '"]:visible').first().click();
      const view = async name => {
        await page.locator('a[href="#' + name + '"]').click();
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
      };
      await page.goto(url + '#memory');
      const inspector = page.locator('#kInspector');
      assert.match(await inspector.innerText(), /首镜取 2–6 秒/);
      assert.match(await inspector.innerText(), /前一版本/);
      assert.equal(await inspector.locator('li').count(), 4); // source, prior, two actual uses
      await click('memoryHelp');
      assert.match(await detail.innerText(), /未完成|正在执行/);
      await click('close');
      await inspector.getByText('查看详情').click();
      assert.match(await detail.innerText(), /原始|来源文件/);
      assert.match(await detail.innerText(), /素材清单/);
      await detail.getByText('首镜取 1–4 秒', { exact: true }).first().click();
      assert.match(await detail.innerText(), /后续版本/);
      assert.match(await detail.innerText(), /导出中文清单/);
      await click('close');
      await click('view:history');
      assert.match(await page.locator('#content').innerText(), /更新 · 读取 raw.csv/);
      await click('view:list');
      await page.fill('#search', '素材清单');
      assert.equal(await page.locator('.rowbutton').count(), 3);
      await view('tasks');
      assert.equal(await page.locator('.workCard').count(), 4);
      assert.equal(await page.locator('.workCard .goalLink').count(), 4);
      assert.match(await page.locator('.workCard').filter({ hasText: '导出中文清单' }).innerText(), /生成去重后的剪辑清单/);
      assert.match(await page.locator('.workCard').filter({ hasText: '导出中文清单' }).innerText(), /交付时已验证/);
      await page.locator('.workCard').filter({ hasText: '剪辑并检查样片' }).locator('.goalLink').click();
      assert.match(await detail.innerText(), /preview.mp4/);
      await click('close');
      await page.getByText('导出中文清单', { exact: true }).first().click();
      assert.match(await detail.innerText(), /修复复验/);
      assert.match(await detail.innerText(), /按原顺序去重/);
      assert.match(await detail.innerText(), /交付时已验证/);
      assert.doesNotMatch(await detail.innerText(), /本轮已验证/);
      assert.doesNotMatch(await detail.innerText(), /更新取片时间/);
      await click('close');
      await click('layout:list');
      await page.fill('#search', 'T001');
      assert.equal(await page.locator('.rowbutton').count(), 2);
      await view('needs');
      await page.getByText('按新清单剪出 4 秒预览片', { exact: true }).first().click();
      assert.match(await detail.innerText(), /preview.mp4/);
      assert.match(await detail.innerText(), /整体验证/);
      await click('close');
      await view('overview');
      assert.match(await page.locator('#content').innerText(), /2 \/ 2 项已验证/);
      const info = await page.locator('#content').innerText();
      assert.match(info, /cut\.csv.*preview\.mp4/);
      assert.match(info, /4 秒测试片/);
      assert.equal(info.split('按新清单剪出 4 秒预览片').length - 1, 1);
      await view('tidy');
      assert.match(await page.locator('#content').innerText(), /观察尚未核实/);
      // Exercise the summary fallback before a handoff exists. The fixture
      // stays immutable on disk and each viewport gets a new browser context.
      const summaries = await page.evaluate(() => {
        const goal = needs.find(n => n.id === run.need);
        delete goal.handoff;
        Object.assign(run, { task: '', feature: '' });
        return ['cancelled', 'blocked', 'running', 'verified'].map(status => {
          Object.assign(run, { status, label: status });
          return overview().includes('各项结果已验证');
        });
      });
      assert.deepEqual(summaries, [false, false, false, true]);
      const labels = await page.evaluate(() => {
        const goal = by(needs, run.need);
        Object.assign(goal, { state: '执行中', handoff: {} });
        return [false, true].map(current => taskNote(tasks.find(t => (t.req === run.need) === current)));
      });
      assert.deepEqual(labels, ['交付时已验证', '本轮已验证']);
      await page.goto(url + '#memory');
      await page.reload();
      await longNodeDetails(page, width);
      await page.close();
      console.log('PASS · local delivery and memory · ' + width);
    }
    await cancelledHistory(browser, errors);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
}

main().catch(err => { console.error(err); process.exitCode = 1; });
