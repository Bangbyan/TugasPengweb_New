// Render diagram arsitektur HTML menjadi PNG untuk laporan Tugas 13.
// Pemakaian (dari root project): node tools/tugas13-diagram.mjs
import { chromium } from "playwright";
import { dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SUMBER = resolve(ROOT, "docs", "diagram-arsitektur-ai.html");
const OUTPUT = resolve(ROOT, "docs", "screenshots", "tugas13", "01-arsitektur-ai.png");
const CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe";

const browser = await chromium.launch({ executablePath: CHROME, headless: true });
const page = await browser.newPage({ viewport: { width: 1400, height: 850 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(SUMBER).href, { waitUntil: "load" });
await page.evaluate(() => document.fonts.ready);
await page.screenshot({ path: OUTPUT });
await browser.close();
console.log("Diagram tersimpan:", OUTPUT);
