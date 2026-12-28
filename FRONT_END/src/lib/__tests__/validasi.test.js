import { describe, expect, it } from "vitest";
import { validasiKataSandi } from "../validasi";

const PESAN_BEDA = "Konfirmasi kata sandi tidak sama";
const PESAN_LEMAH = "Kata sandi minimal 8 karakter dan mengandung huruf serta angka";

describe("validasiKataSandi", () => {
  it("mengembalikan string kosong untuk kata sandi valid (happy path)", () => {
    // Arrange
    const password = "Rahasia123";
    const konfirmasi = "Rahasia123";

    // Act
    const hasil = validasiKataSandi(password, konfirmasi);

    // Assert
    expect(hasil).toBe("");
  });

  it("menerima kata sandi tepat 8 karakter yang memuat huruf dan angka (edge case batas minimum)", () => {
    // Arrange
    const password = "Abcdefg1";

    // Act
    const hasil = validasiKataSandi(password, password);

    // Assert
    expect(hasil).toBe("");
  });

  it("menolak konfirmasi kata sandi yang berbeda (invalid input)", () => {
    // Arrange
    const password = "Rahasia123";
    const konfirmasi = "Rahasia124";

    // Act
    const hasil = validasiKataSandi(password, konfirmasi);

    // Assert
    expect(hasil).toBe(PESAN_BEDA);
  });

  it("menolak kata sandi kurang dari 8 karakter (edge case)", () => {
    // Arrange
    const password = "Abc123";

    // Act
    const hasil = validasiKataSandi(password, password);

    // Assert
    expect(hasil).toBe(PESAN_LEMAH);
  });

  it("menolak kata sandi tanpa angka (invalid input)", () => {
    // Arrange
    const password = "RahasiaPanjang";

    // Act
    const hasil = validasiKataSandi(password, password);

    // Assert
    expect(hasil).toBe(PESAN_LEMAH);
  });

  it("menolak kata sandi tanpa huruf (invalid input)", () => {
    // Arrange
    const password = "12345678";

    // Act
    const hasil = validasiKataSandi(password, password);

    // Assert
    expect(hasil).toBe(PESAN_LEMAH);
  });

  it("memeriksa aturan panjang saat kedua isian sama-sama kosong (kondisi khusus)", () => {
    // Arrange
    const password = "";
    const konfirmasi = "";

    // Act
    const hasil = validasiKataSandi(password, konfirmasi);

    // Assert
    expect(hasil).toBe(PESAN_LEMAH);
  });
});
