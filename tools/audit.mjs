// Menjalankan Lighthouse beberapa kali untuk mode mobile & desktop, lalu
// menyimpan run median (skor performance) sebagai laporan HTML + JSON.
// Pemakaian: node audit.mjs <label> <folder-output> [url] [jumlah-run]
import { spawnSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";

const label = process.argv[2] ?? "before";
const outDir = resolve(process.argv[3] ?? `../docs/lighthouse/${label}`);
const url = process.argv[4] ?? "http://localhost:4173/";
const runs = Number(process.argv[5] ?? 3);

const lhCli = resolve("node_modules/lighthouse/cli/index.js");
const chromePath = "C:/Program Files/Google/Chrome/Application/chrome.exe";

const modes = [
  { key: "mobile", extra: [] },
  { key: "desktop", extra: ["--preset=desktop"] },
];

mkdirSync(outDir, { recursive: true });
const ringkasan = { url, waktu: new Date().toISOString(), label, modes: {} };

for (const mode of modes) {
  const hasil = [];
  for (let i = 1; i <= runs; i++) {
    const base = join(outDir, `raw-${label}-${mode.key}-${i}`);
    const args = [
      lhCli,
      url,
      "--output=json",
      "--output=html",
      `--output-path=${base}`,
      "--only-categories=performance,accessibility,best-practices,seo",
      "--quiet",
      "--chrome-flags=--headless=new --disable-gpu --hide-scrollbars",
      ...mode.extra,
    ];
    const proc = spawnSync(process.execPath, args, { encoding: "utf8" });
    if (proc.status !== 0) {
      console.error(proc.stdout, proc.stderr);
      process.exit(1);
    }
    const report = JSON.parse(readFileSync(`${base}.report.json`, "utf8"));
    hasil.push({
      base,
      report,
      skor: Object.fromEntries(
        Object.entries(report.categories).map(([k, v]) => [k, Math.round(v.score * 100)]),
      ),
    });
    console.log(`${mode.key} run ${i}:`, hasil.at(-1).skor);
  }

  // Pilih run median berdasarkan skor performance (lalu accessibility).
  const urut = [...hasil].sort(
    (a, b) =>
      a.skor.performance - b.skor.performance || a.skor.accessibility - b.skor.accessibility,
  );
  const median = urut[Math.floor(urut.length / 2)];
  const target = join(outDir, `lighthouse-${label}-${mode.key}`);
  copyFileSync(`${median.base}.report.json`, `${target}.json`);
  copyFileSync(`${median.base}.report.html`, `${target}.html`);

  for (const h of hasil) {
    for (const ext of [".report.json", ".report.html"]) {
      if (existsSync(h.base + ext)) rmSync(h.base + ext);
    }
  }

  const a = median.report.audits;
  ringkasan.modes[mode.key] = {
    skor: median.skor,
    semuaRun: hasil.map((h) => h.skor),
    metrik: {
      fcp: a["first-contentful-paint"].displayValue,
      lcp: a["largest-contentful-paint"].displayValue,
      tbt: a["total-blocking-time"].displayValue,
      cls: a["cumulative-layout-shift"].displayValue,
      si: a["speed-index"].displayValue,
    },
    temuan: Object.fromEntries(
      Object.entries(median.report.categories).map(([nama, kat]) => [
        nama,
        kat.auditRefs
          .map((ref) => ({ id: ref.id, weight: ref.weight, audit: a[ref.id] }))
          .filter(
            ({ weight, audit }) =>
              weight > 0 &&
              audit.score !== null &&
              audit.score < 1 &&
              !["notApplicable", "manual", "informative"].includes(audit.scoreDisplayMode),
          )
          .map(({ id, audit }) => ({
            id,
            judul: audit.title,
            skor: audit.score,
            nilai: audit.displayValue ?? "",
            deskripsi: audit.description,
          })),
      ]),
    ),
  };
}

writeFileSync(join(outDir, `summary-${label}.json`), JSON.stringify(ringkasan, null, 2));
console.log(`\nRingkasan tersimpan: ${join(outDir, `summary-${label}.json`)}`);
console.log(JSON.stringify(ringkasan.modes, null, 2));
