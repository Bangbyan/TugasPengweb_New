/**
 * Memvalidasi kata sandi dan konfirmasinya pada form pendaftaran akun.
 *
 * Urutan pemeriksaan dipertahankan sama seperti logika awal di RegisterPage:
 * 1. Konfirmasi harus sama persis dengan kata sandi.
 * 2. Kata sandi minimal 8 karakter serta memuat huruf dan angka.
 *
 * @param {string} password Kata sandi yang diketik pengguna.
 * @param {string} konfirmasi Isian ulang kata sandi.
 * @returns {string} Pesan kesalahan untuk pengguna, atau string kosong bila valid.
 */
export const validasiKataSandi = (password, konfirmasi) => {
  if (password !== konfirmasi) {
    return "Konfirmasi kata sandi tidak sama";
  }
  if (password.length < 8 || !/[A-Za-z]/.test(password) || !/\d/.test(password)) {
    return "Kata sandi minimal 8 karakter dan mengandung huruf serta angka";
  }
  return "";
};
