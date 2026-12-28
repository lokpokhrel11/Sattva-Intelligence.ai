import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { chromium, webkit } from 'playwright';

const site = new URL(process.env.SITE_URL || 'http://127.0.0.1:8765/');
const app = new URL('bhagavad-gita-slokas/', site);
const useWebKit = process.env.BROWSER === 'webkit';
const checkAudio = !useWebKit && process.env.SKIP_MIC !== '1';
const browser = await (useWebKit ? webkit : chromium).launch({
  executablePath: process.env.CHROMIUM_PATH,
  args: [
    ...(checkAudio ? ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'] : []),
    ...(!useWebKit && process.env.LOCAL_HTTPS === '1' ? ['--ignore-certificate-errors'] : [])
  ]
});
try {
  const context = await browser.newContext({
    ignoreHTTPSErrors: process.env.LOCAL_HTTPS === '1',
    viewport: { width: 360, height: 780 },
    permissions: checkAudio ? ['microphone'] : []
  });
  const page = await context.newPage();
  const errors = [];
  const resources = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
  page.on('request', request => {
    if (/^https?:/.test(request.url())) resources.push(request.url());
  });
  page.setDefaultTimeout(12000);
  assert((await page.goto(app.href)).ok());
  assert.equal(await page.evaluate(() => isSecureContext), true);
  const corpus = await page.evaluate(() => window.GITA_DATA.shlokas);
  assert.equal(corpus.length, 108);
  assert.equal(new Set(corpus.map(verse => verse.id)).size, 108);
  assert.equal(new Set(corpus.map(verse => [verse.chapter, verse.verse].join('.'))).size, 108);
  assert(corpus.every(verse => /[\u0900-\u097F]/.test(verse.sanskrit) && verse.meaning.length > 0));
  assert(corpus.every(verse => verse.words.length >= 3 && verse.words.length <= 4 &&
    verse.words.every(({word, meaning}) => /[\u0900-\u097F]/.test(word) && /[\u0900-\u097F]/.test(meaning))));
  assert.deepEqual([...new Set(corpus.map(verse => verse.chapter))].sort((a,b) => a-b),
    Array.from({length: 18}, (_, index) => index + 1));
  assert.equal(corpus.find(verse => verse.id === 31).ref, '७.१४');
  const schedule = await page.evaluate(() => window.GITA_DATA.schedule);
  assert.equal(schedule.length, 51);
  assert.deepEqual(schedule.at(-1).ids, corpus.map(verse => verse.id));
  for (const verse of corpus.slice(31)) assert(schedule.find(day => day.day === verse.day).ids.includes(verse.id));
  const readings = await page.evaluate(() => window.GITA_DATA.shlokas.map(window.GitaPada.lines));
  const stripSpacing = text => text.normalize('NFC').replace(/[।॥\s]/gu, '');
  for (const [index, verse] of corpus.entries()) {
    const lines = readings[index];
    assert.deepEqual(lines.map(line => line.pause), ['', '।', '', '॥'], verse.ref);
    const joined = [0, 2].map(i => (lines[i].text + ' ' + lines[i + 1].text)
      .replace(/्\s+अ/gu, '').replace(/्\s+आ/gu, 'ा').replace(/्\s+इ/gu, 'ि')).join(' ');
    assert.equal(stripSpacing(joined), stripSpacing(verse.sanskrit), verse.ref);
    const expected = ['2.7', '2.20', '2.22', '2.70', '11.32', '15.15'].includes(`${verse.chapter}.${verse.verse}`) ? 11 : 8;
    for (const {text} of lines) {
      const vowels = [...text.matchAll(/[अआइईउऊऋॠऌएऐओऔािीुूृॄॢेैोौ]/gu)].length;
      const inherent = [...text.matchAll(/[क-ह](?![ािीुूृॄॢेैोौ्])/gu)].length;
      assert.equal(vowels + inherent, expected, verse.ref);
    }
  }
  assert.equal(await page.locator('#chant-list .pada-line').count(), 432);
  const syllableCounts = await page.evaluate(() => window.GITA_DATA.shlokas.map(verse => window.GitaPada.lines(verse).map(line => {
    const parts = window.GitaPada.syllables(line.text);
    return [parts.length, parts.map(part => part.before + part.text).join('') === line.text];
  })));
  for (const [index, verse] of corpus.entries()) {
    const expected = ['2.7', '2.20', '2.22', '2.70', '11.32', '15.15'].includes(`${verse.chapter}.${verse.verse}`) ? 11 : 8;
    assert.deepEqual(syllableCounts[index], Array.from({length: 4}, () => [expected, true]), verse.ref);
  }
  const click = selector => page.locator(selector).click();
  const tab = name => click(`[data-tab="${name}"]`);
  const text = selector => page.locator(selector).textContent();

  await click('#btn-reveal');
  assert.deepEqual(await page.locator('#card-sanskrit .pada-line').allTextContents(), readings[0].map(line => line.text + line.pause));
  assert.equal(await text('#card-meaning'), corpus[0].meaning);
  assert.equal(await page.locator('#card-words dt').count(), corpus[0].words.length);
  await click('#btn-mastered');
  assert.match(await text('#progress-count'), /१ \/ १०८/);
  await click('#btn-next');
  await click('#btn-prev');
  assert.match(await text('#btn-mastered'), /✓/);
  await tab('schedule');
  assert(await page.locator('#view-schedule').isVisible());
  await tab('reference');
  assert.equal(await page.locator('.ref-card').count(), 108);
  for (const query of ['13.2', '१३.२']) {
    await page.locator('#ref-search').fill(query);
    assert.equal(await page.locator('.ref-card').count(), 1);
    assert.match(await text('.ref-card .sanskrit-verse'), /इदं शरीरं/);
    assert.equal(await page.locator('.ref-card .pada-line').count(), 4);
  }
  await click('#btn-open-pres');
  assert(await page.locator('#pres-sanskrit').isVisible());
  assert.equal(await page.locator('#pres-sanskrit .pada-line').count(), 4);
  await click('#pres-next');
  await click('#btn-close-pres');

  await page.locator('#ref-search').fill('');
  await page.locator('#ref-theme-select').selectOption('10');
  await click('#btn-open-pres');
  assert.match(await text('#pres-counter'), /गीता १\.१ \(१\/४\)/);
  await click('#btn-close-pres');
  await tab('chant');
  await page.locator('#chant-theme-select').selectOption('1');
  assert.equal(await page.locator('#chant-list .chant-item').count(), corpus.filter(verse => verse.theme === 1).length);

  await click('[data-speed="fast"]');
  await click('#pace-play');
  await page.waitForFunction(() => document.querySelectorAll('#pace-verse .said').length >= 6);
  assert.equal(await page.locator('#pace-verse .now').count(), 1);
  assert.match(await text('#drone-toggle'), /रोक्नुहोस्/);
  if (!useWebKit) {
    await page.waitForFunction(() => {
      const music = document.getElementById('music-player');
      return !music.paused && music.currentTime > 0.5;
    });
    assert.match(await text('#music-status'), /बज्दैछ/);
  }
  await click('#pace-play');
  assert.match(await text('#drone-toggle'), /सुरु/);
  assert.equal(await page.evaluate(() => JSON.parse(localStorage.getItem('gita-pacer-v1')).speed), 'fast');

  await tab('memory');
  const first = [...corpus].sort((a,b) => a.chapter-b.chapter || a.verse-b.verse)[0];
  const memoryKey = `${first.chapter}.${first.verse}`;
  await page.locator('#mem-chapter').selectOption(String(first.chapter));
  await click('#mem-start');
  assert.match(await text('#mem-ref'), new RegExp(`गीता ${first.ref} `));
  for (const [mode, validate] of [
    ['read', value => value.includes('अनुष्टुप्')],
    ['first', value => value.endsWith(' …') && value.length < first.sanskrit.length],
    ['line', value => value === readings[corpus.indexOf(first)][0].text + ' …'],
    ['blank', value => value.includes('____')],
    ['recall', value => value === 'श्लोक स्मरण गर्नुहोस्।']
  ]) {
    await page.locator('#mem-mode').selectOption(mode);
    assert(validate(await text('#mem-prompt')), mode);
  }
  await click('#mem-hint');
  assert.match(await text('#mem-prompt'), / …$/);
  await page.locator('#mem-exercise details summary').click();
  await page.locator('#mem-answer').fill(first.sanskrit);
  await click('#mem-check');
  assert.equal(await text('#mem-feedback'), 'पाठ मिल्यो।');
  assert.equal(await text('#mem-meaning'), first.meaning);
  assert.equal(await page.locator('#mem-prompt .pada-line').count(), 4);
  await click('[data-memory-rating="0"]');
  const record = await page.evaluate(key => JSON.parse(localStorage.getItem('gita-memory-v2'))[key], memoryKey);
  assert.equal(record.attempts, 1);
  assert(record.due > Date.now());
  await page.locator('.memory-panel > details summary').click();
  const backupEvent = page.waitForEvent('download');
  await click('#mem-export');
  const backup = await backupEvent;
  const data = JSON.parse(await readFile(await backup.path(), 'utf8'));
  assert.deepEqual(data.records[memoryKey], record);
  data.records[memoryKey].due = Date.now() - 1000;
  await page.locator('#mem-import').setInputFiles({
    name: 'gita-progress.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify(data))
  });
  await page.locator('#mem-session').selectOption('due');
  await page.waitForFunction(key => JSON.parse(localStorage.getItem('gita-memory-v2'))[key].due < Date.now(), memoryKey);
  await click('#mem-start');
  assert.match(await text('#mem-ref'), /१\/१\)/);

  if (checkAudio) {
    await tab('chant');
    assert(await page.locator('#mix-drone').isVisible());
    await page.locator('#drone-key').selectOption('146.83');
    await page.locator('#drone-volume').fill('8');
    for (const withDrone of [false, true]) {
      await page.locator('#mix-drone').setChecked(withDrone);
      if (withDrone) {
        await click('#drone-toggle');
        await page.waitForFunction(() => document.getElementById('drone-toggle').textContent.includes('रोक्नुहोस्'));
      }
      await click('#btn-record');
      await page.waitForFunction(() => document.getElementById('btn-record').classList.contains('recording'));
      await page.waitForTimeout(650);
      await click('#btn-record');
      await page.waitForFunction(() => document.getElementById('rec-status').textContent.includes('तयार'));
      const audio = page.locator('#audio-player');
      await audio.evaluate(async element => {
        await element.play();
        element.pause();
      });
      const downloadEvent = page.waitForEvent('download');
      await click('#save-chant');
      const download = await downloadEvent;
      assert.match(download.suggestedFilename(), /\.(webm|ogg|m4a|audio)$/);
      assert((await readFile(await download.path())).length > 100);
      if (withDrone) await click('#drone-toggle');
      console.log(`PASS recording, playback and download ${withDrone ? 'with drone' : 'voice-only'}`);
    }
  }

  const manifest = await (await page.request.get(new URL('manifest.json', app).href)).json();
  assert.equal(manifest.display, 'standalone');
  for (const key of ['start_url', 'scope', 'id']) assert.equal(new URL(manifest[key], app).href, app.href);
  for (const icon of manifest.icons) assert((await page.request.get(new URL(icon.src, app).href)).ok());
  try {
    await page.waitForFunction(() => navigator.serviceWorker.controller?.scriptURL.endsWith('/bhagavad-gita-slokas/sw.js'));
  } catch (error) {
    const registrations = await page.evaluate(async () => (await navigator.serviceWorker.getRegistrations()).map(reg => ({
      scope: reg.scope, state: reg.active?.state ?? reg.installing?.state ?? reg.waiting?.state
    })));
    throw new Error(`App service worker did not take control: ${JSON.stringify(registrations)}
${errors.join('\n')}`, { cause: error });
  }
  assert.equal(await page.evaluate(async () => (await navigator.serviceWorker.ready).scope), app.href);
  const cached = await page.evaluate(async () => {
    const name = (await caches.keys()).find(key => key.startsWith('bhagavad-gita-slokas-'));
    if (!name) return [];
    return (await (await caches.open(name)).keys()).map(request => request.url);
  });
  for (const path of ['', 'app.js', 'pacer.js', 'memory.js', 'studio.js', 'shlokas-data.js', 'styles.css']) {
    assert(cached.includes(new URL(path, app).href), `missing cached asset: ${path}`);
  }
  if (!useWebKit) await context.setOffline(true);
  assert((await page.goto(app.href)).ok());
  const part = await page.evaluate(async () => {
    const response = await fetch('./audio/tanpura.mp3', { headers: { Range: 'bytes=0-1' } });
    return [response.status, response.headers.get('Content-Range'), (await response.arrayBuffer()).byteLength];
  });
  assert.equal(part[0], 206);
  assert.match(part[1], /^bytes 0-1\/\d+$/);
  assert.equal(part[2], 2);
  assert.match(await text('#progress-count'), /१ \/ १०८/);
  await tab('memory');
  assert.match(await text('#mem-stats'), /१\/१०८/);
  for (const width of [320, 360, 768, 1280]) {
    await page.setViewportSize({ width, height: 800 });
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `overflow at ${width}px`);
  }
  const offOrigin = resources.filter(url => new URL(url).origin !== app.origin);
  assert.deepEqual(offOrigin, []);
  assert.deepEqual(errors, []);
  const parentContext = await browser.newContext({ ignoreHTTPSErrors: process.env.LOCAL_HTTPS === '1' });
  await parentContext.route(/^https:\/\/fonts\.(googleapis|gstatic)\.com\//, route => route.abort());
  const parentPage = await parentContext.newPage();
  assert((await parentPage.goto(new URL('teaching-learning.html', site).href, {waitUntil: 'domcontentloaded'})).ok());
  const entry = parentPage.getByRole('link', { name: 'Open Application: Bhagavad Gītā Ślokas' });
  await Promise.all([parentPage.waitForURL(app.href, {waitUntil: 'domcontentloaded'}), entry.click()]);
  assert(await parentPage.locator('#flashcard').isVisible());
  await parentContext.close();
  console.log(`PASS corpus, practice, schedule, reference, recall, review, backup, install metadata, ${useWebKit ? 'cache and reload persistence' : 'offline persistence'}, and Teaching & Learning on ${browser.version()}`);
} finally {
  await browser.close();
}
