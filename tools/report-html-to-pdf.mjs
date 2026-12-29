// Cetak laporan HTML Tugas 13 menjadi PDF A4 memakai Chromium (Playwright).
// Pemakaian: node tools/report-html-to-pdf.mjs <laporan.html> <laporan.pdf>
import { chromium } from "playwright";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [htmlPath, pdfPath] = process.argv.slice(2);
if (!htmlPath || !pdfPath) {
  console.error("Pemakaian: node tools/report-html-to-pdf.mjs <laporan.html> <laporan.pdf>");
  process.exit(1);
}

const CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const browser = await chromium.launch({ executablePath: CHROME, headless: true });
const page = await browser.newPage();
await page.goto(pathToFileURL(resolve(htmlPath)).href, { waitUntil: "load" });
await page.evaluate(() => document.fonts.ready);
await page.pdf({
  path: resolve(pdfPath),
  format: "A4",
  printBackground: true,
  displayHeaderFooter: true,
  headerTemplate: "<span></span>",
  footerTemplate:
    '<div style="width:100%;text-align:center;font-family:Arial,sans-serif;font-size:8pt;color:#595959;"><span class="pageNumber"></span></div>',
  margin: { top: "18mm", bottom: "17mm", left: "23mm", right: "22mm" },
});
await browser.close();
console.log("PDF tersimpan:", resolve(pdfPath));
