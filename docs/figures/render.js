// Renders docs/figures/src/*.html to docs/figures/*.png (Playwright, 2x).
// Usage: node docs/figures/render.js [name ...]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const src = path.join(__dirname, 'src');
  const names = process.argv.slice(2).length ? process.argv.slice(2)
    : fs.readdirSync(src).filter(f => f.endsWith('.html')).map(f => f.replace('.html', ''));
  const browser = await chromium.launch();
  for (const n of names) {
    const page = await browser.newPage({ deviceScaleFactor: 2 });
    await page.goto('file://' + path.join(src, n + '.html'));
    const size = await page.evaluate(() => {
      const s = getComputedStyle(document.documentElement);
      return { w: parseInt(s.getPropertyValue('--w')), h: parseInt(s.getPropertyValue('--h')) };
    });
    await page.setViewportSize({ width: size.w, height: size.h });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(150);
    await page.screenshot({ path: path.join(__dirname, n + '.png') });
    console.log('wrote', n + '.png', size);
  }
  await browser.close();
})();
