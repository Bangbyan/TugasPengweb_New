import { describe, expect, it } from "vitest";
import { formatRupiah, geserTanggal } from "../format";

describe("formatRupiah", () => {
  it("memformat nominal ribuan dengan pemisah titik (happy path)", () => {
    // Arrange
    const angka = 15000;

    // Act
    const hasil = formatRupiah(angka);

    // Assert
    expect(hasil).toBe("Rp 15.000");
  });

  it("memformat nominal jutaan dengan dua pemisah ribuan (happy path)", () => {
    // Arrange
    const angka = 1250000;

    // Act
    const hasil = formatRupiah(angka);

    // Assert
    expect(hasil).toBe("Rp 1.250.000");
  });

  it("memformat angka nol menjadi Rp 0 (edge case)", () => {
    // Arrange
    const angka = 0;

    // Act
    const hasil = formatRupiah(angka);

    // Assert
    expect(hasil).toBe("Rp 0");
  });

  it("mengembalikan Rp 0 ketika nilai kosong null atau undefined (edge case)", () => {
    // Arrange
    const nilaiKosong = [undefined, null];

    // Act
    const hasil = nilaiKosong.map((nilai) => formatRupiah(nilai));

    // Assert
    expect(hasil).toEqual(["Rp 0", "Rp 0"]);
  });

  it("menerima nominal berbentuk string angka dari input formulir (edge case)", () => {
    // Arrange
    const angkaTeks = "25000";

    // Act
    const hasil = formatRupiah(angkaTeks);

    // Assert
    expect(hasil).toBe("Rp 25.000");
  });

  it("mempertahankan tanda minus pada nominal negatif (edge case)", () => {
    // Arrange
    const angkaNegatif = -5000;

    // Act
    const hasil = formatRupiah(angkaNegatif);

    // Assert
    expect(hasil).toBe("Rp -5.000");
  });

  it("tidak melempar error untuk teks bukan angka, hasilnya Rp NaN (invalid input)", () => {
    // Arrange
    const bukanAngka = "abc";

    // Act
    const hasil = formatRupiah(bukanAngka);

    // Assert
    expect(hasil).toBe("Rp NaN");
  });
});

describe("geserTanggal", () => {
  it("menggeser tanggal mundur 6 hari untuk filter 7 hari terakhir (happy path)", () => {
    // Arrange
    const tanggalAwal = "2026-12-28";
    const jumlahHari = -6;

    // Act
    const hasil = geserTanggal(tanggalAwal, jumlahHari);

    // Assert
    expect(hasil).toBe("2026-12-22");
  });

  it("mengembalikan tanggal yang sama ketika digeser 0 hari (edge case)", () => {
    // Arrange
    const tanggalAwal = "2026-12-28";

    // Act
    const hasil = geserTanggal(tanggalAwal, 0);

    // Assert
    expect(hasil).toBe("2026-12-28");
  });

  it("melewati batas bulan dengan benar (edge case)", () => {
    // Arrange
    const tanggalAwal = "2026-03-01";

    // Act
    const hasil = geserTanggal(tanggalAwal, -1);

    // Assert
    expect(hasil).toBe("2026-02-28");
  });

  it("melewati batas tahun dengan benar (edge case)", () => {
    // Arrange
    const tanggalAwal = "2026-12-31";

    // Act
    const hasil = geserTanggal(tanggalAwal, 1);

    // Assert
    expect(hasil).toBe("2027-01-01");
  });

  it("menangani tahun kabisat dengan benar (edge case)", () => {
    // Arrange
    const tanggalAwal = "2028-03-01";

    // Act
    const hasil = geserTanggal(tanggalAwal, -1);

    // Assert
    expect(hasil).toBe("2028-02-29");
  });

  it("menggeser maju melewati akhir bulan (edge case)", () => {
    // Arrange
    const tanggalAwal = "2026-01-30";

    // Act
    const hasil = geserTanggal(tanggalAwal, 3);

    // Assert
    expect(hasil).toBe("2026-02-02");
  });

  it("melempar RangeError untuk format tanggal tidak valid (invalid input)", () => {
    // Arrange
    const tanggalTidakValid = "bukan-tanggal";

    // Act
    const aksi = () => geserTanggal(tanggalTidakValid, -1);

    // Assert
    expect(aksi).toThrow(RangeError);
  });
});
