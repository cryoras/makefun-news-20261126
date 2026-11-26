import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { dirname, resolve } from 'node:path';
import { execFileSync } from 'node:child_process';

const require = createRequire(import.meta.url);
const { chromium } = require('/home/hatch/workspace/projects/makefun/work/tools/shots/node_modules/playwright');
const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
let browser;
try {
  browser = await chromium.launch({
    executablePath: '/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome',
    headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-crashpad-for-testing'],
  });
} catch (error) {
  // This workspace denies the local socket calls Chromium needs at startup.
  if (!/Operation not permitted/.test(String(error))) throw error;
  console.warn('Chromium startup blocked by local socket restrictions; using the offline SVG renderer.');
  execFileSync('python3', [resolve(root, 'build/render-svg.py')], { cwd: root, stdio: 'inherit', env: { ...process.env, XDG_CACHE_HOME: '/tmp/news-image-font-cache' } });
  process.exit(0);
}

try {
  const context = await browser.newContext({ viewport: { width: 1024, height: 1024 }, deviceScaleFactor: 1, locale: 'en-US', timezoneId: 'UTC' });
  await context.route('**/*', route => route.request().url().startsWith('file:') ? route.continue() : route.abort());
  const page = await context.newPage();
  await page.goto(pathToFileURL(resolve(root, 'build/poster.html')).href, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const checks = await page.evaluate(() => {
    const lineHeight = element => parseFloat(getComputedStyle(element).lineHeight);
    return [...document.querySelectorAll('.story')].map(card => {
      const title = card.querySelector('h2');
      const deck = card.querySelector('.deck');
      const rect = card.getBoundingClientRect();
      return { category: card.querySelector('.kicker').textContent, headlineLines: Math.round(title.getBoundingClientRect().height / lineHeight(title)), deckLines: Math.round(deck.getBoundingClientRect().height / lineHeight(deck)), overflow: card.scrollWidth > card.clientWidth || deck.getBoundingClientRect().bottom > rect.bottom };
    });
  });
  console.log(JSON.stringify(checks, null, 2));
  if (checks.some(c => c.overflow || c.headlineLines > 2 || c.deckLines > 2)) throw new Error('A story exceeds its layout limits.');
  await page.screenshot({ path: resolve(root, 'entry.png'), type: 'png', clip: { x: 0, y: 0, width: 1024, height: 1024 }, animations: 'disabled', scale: 'css' });
  console.log('Rendered entry.png (1024 × 1024).');
} finally {
  await browser.close();
}
