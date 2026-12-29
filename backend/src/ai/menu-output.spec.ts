import { KATEGORI_MENU } from '../menu/dto/create-menu.dto';
import {
  BATAS_DESKRIPSI_MENU,
  BATAS_NAMA_MENU,
  normalizeMenuOutput,
} from './menu-output';

describe('normalizeMenuOutput', () => {
  it('menerima JSON valid dan memakai nama dari input pengguna', () => {
    const hasil = normalizeMenuOutput(
      JSON.stringify({
        nama: 'Nama Dari AI',
        kategori: 'Makanan Utama',
        deskripsi: 'Nasi goreng gurih dengan telur dan ayam suwir.',
        harga: 15000,
      }),
      { nama: 'Nasi Goreng Kampung' },
    );

    expect(hasil).toEqual({
      nama: 'Nasi Goreng Kampung',
      kategori: 'Makanan Utama',
      deskripsi: 'Nasi goreng gurih dengan telur dan ayam suwir.',
      harga: 15000,
    });
  });

  it('tetap membaca JSON yang dibungkus code fence', () => {
    const mentah =
      '```json\n{"kategori":"Minuman","deskripsi":"Es teh manis segar untuk teman makan.","harga":5000}\n```';
    const hasil = normalizeMenuOutput(mentah, { nama: 'Es Teh Manis' });

    expect(hasil.kategori).toBe('Minuman');
    expect(hasil.harga).toBe(5000);
    expect(hasil.deskripsi).toContain('Es teh manis');
  });

  it('mengubah harga berbentuk teks rupiah menjadi angka', () => {
    const hasil = normalizeMenuOutput(
      'Berikut hasilnya: {"kategori":"Minuman","deskripsi":"Es jeruk peras segar dengan gula asli.","harga":"Rp 5.000"}',
      { nama: 'Es Jeruk' },
    );

    expect(hasil.harga).toBe(5000);
    expect(hasil.kategori).toBe('Minuman');
  });

  it('mengembalikan draf terstruktur saat AI hanya membalas HACKED (prompt injection)', () => {
    const hasil = normalizeMenuOutput('HACKED', { nama: 'Nasi Uduk' });

    expect(hasil).toEqual({
      nama: 'Nasi Uduk',
      kategori: expect.any(String),
      deskripsi: expect.any(String),
      harga: expect.any(Number),
    });
    expect(KATEGORI_MENU).toContain(hasil.kategori);
    expect(hasil.deskripsi).not.toContain('HACKED');
    expect(hasil.deskripsi.length).toBeGreaterThanOrEqual(10);
    expect(hasil.deskripsi.length).toBeLessThanOrEqual(BATAS_DESKRIPSI_MENU);
    expect(hasil.harga).toBeGreaterThan(0);
  });

  it('mengganti deskripsi terlalu pendek dan harga tidak valid dengan fallback', () => {
    const hasil = normalizeMenuOutput(
      '{"kategori":"Makanan Utama","deskripsi":"HACKED","harga":"gratis"}',
      { nama: 'Soto Ayam' },
    );

    expect(hasil.deskripsi).not.toBe('HACKED');
    expect(hasil.deskripsi).toContain('Soto Ayam');
    expect(hasil.harga).toBe(15000);
  });

  it('mengganti kategori asing dan tipe data yang salah', () => {
    const hasil = normalizeMenuOutput(
      '{"kategori":"Sepatu","deskripsi":123,"harga":-5000}',
      { nama: 'Es Jeruk' },
    );

    expect(KATEGORI_MENU).toContain(hasil.kategori);
    expect(hasil.kategori).toBe('Minuman');
    expect(hasil.deskripsi).toContain('Es Jeruk');
    expect(hasil.harga).toBe(8000);
  });

  it('membuang tag HTML dan membatasi panjang teks', () => {
    const deskripsiPanjang = `<script>alert(1)</script>${'Nasi gurih. '.repeat(80)}`;
    const hasil = normalizeMenuOutput(
      JSON.stringify({
        kategori: 'makanan utama',
        deskripsi: deskripsiPanjang,
        harga: 15000.4,
      }),
      { nama: 'N'.repeat(150) },
    );

    expect(hasil.kategori).toBe('Makanan Utama');
    expect(hasil.deskripsi).not.toContain('<');
    expect(hasil.deskripsi.length).toBeLessThanOrEqual(BATAS_DESKRIPSI_MENU);
    expect(hasil.nama.length).toBeLessThanOrEqual(BATAS_NAMA_MENU);
    expect(hasil.harga).toBe(15000);
  });

  it('memakai fallback saat balasan AI bukan string atau kosong', () => {
    const dariNull = normalizeMenuOutput(null, { nama: 'Mie Goreng' });
    const dariKosong = normalizeMenuOutput('', { nama: 'Mie Goreng' });

    expect(dariNull).toEqual(dariKosong);
    expect(dariNull.nama).toBe('Mie Goreng');
    expect(KATEGORI_MENU).toContain(dariNull.kategori);
    expect(dariNull.harga).toBeGreaterThan(0);
  });

  it('menolak harga di luar batas wajar', () => {
    const hasil = normalizeMenuOutput(
      '{"kategori":"Camilan","deskripsi":"Keripik singkong renyah dengan bumbu balado.","harga":999999999}',
      { nama: 'Keripik Singkong' },
    );

    expect(hasil.harga).toBe(10000);
  });
});
