# Warung UMKM

Tugas Besar II mata kuliah Perancangan dan Pemrograman Web.

Aplikasi ini kami buat untuk pemilik warung kecil. Pemilik bisa daftar akun untuk warungnya, mengatur menu dan stok, mencatat pesanan yang masuk ke dapur, dan melihat riwayat transaksi. Ada juga beberapa fitur AI, misalnya membuat deskripsi menu, merangkum penjualan hari ini, dan menyarankan menu yang perlu ditambah stoknya.

Frontend memakai React + Vite + Tailwind (lanjutan dari UTS). Backend memakai NestJS, database PostgreSQL di Neon dengan Prisma, dan AI memakai API Groq.

Link aplikasi (diisi setelah deploy):

- Frontend: `https://....vercel.app`
- Backend: `https://....onrender.com`, dokumentasi API di `/docs`

## Anggota dan Pembagian Tugas

| No | Nama | NIM | Frontend | Backend |
|---|---|---|---|---|
| 1 | Farrel Nandana Ariyanta | 103022400089 | Landing Page, Menu Page | Modul pesanan dan statistik penjualan, AI insight penjualan |
| 2 | Muhammad Radhi Haidar Rafi | 103022400055 | Login Page, Riwayat Page | Login dan register (JWT), guard dan role, AI tagline warung |
| 3 | Fairuz Hamzah Faizal | 103022400091 | Register Page | Database dan migrasi, konfigurasi, security, error handling, deployment, AI rekomendasi stok |
| 4 | Delano Bariq Ramadhan | 103022400045 | Dashboard Page | Modul users (profil dan buka tutup warung), e2e test, AI asisten warung |
| 5 | Muhammad Abyan Effendi | 103022430014 | Pesanan Page | Modul menu dan stok, AI deskripsi menu |

File backend yang dipegang masing-masing:

| Anggota | Folder / file di `backend/` | Test |
|---|---|---|
| Fairuz | `prisma/`, `src/main.ts`, `src/app.setup.ts`, `src/app.module.ts`, `src/app.controller.ts`, `src/app.service.ts`, `src/config/`, `src/common/filters/`, `src/common/utils/`, `src/common/dto/`, `src/ai/llm.service.ts`, `render.yaml` | `all-exceptions.filter.spec.ts`, `utils.spec.ts`, `app.controller.spec.ts`, `app.service.spec.ts`, `llm.service.spec.ts` |
| Radhi | `src/auth/`, `src/common/guards/`, `src/common/decorators/`, `src/common/types/` | `auth.service.spec.ts`, `register.dto.spec.ts`, `guards.spec.ts` |
| Abyan | `src/menu/` | `menu.service.spec.ts`, `menu.controller.spec.ts` |
| Farrel | `src/pesanan/` | `pesanan.service.spec.ts` |
| Delano | `src/users/`, `test/app.e2e-spec.ts`, `requests.http` | `users.service.spec.ts`, `app.e2e-spec.ts` |

Folder `src/ai/` kami kerjakan bergantian. Tiap orang menambahkan endpoint AI miliknya sendiri ke file yang sama.

## Fitur Sesuai Spesifikasi

- REST API untuk auth, users, menu, pesanan, dan AI dengan method GET, POST, PATCH, DELETE dan status code yang sesuai.
- CRUD dengan Prisma untuk tabel `users`, `menu`, `pesanan`, dan `pesanan_item`. Membuat dan membatalkan pesanan dijalankan dalam satu transaksi database supaya stok tidak kacau.
- Validasi input lewat DTO (`class-validator`). Field yang tidak dikenal ditolak, dan tag HTML di input teks dibuang.
- Semua error dikembalikan dengan format yang sama, termasuk error dari Prisma.
- Login memakai JWT dan password di-hash dengan bcrypt. Setiap warung hanya bisa melihat datanya sendiri. Endpoint `GET /users` khusus role ADMIN.
- Dokumentasi API dengan Swagger di `/docs`.
- CORS hanya untuk alamat frontend, dan konfigurasi disimpan di `.env`.
- Keamanan tambahan: Helmet dan rate limit (100 request per menit, login dan AI 10 per menit).
- Optimasi: kompresi gzip, pagination, index database, cache hasil AI selama 10 menit, dan halaman React dimuat terpisah (lazy loading).
- Lima fitur AI: deskripsi menu, insight penjualan, asisten warung, rekomendasi stok, dan tagline warung.
- Test: 67 unit test dan 23 e2e test backend, ditambah 21 unit test frontend (Vitest).

