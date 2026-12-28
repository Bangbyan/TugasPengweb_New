// Server statis kecil untuk audit Lighthouse & screenshot hasil build produksi.
// Meniru perilaku hosting produksi: kompresi Brotli/gzip, cache immutable untuk
// aset ber-hash di /assets, dan fallback SPA ke index.html.
import http from "node:http";
import { existsSync, readFileSync, statSync } from "node:fs";
import { extname, join, resolve } from "node:path";
import { brotliCompressSync, gzipSync } from "node:zlib";

const root = resolve(process.argv[2] ?? "FRONT_END/dist");
const port = Number(process.argv[3] ?? 4173);

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".avif": "image/avif",
  ".ico": "image/x-icon",
  ".woff2": "font/woff2",
  ".woff": "font/woff",
  ".txt": "text/plain; charset=utf-8",
  ".xml": "application/xml; charset=utf-8",
};

const COMPRESSIBLE = new Set([".html", ".js", ".css", ".json", ".svg", ".txt", ".xml"]);
const cache = new Map();

function baca(file) {
  if (!cache.has(file)) {
    const buffer = readFileSync(file);
    const ext = extname(file);
    cache.set(file, {
      buffer,
      ext,
      br: COMPRESSIBLE.has(ext) ? brotliCompressSync(buffer) : null,
      gzip: COMPRESSIBLE.has(ext) ? gzipSync(buffer) : null,
    });
  }
  return cache.get(file);
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url, `http://localhost:${port}`);
  let pathname = decodeURIComponent(url.pathname);
  if (pathname === "/") pathname = "/index.html";

  let file = join(root, pathname);
  if (!file.startsWith(root)) {
    res.writeHead(403).end("Forbidden");
    return;
  }

  if (!existsSync(file) || statSync(file).isDirectory()) {
    if (extname(pathname)) {
      res.writeHead(404, { "Content-Type": "text/plain" }).end("Not found");
      return;
    }
    file = join(root, "index.html");
  }

  const aset = baca(file);
  const headers = {
    "Content-Type": MIME[aset.ext] ?? "application/octet-stream",
    "Cache-Control": pathname.startsWith("/assets/")
      ? "public, max-age=31536000, immutable"
      : "no-cache",
    "X-Content-Type-Options": "nosniff",
  };

  const ae = String(req.headers["accept-encoding"] ?? "");
  if (aset.br && ae.includes("br")) {
    headers["Content-Encoding"] = "br";
    headers["Vary"] = "Accept-Encoding";
    res.writeHead(200, headers).end(aset.br);
  } else if (aset.gzip && ae.includes("gzip")) {
    headers["Content-Encoding"] = "gzip";
    headers["Vary"] = "Accept-Encoding";
    res.writeHead(200, headers).end(aset.gzip);
  } else {
    res.writeHead(200, headers).end(aset.buffer);
  }
});

server.listen(port, () => {
  console.log(`Menyajikan ${root} di http://localhost:${port}`);
});
