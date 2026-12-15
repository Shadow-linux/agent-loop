// Open the actual standalone exports with networking disabled.
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

function samples(directory) {
  const input = String.raw`
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd() / "examples"))
from briefs import examples
from brief import write_brief
for file in examples(sys.argv[1]):
    print(file)

table = "| Check | Result |\n| --- | --- |\n| A | B |"
attack = '</title><img src="https://example.invalid/" onerror="bad()"><script>bad()</script>@@JS@@'
print(write_brief(attack, "**Safe** [link](file:///private) ![image](https://example.invalid/)",
                  sections={"Evidence": table, "More": table + "\n\n- [x] Kept\n\n" + attack},
                  directory=sys.argv[1], language="en"))
`;
  return execFileSync(process.env.PYTHON || 'python3', ['-IB', '-', directory], {
    input, cwd: path.resolve(__dirname, '..'), encoding: 'utf8',
  }).trim().split(/\r?\n/);
}

async function run() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'loop-brief-check-'));
  let browser;
  try {
    const files = samples(dir);
    assert.equal(files.length, 4);
    const input = files.map(file => fs.readFileSync(file));
    browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
    const audit = process.env.AXE && fs.existsSync(process.env.AXE);
    const errors = [];
    async function open(index, width, js = true) {
      const url = pathToFileURL(files[index]).href;
      const page = await browser.newPage({ offline: true, javaScriptEnabled: js, reducedMotion: 'reduce',
        viewport: { width, height: 900 }, colorScheme: 'light' });
      page.setDefaultTimeout(4000);
      page.on('pageerror', e => errors.push(e.message));
      page.on('request', request => { if (request.url() !== url) errors.push(request.url()); });
      page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
      await page.goto(url);
      assert.equal(await page.locator('img,form,iframe,input,a:not([href="#main"]),[onclick]').count(), 0);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
      if (audit && js) await page.evaluate(fs.readFileSync(process.env.AXE, 'utf8'));
      return page;
    }
    async function check(page) {
      assert.equal(await page.evaluate(() => document.getAnimations().length), 0);
      if (audit) assert.deepEqual(await page.evaluate(async () => (await axe.run()).violations
        .map(v => [v.id, v.nodes[0].html.slice(0, 150), v.nodes[0].failureSummary])), []);
    }

    const p = await open(0, 1280);
    const panels = p.locator('[data-view]:visible');
    const button = name => p.getByRole('button', { name, exact: true });
    assert.equal(await panels.count(), 1);
    assert.equal(await panels.locator('.flow strong').last().textContent(), '126 笔');
    await check(p);
    await button('客服追单').focus();
    await p.keyboard.press('Enter');
    assert.equal(await button('客服追单').getAttribute('aria-pressed'), 'true');
    assert.equal(await panels.locator('.flow strong').last().textContent(), '10 笔');
    await button('全部对照').click();
    assert.equal(await panels.count(), 2);
    assert.equal(await p.locator('.question').count(), 1);
    await p.emulateMedia({ colorScheme: 'dark' });
    await p.locator('html[data-theme=dark]').waitFor();
    await check(p);
    await button('浅色').click();
    assert.equal(await p.locator('html').getAttribute('data-theme'), 'light');
    await button('跟随系统').click();
    assert.equal(await p.locator('html').getAttribute('data-theme'), 'dark');
    await button('财务对账').click();
    await p.emulateMedia({ media: 'print' });
    assert.equal(await panels.count(), 2);
    assert.equal(await p.locator('button:visible').count(), 0);
    assert.equal(await p.locator('html').evaluate(el => getComputedStyle(el).colorScheme), 'light');
    await p.close();
    console.log('PASS offline comparison, theme, keyboard and print');

    for (const index of [1, 2]) {
      const page = await open(index, index === 1 ? 990 : 1936);
      await page.locator('[data-all]').click();
      assert.equal(await page.locator('table').count(), 1);
      assert.equal(await page.locator('.question').count(), index === 1 ? 1 : 0);
      await check(page);
      await page.close();
    }
    const plain = await open(0, 1152, false);
    assert.equal(await plain.locator('[data-view]:visible').count(), 2);
    assert.equal(await plain.locator('button:visible').count(), 0);
    assert.match(await plain.locator('article').innerText(), /119 笔/);
    await plain.close();
    console.log('PASS decision and delivery examples, no-script fallback');

    const hostile = await open(3, 1280);
    assert.equal(await hostile.locator('html').getAttribute('lang'), 'en');
    assert.doesNotMatch(await hostile.locator('body').innerText(), /[\u3400-\u9fff]/);
    assert.equal(await hostile.locator('.readCheck .sr').textContent(), 'Checked');
    assert.equal(await hostile.locator('main button,aside').count(), 0);
    assert.match(await hostile.locator('h1').textContent(), /<script>bad\(\)<\/script>@@JS@@/);
    assert.equal(await hostile.locator('.intro strong').textContent(), 'Safe');
    assert.equal(await hostile.locator('.readCheck.checked').count(), 1);
    assert.equal(await hostile.locator('table').count(), 2);
    const names = await hostile.locator('.readTable').evaluateAll(tables =>
      tables.map(t => t.getAttribute('aria-label')));
    assert.equal(new Set(names).size, 2);
    await check(hostile);
    await hostile.close();
    assert.deepEqual(errors, []);
    assert.deepEqual(files.map(file => fs.readFileSync(file)), input);
    assert.equal(fs.readdirSync(dir).length, files.length);
    console.log('PASS untrusted Markdown, no external requests or writes' + (audit ? ', axe' : ''));
  } finally {
    if (browser) await browser.close();
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

run().catch(err => { console.error(err); process.exitCode = 1; });