## Unit Testing dan Optimasi Frontend (BAB 12)

Pada BAB 12 saya menambahkan unit test untuk fungsi JavaScript murni di frontend, lalu melakukan audit Lighthouse pada halaman utama (`/`) sebelum dan sesudah optimasi. Semua angka di bawah berasal dari hasil audit yang tersimpan di `docs/lighthouse/`.

### Unit Testing (Vitest)

Frontend memakai **Vitest** dengan environment `node` (konfigurasi di `FRONT_END/vitest.config.js`). Ada 3 fungsi murni yang diuji dengan total **21 test case**; setiap fungsi memiliki happy path, edge case, dan invalid input, dengan pola Arrange–Act–Assert.

| Fungsi | Lokasi | Kontrak | Jumlah test |
|---|---|---|---|
| `formatRupiah(angka)` | `FRONT_END/src/lib/format.js` | Mengubah nominal menjadi teks rupiah format Indonesia (`Rp 15.000`). Nilai `0`, `null`, dan `undefined` menjadi `Rp 0`; string angka tetap diformat; input bukan angka tidak melempar error dan menghasilkan `Rp NaN`. | 7 |
| `geserTanggal(iso, hari)` | `FRONT_END/src/lib/format.js` | Menggeser tanggal ISO `YYYY-MM-DD` sebanyak `hari` (boleh negatif) tanpa terpengaruh zona waktu. Menangani batas bulan, batas tahun, dan tahun kabisat; melempar `RangeError` untuk tanggal tidak valid. | 7 |
| `validasiKataSandi(password, konfirmasi)` | `FRONT_END/src/lib/validasi.js` | Mengembalikan pesan bila konfirmasi kata sandi berbeda, atau kata sandi kurang dari 8 karakter / tidak memuat huruf dan angka; mengembalikan `""` bila valid. Logika ini dipindahkan dari `RegisterPage.jsx` tanpa mengubah perilaku. | 7 |

```bash
cd FRONT_END
npm test                 # menjalankan semua unit test (vitest run)
npm run test:watch       # mode watch
npm run test:ui          # laporan interaktif Vitest UI
npm run test:coverage    # laporan coverage ke folder coverage/
```

Hasil: **2 file test lulus, 21 test lulus (21 passed)**. Screenshot: `docs/screenshots/unit-testing.png`.

### Optimisasi yang Dilakukan

1. **Self-hosting font Plus Jakarta Sans.** Sebelumnya `@import` Google Fonts di bagian atas `index.css` memblokir render (Lighthouse `render-blocking-insight`: CSS Google Fonts memakan sekitar 817 ms). Sekarang font latin variable (normal & italic) disimpan di `FRONT_END/public/fonts/`, dimuat lewat `@font-face` dengan `font-display: swap`, dan font normal di-`preload` dari `index.html`. Tidak ada lagi request ke domain pihak ketiga.
2. **Memindahkan registrasi ionicons dari entry utama.** `import "./ionicons"` di `main.jsx` membuat seluruh kode ikon masuk ke bundle utama (Lighthouse `unused-javascript` sekitar 39 KiB). Import dipindahkan ke `DashboardLayout`, `LoginPage`, dan `RegisterPage` yang benar-benar memakai `<ion-icon>`, sehingga landing page tidak mengunduhnya. Bundle utama turun dari 305,42 kB menjadi 264,05 kB (gzip 97,51 kB menjadi 84,23 kB).
3. **Memperbaiki kontras warna.** Lighthouse accessibility menandai tombol login landing (`color-contrast`): teks putih di atas `#2186ff` hanya 3,54:1. Warna biru utama diganti menjadi `#0b63ce` (kontras dengan putih 5,69:1) dan hover menjadi `#084fa8` di 15 file; teks bantuan `text-gray-400` di Login/Register dinaikkan ke `text-gray-500`. Accessibility naik dari 91 ke 100.
4. **Melengkapi metadata SEO.** `index.html` diberi `<meta name="description">` dan `theme-color` (sebelumnya Lighthouse menandai `meta-description`). SEO naik dari 90 ke 100.
5. **Mengonversi gambar promo Register ke WebP.** `momo masak.png` (75,05 KB) dikonversi menjadi `momo masak.webp` (31,80 KB, kualitas 80), lalu `RegisterPromo` diberi atribut `width`, `height`, `decoding="async"`, dan `fetchPriority="high"`. Halaman Register juga terbebas dari temuan kontras dan LCP discovery setelah perbaikan ini.

