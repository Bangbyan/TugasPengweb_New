import { useState } from "react";
import { api } from "../../lib/api";
import Button from "../Atoms/Button";
import Alert from "../Atoms/Alert";

const KATEGORI_MENU = ["Makanan Utama", "Minuman", "Camilan", "Bahan Baku"];

const inputClass =
  "w-full rounded-md border border-gray-300 bg-white px-3.5 py-2.5 text-sm outline-none focus:border-blue-600";
const labelClass = "mb-1.5 block text-[11px] font-bold tracking-wide text-gray-900";

const PembuatMenuAI = () => {
  const [nama, setNama] = useState("");
  const [informasi, setInformasi] = useState("");
  const [draf, setDraf] = useState(null);
  const [memuat, setMemuat] = useState(false);
  const [menyimpan, setMenyimpan] = useState(false);
  const [error, setError] = useState("");
  const [sukses, setSukses] = useState("");

  const mintaDraf = async (e) => {
    e.preventDefault();
    if (!nama.trim()) {
      setError("Nama menu wajib diisi sebelum meminta bantuan AI.");
      return;
    }

    setError("");
    setSukses("");
    setMemuat(true);
    try {
      const hasil = await api.post("/ai/generate-menu", {
        nama: nama.trim(),
        informasi: informasi.trim() || undefined,
      });
      setDraf({
        nama: hasil.nama ?? "",
        kategori: KATEGORI_MENU.includes(hasil.kategori) ? hasil.kategori : "Makanan Utama",
        harga: String(hasil.harga ?? ""),
        deskripsi: hasil.deskripsi ?? "",
        stokAwal: "",
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setMemuat(false);
    }
  };

  const ubahDraf = (e) => {
    setDraf({ ...draf, [e.target.name]: e.target.value });
  };

  const simpanMenu = async (e) => {
    e.preventDefault();
    setError("");
    setSukses("");

    if (!draf.nama.trim() || !draf.deskripsi.trim()) {
      setError("Nama menu dan deskripsi wajib diisi.");
      return;
    }
    if (draf.harga === "" || Number(draf.harga) < 0) {
      setError("Harga harus berupa angka 0 atau lebih.");
      return;
    }
    if (draf.stokAwal === "" || Number(draf.stokAwal) < 0) {
      setError("Stok awal wajib diisi dan tidak boleh negatif.");
      return;
    }

    setMenyimpan(true);
    try {
      await api.post("/menu", {
        nama: draf.nama.trim(),
        kategori: draf.kategori,
        harga: Number(draf.harga),
        deskripsi: draf.deskripsi.trim(),
        stokAwal: Number(draf.stokAwal),
      });
      setSukses(`Menu "${draf.nama.trim()}" berhasil disimpan.`);
      setDraf(null);
      setNama("");
      setInformasi("");
    } catch (err) {
      setError(err.message);
    } finally {
      setMenyimpan(false);
    }
  };

  return (
    <section
      id="pembuat-menu-ai"
      className="mb-10 rounded-lg border border-blue-100 bg-gradient-to-br from-blue-50 to-white p-5 sm:p-6"
    >
      <div className="flex items-start gap-3">
        <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg bg-[#0b63ce] text-white">
          <ion-icon name="create-outline" className="text-2xl" />
        </div>
        <div>
          <p className="text-xs font-bold tracking-wide text-[#0b63ce]">ASISTEN AI</p>
          <h2 className="text-lg font-bold text-gray-900">Pembuat Deskripsi Menu</h2>
          <p className="text-sm text-gray-600">
            Isi nama menu dan informasi tambahan, lalu minta AI membuatkan draf. Hasilnya hanya draf, periksa dan edit
            dulu sebelum disimpan.
          </p>
        </div>
      </div>

      <form onSubmit={mintaDraf} className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div>
          <label htmlFor="ai-nama-menu" className={labelClass}>
            NAMA MENU
          </label>
          <input
            id="ai-nama-menu"
            type="text"
            value={nama}
            onChange={(e) => setNama(e.target.value)}
            maxLength={100}
            placeholder="Contoh: Nasi Goreng Kampung"
            className={inputClass}
          />
        </div>

        <div className="sm:row-span-2">
          <label htmlFor="ai-informasi-menu" className={labelClass}>
            INFORMASI TAMBAHAN (OPSIONAL)
          </label>
          <textarea
            id="ai-informasi-menu"
            rows="3"
            value={informasi}
            onChange={(e) => setInformasi(e.target.value)}
            maxLength={500}
            placeholder="Contoh: Bahan nasi, telur, ayam suwir, kecap. Rasa gurih manis, porsi mengenyangkan."
            className={inputClass}
          />
        </div>

        <div className="flex items-end">
          <Button type="submit" disabled={memuat || !nama.trim()} className="w-full sm:w-auto">
            <ion-icon name={memuat ? "hourglass-outline" : "sparkles-outline"} />
            {memuat ? "Menyusun draf..." : draf ? "Buat Ulang Draf" : "Buat Draf dengan AI"}
          </Button>
        </div>
      </form>

      {error && (
        <div className="mt-4">
          <Alert>{error}</Alert>
        </div>
      )}
      {sukses && (
        <div className="mt-4">
          <Alert jenis="sukses">{sukses}</Alert>
        </div>
      )}

      {draf && (
        <form onSubmit={simpanMenu} className="mt-5 rounded-md border border-gray-200 bg-white p-4 sm:p-5">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2 border-b border-gray-100 pb-3">
            <div>
              <p className="text-sm font-bold text-gray-900">Draf Hasil AI</p>
              <p className="text-xs text-gray-500">Belum tersimpan. Edit bagian yang perlu, isi stok awal, lalu klik Simpan Menu.</p>
            </div>
            <span className="rounded-full bg-amber-50 px-2.5 py-1 text-[11px] font-semibold text-amber-700">
              DRAF · BELUM DISIMPAN
            </span>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label htmlFor="draf-nama" className={labelClass}>
                NAMA MENU
              </label>
              <input
                id="draf-nama"
                name="nama"
                type="text"
                value={draf.nama}
                onChange={ubahDraf}
                required
                maxLength={100}
                className={inputClass}
              />
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="draf-kategori" className={labelClass}>
                  KATEGORI
                </label>
                <select
                  id="draf-kategori"
                  name="kategori"
                  value={draf.kategori}
                  onChange={ubahDraf}
                  className={inputClass}
                >
                  {KATEGORI_MENU.map((k) => (
                    <option key={k} value={k}>
                      {k}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label htmlFor="draf-harga" className={labelClass}>
                  HARGA PER PORSI (RP)
                </label>
                <input
                  id="draf-harga"
                  name="harga"
                  type="number"
                  min="0"
                  value={draf.harga}
                  onChange={ubahDraf}
                  required
                  className={inputClass}
                />
              </div>
            </div>

            <div className="sm:col-span-2">
              <label htmlFor="draf-deskripsi" className={labelClass}>
                DESKRIPSI
              </label>
              <textarea
                id="draf-deskripsi"
                name="deskripsi"
                rows="3"
                maxLength={500}
                value={draf.deskripsi}
                onChange={ubahDraf}
                required
                className={inputClass}
              />
            </div>

            <div>
              <label htmlFor="draf-stok-awal" className={labelClass}>
                STOK AWAL (PORSI)
              </label>
              <input
                id="draf-stok-awal"
                name="stokAwal"
                type="number"
                min="0"
                value={draf.stokAwal}
                onChange={ubahDraf}
                placeholder="Contoh: 10"
                required
                className={inputClass}
              />
            </div>
          </div>

          <div className="mt-5 flex flex-wrap justify-end gap-3 border-t border-gray-100 pt-4">
            <Button variant="outline" onClick={() => setDraf(null)} disabled={menyimpan}>
              Buang Draf
            </Button>
            <Button type="submit" disabled={menyimpan}>
              <ion-icon name="checkmark-outline" />
              {menyimpan ? "Menyimpan..." : "Simpan Menu"}
            </Button>
          </div>
        </form>
      )}
    </section>
  );
};

export default PembuatMenuAI;
