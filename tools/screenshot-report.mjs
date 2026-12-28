// Screenshot laporan HTML Lighthouse (bagian skor + metrik) memakai Chrome
// yang terpasang di sistem. Pemakaian:
// node screenshot-report.mjs <file-html-laporan> <file-png-output>
import { chromium } from "playwright";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const input = resolve(process.argv[2]);
const output = resolve(process.argv[3]);
const CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe";

const browser = await chromium.launch({ executablePath: CHROME, headless: true });
const page = await browser.newPage({ viewport: { width: 1480, height: 1000 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(input).href, { waitUntil: "load" });
await page.waitForFunction(
  () => (document.querySelector(".lh-scores-container")?.textContent?.trim().length ?? 0) > 10,
);
await page.waitForTimeout(1200);

const kotak = await page.evaluate(() => {
  const header = document.querySelector(".lh-header-container") ?? document.querySelector("main");
  const metrics = document.querySelector(".lh-metrics-container");
  const rect = header.getBoundingClientRect();
  const bottom = metrics ? Math.max(rect.bottom, metrics.getBoundingClientRect().bottom) : rect.bottom;
  const top = Math.min(rect.top, metrics ? metrics.getBoundingClientRect().top : rect.top);
  return { x: 0, y: Math.max(0, top), width: window.innerWidth, height: bottom - top + 8 };
});

await page.screenshot({
  path: output,
  clip: {
    x: Math.max(0, kotak.x),
    y: Math.max(0, kotak.y),
    width: Math.min(kotak.width, 1480),
    height: Math.min(kotak.height, 1000),
  },
});
console.log("tersimpan:", output, kotak);
await browser.close();