### Hasil Audit Lighthouse

Metode: build produksi (`npm run build`) disajikan oleh `tools/serve-dist.mjs` (Brotli, cache immutable untuk `/assets`, fallback SPA) di `http://localhost:4173/`. Lighthouse 13.9.1 dijalankan lewat `tools/audit.mjs` dengan pengaturan default mobile dan `--preset=desktop`, masing-masing 3 kali; run median berdasarkan skor Performance yang disimpan. Metode ini sama untuk audit sebelum dan sesudah.

| Kategori | Mobile Sebelum | Mobile Sesudah | Desktop Sebelum | Desktop Sesudah |
|---|---|---|---|---|
| Performance | 97 | 100 | 100 | 100 |
| Accessibility | 91 | 100 | 91 | 100 |
| Best Practices | 100 | 100 | 100 | 100 |
| SEO | 90 | 100 | 90 | 100 |

| Metrik | Mobile Sebelum | Mobile Sesudah | Desktop Sebelum | Desktop Sesudah |
|---|---|---|---|---|
| First Contentful Paint | 1,6 s | 0,8 s | 0,5 s | 0,2 s |
| Largest Contentful Paint | 2,5 s | 1,8 s | 0,7 s | 0,4 s |
| Total Blocking Time | 60 ms | 30 ms | 0 ms | 0 ms |
| Cumulative Layout Shift | 0 | 0 | 0 | 0 |
| Speed Index | 1,6 s | 0,9 s | 0,5 s | 0,3 s |

Setelah optimasi, temuan `color-contrast` dan `meta-description` hilang sepenuhnya. Pada `render-blocking-insight`, request CSS Google Fonts sudah tidak ada; yang tersisa hanya CSS aplikasi sendiri (estimasi 150 ms di mobile, turun dari 960 ms). Pada `unused-javascript`, estimasi turun dari 39 KiB ke 34 KiB dan total transfer halaman turun dari 119 KiB ke 108 KiB; kode ikon sudah pindah ke chunk terpisah yang tidak dimuat landing page. Skor Performance tetap 100 untuk kedua mode; run mobile sesudah optimasi menghasilkan 99, 100, 100 dan desktop 100, 100, 100.

### Screenshot

| Kebutuhan | Lokasi |
|---|---|
| Hasil unit test | `docs/screenshots/unit-testing.png` |
| Lighthouse sebelum (mobile, desktop) | `docs/screenshots/before/lighthouse-before-mobile.png`, `lighthouse-before-desktop.png` |
| Lighthouse sesudah (mobile, desktop) | `docs/screenshots/after/lighthouse-after-mobile.png`, `lighthouse-after-desktop.png` |
| Aplikasi desktop dan mobile (landing) | `docs/screenshots/after/app-desktop.png`, `app-mobile.png` |
| Register dan validasi kata sandi | `docs/screenshots/after/register-desktop.png`, `register-validasi.png` |
| Dashboard, Menu, Pesanan, Form Pesanan, Riwayat | `docs/screenshots/after/dashboard-desktop.png`, `dashboard-desktop-viewport.png`, `menu-desktop.png`, `pesanan-desktop.png`, `pesanan-form-desktop.png`, `riwayat-desktop.png`, `dashboard-mobile.png` |
| Laporan lengkap Lighthouse (HTML + JSON) | `docs/lighthouse/before/`, `docs/lighthouse/after/` |

