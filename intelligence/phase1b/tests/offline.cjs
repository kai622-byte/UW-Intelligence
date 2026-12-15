// Optional development smoke test. Requires Playwright and Chromium, no network or server.
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { pathToFileURL } = require('node:url');
const fs = require('node:fs/promises');
const path = require('node:path');
const url = pathToFileURL(path.join(__dirname, '../Submission-Review.html')).href;
async function run(browser, width) {
  const context = await browser.newContext({
    offline: true,
    viewport: { width, height: 820 },
    acceptDownloads: true,
  });
  const page = await context.newPage();
  const errors = [];
  page.setDefaultTimeout(4000);
  page.on('pageerror', (err) => errors.push(String(err)));
  page.on('request', (r) => {
    if (!r.url().startsWith('file:')) errors.push(r.url());
  });
  const $ = (s) => page.locator(s),
    click = (task) =>
      $('[data-do="' + task + '"]')
        .first()
        .click();
  const field = (name) => $('#form [name="' + name + '"]');
  const send = async () => {
    await $('#form [type=submit]').click();
  };
  const state = async (text) => assert.equal(await $('#detail .tag').innerText(), text);
  async function layout() {
    const overflow = await page.evaluate(() =>
      Math.max(
        ...[
          document.documentElement,
          ...document.querySelectorAll('dialog[open],.panel,.entry,.detail,.heading'),
        ].map((el) => el.scrollWidth - el.clientWidth)
      )
    );
    assert(overflow < 3, 'Overflow ' + overflow + ' at ' + width);
  }
  const download = async (task) => {
    const [d] = await Promise.all([page.waitForEvent('download'), click(task)]);
    return fs.readFile(await d.path(), 'utf8');
  };
  await page.goto(url);
  assert.equal(await $('#load').isVisible(), false);
  await layout();
  await state('Open question');
  await click('review');
  assert(
    await field('result')
      .locator('[value=reconciled]')
      .evaluate((el) => el.disabled)
  );
  await page.keyboard.press('Escape');
  await click('survey');
  await layout();
  await field('verified').check();
  await send();
  await state('Compare records');
  await click('review');
  await field('result').selectOption('reconciled');
  assert.equal(await field('note').inputValue(), '');
  await field('note').fill('Only the west wing was replaced. East dates to 2012.');
  await send();
  await state('Reconciled');
  await click('replace-0');
  await field('mode').selectOption('exclude');
  await field('why').fill('Test correction');
  await send();
  await state('Recheck');
  await click('library');
  await field('keyword').fill('H024');
  await click('add');
  await state('Unreviewed');
  await click('priority');
  await click('review');
  await field('owner').fill('Engineer');
  await field('note').fill('No test log on file.');
  await field('next').fill('Can you provide the test log?');
  await send();
  await state('Open question');
  await click('placement');
  await click('brief');
  await layout();
  await field('state1').selectOption('Supported');
  await field('note1').fill('The incumbent offered a renewal.');
  await send();
  assert(await $('#modal').isVisible());
  await field('src1').fill('Dec 14 renewal, p. 2');
  await send();
  await click('handoff');
  await click('note');
  await field('note').fill('Confirm the scope <b>with the customer</b>.');
  await send();
  await layout();
  const brief = await download('text');
  for (const sentence of [
    'Priority · H024',
    'Can you provide the test log?',
    'Dec 14 renewal, p. 2',
    'Recheck',
    '<b>with the customer</b>',
  ])
    assert(brief.includes(sentence), sentence);
  assert(!brief.includes('Roofing invoice 481'));
  const json = await download('save');
  assert.equal(JSON.parse(json).priority, 'H024');
  await click('new');
  await layout();
  await field('sector').selectOption('restaurants');
  await field('name').fill('Second account');
  await field('revenue').fill('9000000');
  await field('locations').fill('101');
  await field('effective').fill('2027-01-01');
  await $('#form input[value=A]').check();
  await send();
  assert.equal(await $('h1').innerText(), 'Second account');
  assert.match(await $('.meta').innerText(), /Small business/);
  assert.match(await $('.meta').innerText(), /Portfolio review/);
  await click('evidence');
  await layout();
  assert.equal(await $('.entry[data-id=RS-A01]').count(), 1);
  assert.equal(await $('.entry[data-id=H014]').count(), 0);
  await download('save');
  const upload = (contents) =>
    $('#load').setInputFiles({
      name: 'review.json',
      mimeType: 'application/json',
      buffer: Buffer.from(contents),
    });
  await upload('{}');
  await page.waitForFunction(() => document.querySelector('#toast').textContent.includes('edition'));
  assert.equal(await $('h1').innerText(), 'Second account');
  await upload(json);
  await page.waitForSelector('.entry[data-id=H024][aria-current=true]');
  await layout();
  await click('handoff');
  assert.equal(await download('text'), brief);
  assert.deepEqual(errors, []);
  await context.close();
}
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.BROWSER_PATH });
  try {
    for (const width of [1280, 375]) await run(browser, width);
  } finally {
    await browser.close();
  }
  console.log('Offline desktop and mobile workflows passed.');
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
