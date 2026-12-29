import { KATEGORI_MENU } from '../menu/dto/create-menu.dto';
import { bersihkanTeks } from '../common/utils/sanitize';

export const BATAS_NAMA_MENU = 100;
export const BATAS_DESKRIPSI_MENU = 500;
const HARGA_MAKSIMUM = 10_000_000;

const HARGA_BAWAAN: Record<string, number> = {
  'Makanan Utama': 15000,
  Minuman: 8000,
  Camilan: 10000,
  'Bahan Baku': 12000,
};

export interface MenuDraft {
  nama: string;
  kategori: string;
  deskripsi: string;
  harga: number;
}

function rapikanTeks(nilai: unknown, maksimal: number): string {
  if (typeof nilai !== 'string') return '';
  const bersih = bersihkanTeks(nilai) as string;
  return bersih
    .replace(/[*_`#>]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, maksimal)
    .trim();
}

function ambilObjekJson(mentah: unknown): Record<string, unknown> | null {
  if (typeof mentah !== 'string') return null;

  const teks = mentah
    .replace(/^\s*```(?:json)?\s*/i, '')
    .replace(/\s*```\s*$/i, '')
    .trim();
  const awal = teks.indexOf('{');
  const akhir = teks.lastIndexOf('}');
  if (awal === -1 || akhir <= awal) return null;

  try {
    const hasil: unknown = JSON.parse(teks.slice(awal, akhir + 1));
    if (!hasil || typeof hasil !== 'object' || Array.isArray(hasil)) {
      return null;
    }
    return hasil as Record<string, unknown>;
  } catch {
    return null;
  }
}

function tebakKategori(teks: string): string | null {
  const t = teks.toLowerCase();
  if (/(minum|kopi|teh|jus|susu|es\b|air)/.test(t)) return 'Minuman';
  if (/(camil|snack|gorengan|keripik|kue|roti|pisang)/.test(t))
    return 'Camilan';
  if (/(bahan|bumbu|mentah|telur|beras|minyak|gula|tepung)/.test(t)) {
    return 'Bahan Baku';
  }
  if (/(makan|nasi|mie|mi\b|ayam|soto|sate|bakso|sayur|ikan|daging)/.test(t)) {
    return 'Makanan Utama';
  }
  return null;
}

export function normalisasiKategori(nilai: unknown): string | null {
  if (typeof nilai !== 'string') return null;
  const teks = nilai.trim();
  const cocok = KATEGORI_MENU.find(
    (kategori) => kategori.toLowerCase() === teks.toLowerCase(),
  );
  return cocok ?? tebakKategori(teks);
}

function normalisasiHarga(nilai: unknown, kategori: string): number {
  const bawaan = HARGA_BAWAAN[kategori] ?? 15000;
  let angka: number;

  if (typeof nilai === 'number') {
    angka = nilai;
  } else if (typeof nilai === 'string') {
    const teks = nilai
      .replace(/rp\.?/gi, '')
      .trim()
      .replace(/[.,]\d{2}$/, '')
      .replace(/[^\d-]/g, '');
    angka = teks === '' || teks === '-' ? Number.NaN : Number(teks);
  } else {
    return bawaan;
  }

  if (!Number.isFinite(angka)) return bawaan;
  angka = Math.round(angka);
  if (angka < 1 || angka > HARGA_MAKSIMUM) return bawaan;
  return angka;
}

function deskripsiBawaan(nama: string, kategori: string): string {
  const pelengkap = kategori === 'Minuman' ? 'teman makan' : 'sajian';
  return `${nama} adalah ${pelengkap} yang lezat dan terjangkau.`;
}

/**
 * Mengubah jawaban mentah AI menjadi draf menu yang aman dipakai frontend.
 * Teks mentah AI tidak pernah diteruskan langsung; field yang tidak valid
 * diganti dengan nilai bawaan.
 */
export function normalizeMenuOutput(
  mentah: unknown,
  masukan: { nama?: unknown } = {},
): MenuDraft {
  const namaMasukan =
    rapikanTeks(masukan.nama, BATAS_NAMA_MENU) || 'Menu Tanpa Nama';
  const objek = ambilObjekJson(mentah);

  const kategoriDariAi = normalisasiKategori(objek?.kategori);
  const kategoriTebakan =
    tebakKategori(namaMasukan) ??
    tebakKategori(rapikanTeks(objek?.deskripsi, BATAS_DESKRIPSI_MENU));
  const kategori = kategoriDariAi ?? kategoriTebakan ?? 'Makanan Utama';

  const deskripsiAi = rapikanTeks(objek?.deskripsi, BATAS_DESKRIPSI_MENU);
  const deskripsi =
    deskripsiAi.length >= 10
      ? deskripsiAi
      : deskripsiBawaan(namaMasukan, kategori);

  return {
    nama: namaMasukan,
    kategori,
    deskripsi,
    harga: normalisasiHarga(objek?.harga, kategori),
  };
}