Laporan lengkap BAB 12 tersedia di `Tugas_12_Muhammad_Abyan_Effendi_103022430014.docx` dan `Tugas_12_Muhammad_Abyan_Effendi_103022430014.pdf`.

## Struktur Folder

```
├── backend/
│   ├── prisma/          schema, migrasi, data demo
│   ├── src/
│   │   ├── auth/        register, login
│   │   ├── users/       profil warung
│   │   ├── menu/        menu dan stok
│   │   ├── pesanan/     pesanan dan statistik
│   │   ├── ai/          fitur AI
│   │   └── common/      guard, decorator, filter error, utilitas
│   ├── test/            e2e test
│   └── requests.http    contoh request
├── FRONT_END/           React + Vite + Tailwind
│   ├── public/fonts/    font Plus Jakarta Sans (self-hosted)
│   ├── src/lib/         fungsi murni + unit test Vitest
│   └── vitest.config.js konfigurasi unit test
├── tools/               skrip audit Lighthouse & screenshot (dependensi terpisah)
├── docs/
│   ├── lighthouse/      laporan sebelum/sesudah
│   └── screenshots/     screenshot unit test, Lighthouse, aplikasi
├── render.yaml          konfigurasi deploy Render
└── Tugas_12_Muhammad_Abyan_Effendi_103022430014.docx / .pdf
```

## Cara Menjalankan di Lokal

Yang perlu disiapkan: Node.js versi 20 atau lebih baru, dan PostgreSQL. Bisa juga langsung pakai database Neon.

### Backend

```bash
cd backend
npm install
cp .env.example .env
```

Buka `.env`, lalu isi `DATABASE_URL`, `DIRECT_URL`, dan `JWT_SECRET`. Kalau mau mencoba fitur AI, isi juga `LLM_API_KEY` dengan API key dari https://console.groq.com/keys (gratis).

```bash
npx prisma migrate dev
npx prisma db seed
npm run start:dev
```

Backend jalan di http://localhost:3000 dan Swagger di http://localhost:3000/docs.

Kalau database lokal kamu masih berisi data menu dari tugas pekan 10, migrasi terbaru akan mengosongkan tabel menu, karena sekarang setiap menu harus punya pemilik. Jalankan `npx prisma db seed` lagi setelah migrasi.

Akun untuk mencoba setelah seed:

| Role | Email | Password |
|---|---|---|
| OWNER | owner@warung.id | Owner12345 |
| ADMIN | admin@warung.id | Admin12345 |

### Frontend

```bash
cd FRONT_END
npm install
cp .env.example .env
npm run dev
```

Isi `VITE_API_URL` di `.env` dengan alamat backend (lokal: `http://localhost:3000`). Frontend jalan di http://localhost:5173.

## Isi File .env Backend

| Variabel | Isi |
|---|---|
| `DATABASE_URL` | Alamat database. Kalau pakai Neon, ambil connection string yang ada `-pooler` |
| `DIRECT_URL` | Alamat database untuk migrasi. Kalau pakai Neon, ambil yang tanpa `-pooler`. Di lokal isinya sama dengan `DATABASE_URL` |
| `JWT_SECRET` | Teks rahasia untuk token login, minimal 32 karakter kalau sudah production |
| `JWT_EXPIRES_IN` | Lama token berlaku, default `1d` |
| `CORS_ORIGINS` | Alamat frontend yang boleh mengakses API, pisahkan dengan koma kalau lebih dari satu |
| `LLM_API_KEY` | API key Groq. Kalau kosong, endpoint AI membalas error 503 |
| `LLM_BASE_URL`, `LLM_MODEL` | Default Groq dengan model `openai/gpt-oss-120b`. Bisa diganti ke Gemini lewat dua variabel ini |
| `LLM_REASONING_EFFORT` | Default `low` supaya jawaban AI lebih cepat |
| `PORT` | Port server. Di Render terisi otomatis |

## Daftar Endpoint

