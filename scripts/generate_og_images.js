/* Generate 19 OG preview PNGs (1200×630):
 *   - assets/og/landing.png   (course-identity card)
 *   - assets/og/lec-00.png …  assets/og/lec-17.png
 *
 * Playwright loads assets/og-template.html with query params, waits for
 * fonts, screenshots the viewport. Re-runnable; overwrites in place.
 *
 * Requires: audit-reports/node_modules/playwright (already installed).
 */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const ROOT = path.resolve(__dirname, '..');
const TEMPLATE = 'file:///' + path.join(ROOT, 'assets', 'og-template.html').replace(/\\/g, '/');
const OUT_DIR = path.join(ROOT, 'assets', 'og');
if (!fs.existsSync(OUT_DIR)) fs.mkdirSync(OUT_DIR, { recursive: true });

// Short-form titles tuned for OG display. Long-form titles live in the
// notebook H1; these drop the "Lecture N — " prefix and keep names tight.
const JOBS = [
  { out: 'landing.png', kind: 'landing', part: 'landing',
    title: 'Python for scientific computing & data science' },

  { out: 'lec-00.png', kind: 'lecture', num: '00', part: 'foundations', partLabel: 'Foundations',       title: 'The shell' },
  { out: 'lec-01.png', kind: 'lecture', num: '01', part: 'foundations', partLabel: 'Foundations',       title: 'Introduction to Python' },
  { out: 'lec-02.png', kind: 'lecture', num: '02', part: 'foundations', partLabel: 'Foundations',       title: 'Variables, types & assignment' },
  { out: 'lec-03.png', kind: 'lecture', num: '03', part: 'foundations', partLabel: 'Foundations',       title: 'Strings and files' },
  { out: 'lec-04.png', kind: 'lecture', num: '04', part: 'foundations', partLabel: 'Foundations',       title: 'Version control with Git' },

  { out: 'lec-05.png', kind: 'lecture', num: '05', part: 'core',        partLabel: 'Core Language',    title: 'Iterables and containers' },
  { out: 'lec-06.png', kind: 'lecture', num: '06', part: 'core',        partLabel: 'Core Language',    title: 'Flow control and loops' },
  { out: 'lec-07.png', kind: 'lecture', num: '07', part: 'core',        partLabel: 'Core Language',    title: 'Functions, modules, packages' },
  { out: 'lec-08.png', kind: 'lecture', num: '08', part: 'core',        partLabel: 'Core Language',    title: 'Recursion & lambda' },
  { out: 'lec-09.png', kind: 'lecture', num: '09', part: 'core',        partLabel: 'Core Language',    title: 'Errors and debugging' },

  { out: 'lec-10.png', kind: 'lecture', num: '10', part: 'scistack',    partLabel: 'Scientific Stack', title: 'NumPy, part 1' },
  { out: 'lec-11.png', kind: 'lecture', num: '11', part: 'scistack',    partLabel: 'Scientific Stack', title: 'NumPy, part 2' },
  { out: 'lec-12.png', kind: 'lecture', num: '12', part: 'scistack',    partLabel: 'Scientific Stack', title: 'Matplotlib' },

  { out: 'lec-13.png', kind: 'lecture', num: '13', part: 'advanced',    partLabel: 'Advanced Python',  title: 'Object-oriented programming' },
  { out: 'lec-14.png', kind: 'lecture', num: '14', part: 'advanced',    partLabel: 'Advanced Python',  title: 'Comprehensions & generators' },
  { out: 'lec-15.png', kind: 'lecture', num: '15', part: 'advanced',    partLabel: 'Advanced Python',  title: 'Pandas for data analysis' },
  { out: 'lec-16.png', kind: 'lecture', num: '16', part: 'advanced',    partLabel: 'Advanced Python',  title: 'Decorators & context managers' },
  { out: 'lec-17.png', kind: 'lecture', num: '17', part: 'advanced',    partLabel: 'Advanced Python',  title: 'Data formats and APIs' },
];

async function render(browser, job) {
  const ctx = await browser.newContext({
    viewport: { width: 1200, height: 630 },
    deviceScaleFactor: 2,
  });
  const page = await ctx.newPage();
  const qs = new URLSearchParams({
    kind: job.kind,
    part: job.part,
    num: job.num || '',
    title: job.title,
    partLabel: job.partLabel || '',
  });
  const url = TEMPLATE + '?' + qs.toString();
  await page.goto(url, { waitUntil: 'networkidle', timeout: 30000 });
  // Wait for Fraunces to actually load + the script to run
  await page.evaluate(async () => {
    await document.fonts.ready;
    while (!window.__og_ready__) await new Promise(r => setTimeout(r, 30));
  });
  await page.waitForTimeout(200);
  const outPath = path.join(OUT_DIR, job.out);
  await page.screenshot({ path: outPath, clip: { x: 0, y: 0, width: 1200, height: 630 } });
  await ctx.close();
  return outPath;
}

(async () => {
  const browser = await chromium.launch({ headless: true });
  for (const job of JOBS) {
    const out = await render(browser, job);
    console.log('wrote', path.relative(ROOT, out));
  }
  await browser.close();
})();