Semua endpoint butuh header `Authorization: Bearer <token>`, kecuali `/health`, `/auth/register`, dan `/auth/login`. Detail lengkapnya bisa dicoba langsung di Swagger.

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/health` | Cek server dan database |
| POST | `/auth/register` | Daftar akun dan warung baru |
| POST | `/auth/login` | Login, mendapatkan token |
| GET | `/auth/me` | Data user yang sedang login |
| PATCH | `/users/me` | Ubah profil warung atau status buka tutup |
| GET | `/users` | Daftar semua akun (khusus ADMIN) |
| GET, POST | `/menu` | Lihat daftar menu, tambah menu |
| GET | `/menu/statistik` | Ringkasan menu dan stok |
| GET, PATCH, DELETE | `/menu/:id` | Detail, ubah, atau hapus menu |
| PATCH | `/menu/:id/stok` | Tambah atau kurangi stok |
| GET, POST | `/pesanan` | Lihat daftar pesanan, buat pesanan baru |
| GET | `/pesanan/ringkasan-status` | Jumlah pesanan per status |
| GET | `/pesanan/statistik` | Pendapatan hari ini dan penjualan 7 hari |
| GET, DELETE | `/pesanan/:id` | Detail pesanan, batalkan pesanan yang masih Baru |
| PATCH | `/pesanan/:id/status` | Ubah status: Baru, Diproses, Siap, Selesai |
| POST | `/ai/deskripsi-menu` | Buat deskripsi menu |
| GET | `/ai/insight-penjualan` | Ringkasan penjualan dan saran |
| POST | `/ai/asisten` | Tanya jawab dengan asisten warung |
| GET | `/ai/rekomendasi-stok` | Menu yang perlu ditambah stoknya besok |
| POST | `/ai/tagline-warung` | Buat tagline promosi warung |

## Testing

```bash
cd backend
npm test
npm run test:e2e
npm run lint
```

`npm test` tidak butuh database. `npm run test:e2e` memakai database dari `.env`. Test ini membuat akun uji sendiri lalu menghapusnya lagi, jadi data lain tidak terganggu.

## Alur Git

Backend Tugas Besar II dikerjakan di branch `backend-tubes2`, lalu digabung ke `main` lewat Pull Request. Urutan push:

| Urutan | Anggota | Commit |
|---|---|---|
| 1 | Fairuz | Setup database, konfigurasi env, security, error handling, dan klien LLM |
| 2 | Radhi | Autentikasi JWT, guard, dan role |
| 3 | Abyan | CRUD menu per warung dan AI deskripsi menu |
| 4 | Farrel | Modul pesanan, statistik penjualan, dan AI insight penjualan |
| 5 | Delano | Modul users, e2e test, dan AI asisten warung |
| 6 | Fairuz | AI rekomendasi stok |
| 7 | Radhi | AI tagline warung |

## Deploy

Database (Neon):

1. Buat project baru di https://neon.tech, pilih region Singapore.
2. Klik Connect dan salin dua connection string: yang ada `-pooler` untuk `DATABASE_URL`, dan yang tanpa `-pooler` untuk `DIRECT_URL`. Tambahkan `&connect_timeout=15` di belakang keduanya, karena database Neon yang lama tidak dipakai butuh beberapa detik untuk aktif lagi.

Backend (Render):

1. Di Render, pilih New lalu Blueprint, dan pilih repo ini. Render akan membaca `render.yaml`.
2. Isi environment variable `DATABASE_URL`, `DIRECT_URL`, `CORS_ORIGINS` (alamat Vercel), dan `LLM_API_KEY`. `JWT_SECRET` dibuat otomatis.
3. Kalau mau ada data contoh, ganti `DATABASE_URL` dan `DIRECT_URL` di `.env` lokal ke database Neon, lalu jalankan `npx prisma db seed` dari laptop.
4. Buka `https://<nama-app>.onrender.com/health` untuk memastikan backend sudah jalan.

Render versi gratis akan tidur kalau 15 menit tidak ada request. Request pertama setelah itu bisa makan waktu sekitar satu menit.

Frontend (Vercel):

1. Di Vercel, pilih Add New Project lalu pilih repo ini, dengan Root Directory `FRONT_END`.
2. Isi environment variable `VITE_API_URL` dengan alamat backend di Render.
3. Setelah deploy, masukkan alamat Vercel ke `CORS_ORIGINS` di Render lalu deploy ulang backend.
