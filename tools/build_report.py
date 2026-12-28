# -*- coding: utf-8 -*-
"""Membangun laporan ringkas Tugas 12 (BAB 12) dalam format DOCX.

Gaya mengikuti laporan Tugas 12 sebelumnya (Letter, Calibri 12, tabel Arial
dengan header biru muda, gambar berdampingan), dengan data terbaru dari
frontend React, Vitest, dan Lighthouse.

Jalankan dari mana saja:  python tools/build_report.py
Output: Tugas_12_Muhammad_Abyan_Effendi_103022430014.docx di root proyek.
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from PIL import Image as PILImage

ROOT = Path(__file__).resolve().parent.parent
SHOT = ROOT / "docs" / "screenshots"
OUT = ROOT / "Tugas_12_Muhammad_Abyan_Effendi_103022430014.docx"

NAMA = "Muhammad Abyan Effendi"
URL_REPO = "https://github.com/Bangbyan/Tugas_Pengweb.git"

ALIGN = {
    "left": WD_ALIGN_PARAGRAPH.LEFT,
    "center": WD_ALIGN_PARAGRAPH.CENTER,
    "right": WD_ALIGN_PARAGRAPH.RIGHT,
    "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
}

TOKEN = re.compile(r"(\*\*.+?\*\*)")

# Warna mengikuti laporan acuan
HEADER_FILL = "DCE6F1"
LINK_COLOR = "0563C1"


# ---------------------------------------------------------------------------
# Utilitas XML / font
# ---------------------------------------------------------------------------
def _set_rfonts(rPr, name):
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rFonts.get(qn(attr)) is not None:
            del rFonts.attrib[qn(attr)]
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), name)


def _clear_theme_color(rPr):
    color_el = rPr.find(qn("w:color"))
    if color_el is not None:
        for attr in ("w:themeColor", "w:themeShade", "w:themeTint"):
            if color_el.get(qn(attr)) is not None:
                del color_el.attrib[qn(attr)]


def set_style_font(style, name="Calibri", size=None, bold=None, italic=None, underline=None, color=None):
    style.font.name = name
    rPr = style.element.get_or_add_rPr()
    _set_rfonts(rPr, name)
    if size is not None:
        style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if italic is not None:
        style.font.italic = italic
    if underline is not None:
        style.font.underline = underline
    if color is not None:
        style.font.color.rgb = RGBColor.from_string(color)
        _clear_theme_color(rPr)


def style_run(run, name=None, size=None, bold=None, italic=None, underline=None, color=None):
    if name:
        run.font.name = name
        _set_rfonts(run._element.get_or_add_rPr(), name)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if underline is not None:
        run.font.underline = underline
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
        _clear_theme_color(run._element.get_or_add_rPr())


def add_rich(par, text, size=None, font=None, color=None, bold=False, italic=False):
    """Menambahkan teks dengan penanda **tebal**."""
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            run = par.add_run(part[2:-2])
            run.bold = True
        else:
            run = par.add_run(part)
            if bold:
                run.bold = True
        if italic:
            run.italic = True
        if font or size or color:
            style_run(run, name=font, size=size, color=color)
    return par


def cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def cell_margins(cell, top=28, bottom=28, left=70, right=70):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for key, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{key}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tcPr.append(mar)


def set_table_borders(table, val="none"):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), "0")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "auto")
        borders.append(el)
    existing = tblPr.find(qn("w:tblBorders"))
    if existing is not None:
        tblPr.remove(existing)
    tblPr.append(borders)


def set_table_cellmar_zero(table):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for key in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{key}")
        el.set(qn("w:w"), "0")
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    existing = tblPr.find(qn("w:tblCellMar"))
    if existing is not None:
        tblPr.remove(existing)
    tblPr.append(mar)


# ---------------------------------------------------------------------------
# Dokumen & gaya
# ---------------------------------------------------------------------------
doc = Document()

# Font default dokumen -> Calibri
styles_el = doc.styles.element
rpr_default = styles_el.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).find(qn("w:rPr"))
_set_rfonts(rpr_default, "Calibri")

normal = doc.styles["Normal"]
set_style_font(normal, "Calibri", 12, color="000000")
npf = normal.paragraph_format
npf.line_spacing = 1.15
npf.space_before = Pt(0)
npf.space_after = Pt(10)
npf.alignment = WD_ALIGN_PARAGRAPH.LEFT
npf.widow_control = True

# Heading 1: tampil seperti judul bagian pada laporan acuan, tetap gaya Heading asli
h1 = doc.styles["Heading 1"]
set_style_font(h1, "Calibri", 12, bold=True, italic=False, underline=True, color="000000")
h1pf = h1.paragraph_format
h1pf.space_before = Pt(0)
h1pf.space_after = Pt(8.5)
h1pf.line_spacing = 1.15
h1pf.keep_with_next = True
h1pf.alignment = WD_ALIGN_PARAGRAPH.LEFT


def add_custom_style(name, font, size, bold=False, italic=False, align="center",
                     before=0, after=0, line=1.0, keep_next=False, left_indent=None,
                     hanging=None, color="000000"):
    st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    st.base_style = doc.styles["Normal"]
    set_style_font(st, font, size, bold=bold, italic=italic, color=color)
    pf = st.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.alignment = ALIGN[align]
    pf.keep_with_next = keep_next
    if left_indent is not None:
        pf.left_indent = Cm(left_indent)
    if hanging is not None:
        pf.first_line_indent = Cm(-hanging)
    return st


add_custom_style("Caption Tabel", "Arial", 10, bold=True, align="center",
                 before=8, after=3, line=1.0, keep_next=True)
add_custom_style("Caption Gambar", "Arial", 10, italic=True, align="center",
                 before=3, after=10, line=1.0, keep_next=False)
add_custom_style("Subcaption", "Arial", 9, italic=True, align="center",
                 before=3, after=0, line=1.0, keep_next=True)
add_custom_style("Catatan Tabel", "Arial", 9, italic=True, align="left",
                 before=2, after=6, line=1.0, keep_next=False)
add_custom_style("Item Daftar", "Calibri", 12, align="left",
                 before=0, after=4, line=1.15, keep_next=False,
                 left_indent=0.76, hanging=0.76)
add_custom_style("Teks Gambar", "Calibri", 12, align="center",
                 before=6, after=0, line=1.0, keep_next=True)
add_custom_style("Teks Gambar Kiri", "Calibri", 12, align="left",
                 before=6, after=0, line=1.0, keep_next=True)

# Ukuran halaman mengikuti acuan: Letter, margin 1 inci
sec = doc.sections[0]
sec.page_width = Inches(8.5)
sec.page_height = Inches(11)
sec.left_margin = Inches(1)
sec.right_margin = Inches(1)
sec.top_margin = Inches(1)
sec.bottom_margin = Inches(1)
sec.header_distance = Inches(0.5)
sec.footer_distance = Inches(0.5)

# Nomor halaman kecil di tengah bawah
fpar = sec.footer.paragraphs[0]
fpar.alignment = WD_ALIGN_PARAGRAPH.CENTER
fpar.paragraph_format.space_before = Pt(0)
fpar.paragraph_format.space_after = Pt(0)


def add_page_field(par):
    def fld(kind):
        r = par.add_run()
        el = OxmlElement("w:fldChar")
        el.set(qn("w:fldCharType"), kind)
        r._r.append(el)
        style_run(r, name="Calibri", size=10, color="595959")

    fld("begin")
    r = par.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = " PAGE "
    r._r.append(it)
    style_run(r, name="Calibri", size=10, color="595959")
    fld("separate")
    rt = par.add_run("1")
    style_run(rt, name="Calibri", size=10, color="595959")
    fld("end")


add_page_field(fpar)


# ---------------------------------------------------------------------------
# Helper konten
# ---------------------------------------------------------------------------
def body(text, after=10, before=0, keep_next=False, align="left", style=None):
    par = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    add_rich(par, text)
    pf = par.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.15
    pf.alignment = ALIGN[align]
    pf.keep_with_next = keep_next
    return par


def header_line(text):
    par = doc.add_paragraph()
    add_rich(par, text)
    pf = par.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.15
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return par


def heading(text):
    par = doc.add_heading(level=1)
    run = par.add_run(text)
    style_run(run, name="Calibri", size=12, bold=True, italic=False, underline=True, color="000000")
    pf = par.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(8.5)
    pf.line_spacing = 1.15
    pf.keep_with_next = True
    return par


def numbered(no, text, after=4):
    par = doc.add_paragraph(style="Item Daftar")
    pf = par.paragraph_format
    pf.tab_stops.add_tab_stop(Cm(0.76))
    add_rich(par, f"{no}.\t{text}")
    pf.space_after = Pt(after)
    return par


def tabel(label, judul, headers, rows, widths, aligns=None, font_size=11, body_aligns=None,
          after=0):
    assert sum(widths) <= 13.98, sum(widths)
    cap = doc.add_paragraph(style="Caption Tabel")
    add_rich(cap, f"{label}. {judul}", font="Arial", size=10)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = doc.styles["Table Grid"]
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    total_dxa = int(round(sum(widths) / 2.54 * 1440))
    tblPr = table._tbl.tblPr
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    tblW.set(qn("w:type"), "dxa")
    tblW.set(qn("w:w"), str(total_dxa))

    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)

    aligns = aligns or ["left"] * len(headers)

    def isi(cell, teks, bold=False, fill=None, rata="left", keep=True):
        cell.width = Cm(widths[col_idx[0]])
        if fill:
            cell_shading(cell, fill)
        cell_margins(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        par = cell.paragraphs[0]
        pf = par.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pf.alignment = ALIGN[rata]
        pf.keep_with_next = keep
        add_rich(par, teks, size=font_size, font="Arial", bold=bold)

    col_idx = [0]
    hdr = table.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))
    for i, h in enumerate(headers):
        col_idx[0] = i
        isi(hdr.cells[i], h, bold=True, fill=HEADER_FILL, rata="center", keep=True)

    for r_idx, row in enumerate(rows):
        tr = table.add_row()
        trPr = tr._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        last_row = r_idx == len(rows) - 1
        for i, val in enumerate(row):
            col_idx[0] = i
            rata = body_aligns[i] if body_aligns else aligns[i]
            isi(tr.cells[i], str(val), fill=None, rata=rata, keep=not last_row)

    for i, gc in enumerate(table._tbl.tblGrid.findall(qn("w:gridCol"))):
        gc.set(qn("w:w"), str(int(round(widths[i] / 2.54 * 1440))))
    return table


def gambar_tunggal(rel, caption_text, width_cm=10.5, before=6):
    path = SHOT / rel
    PILImage.open(path)  # memastikan berkas ada & valid
    par = doc.add_paragraph(style="Teks Gambar")
    par.paragraph_format.space_before = Pt(before)
    par.add_run().add_picture(str(path), width=Cm(width_cm))
    cap = doc.add_paragraph(style="Caption Gambar")
    add_rich(cap, caption_text, font="Arial", size=10, italic=True)
    return par


def gambar_pasangan(rel1, sub1, rel2, sub2, caption_text, widths_cm, table_width=13.97):
    p1, p2 = SHOT / rel1, SHOT / rel2
    for p in (p1, p2):
        PILImage.open(p)
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table, "none")
    set_table_cellmar_zero(table)
    tblPr = table._tbl.tblPr
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    tblW.set(qn("w:type"), "dxa")
    tblW.set(qn("w:w"), str(int(round(table_width / 2.54 * 1440))))
    col_w = [table_width / 2, table_width / 2]
    for i, w in enumerate(col_w):
        table.columns[i].width = Cm(w)
    for i, gc in enumerate(table._tbl.tblGrid.findall(qn("w:gridCol"))):
        gc.set(qn("w:w"), str(int(round(col_w[i] / 2.54 * 1440))))

    tr = table.rows[0]
    trPr = tr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))
    for idx, (img, sub, w) in enumerate(((p1, sub1, widths_cm[0]), (p2, sub2, widths_cm[1]))):
        cell = tr.cells[idx]
        cell.width = Cm(col_w[idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.BOTTOM
        par = cell.paragraphs[0]
        pf = par.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pf.keep_with_next = True
        par.add_run().add_picture(str(img), width=Cm(w))
        subpar = cell.add_paragraph(style="Subcaption")
        add_rich(subpar, sub, font="Arial", size=9, italic=True)
        subpar.paragraph_format.keep_with_next = True

    cap = doc.add_paragraph(style="Caption Gambar")
    add_rich(cap, caption_text, font="Arial", size=10, italic=True)
    return table


# ---------------------------------------------------------------------------
# header laporan
# ---------------------------------------------------------------------------
judul = doc.add_paragraph()
judul.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
judul.paragraph_format.space_before = Pt(0)
judul.paragraph_format.space_after = Pt(8)
judul.paragraph_format.line_spacing = 1.15
r = judul.add_run("Tugas 12")
style_run(r, name="Calibri", size=12, bold=True, underline=True, color="000000")

header_line("Nama  : Muhammad Abyan Effendi")
header_line("Kelas : SE-48-01")
header_line("Nim : 103022430014")

# ===========================================================================
# UNIT TESTING
# ===========================================================================
heading("Unit Testing :")

body(
    "**Fungsi yang diuji.** Saya memilih tiga fungsi JavaScript murni yang dipakai frontend React Warung UMKM, "
    "yaitu formatRupiah, geserTanggal, dan validasiKataSandi. Dua fungsi pertama ada di "
    "FRONT_END/src/lib/format.js; validasiKataSandi sebelumnya ditulis di RegisterPage.jsx lalu dipindahkan ke "
    "FRONT_END/src/lib/validasi.js tanpa mengubah urutan pemeriksaan maupun pesan kesalahannya."
)
body(
    "**formatRupiah(angka).** Mengubah nominal angka menjadi teks rupiah format Indonesia. Kontrak: menerima "
    "number, string angka, null, atau undefined dan mengembalikan string; 15000 menjadi \"Rp 15.000\", "
    "\"25000\" menjadi \"Rp 25.000\", 0, null, dan undefined menjadi \"Rp 0\", sedangkan -5000 menjadi "
    "\"Rp -5.000\". Teks bukan angka seperti \"abc\" menghasilkan \"Rp NaN\" tanpa melempar error; perilaku "
    "ini didokumentasikan lewat test. Dipakai di halaman menu, pesanan, dashboard, dan riwayat."
)
body(
    "**geserTanggal(iso, hari).** Menggeser tanggal ISO (YYYY-MM-DD) sejauh sejumlah hari; hari boleh positif, "
    "nol, atau negatif. Kontrak: tanggal dibentuk pukul 12.00 WIB, digeser dengan setUTCDate, lalu diformat ke "
    "ISO memakai zona Asia/Jakarta sehingga tidak bergantung pada zona waktu mesin. Contoh: \"2026-12-28\" "
    "digeser -6 menghasilkan \"2026-12-22\"; pergantian bulan, tahun, dan tahun kabisat ditangani dengan "
    "benar. Tanggal tidak valid seperti \"bukan-tanggal\" melempar RangeError. Dipakai di halaman Riwayat "
    "Transaksi untuk filter 7 hari terakhir."
)
body(
    "**validasiKataSandi(password, konfirmasi).** Memeriksa kata sandi dan konfirmasinya. Kontrak: menerima "
    "dua string dan mengembalikan pesan kesalahan berbahasa Indonesia atau string kosong jika valid. Jika "
    "kedua isian berbeda, hasilnya \"Konfirmasi kata sandi tidak sama\". Jika sama, kata sandi harus minimal "
    "8 karakter, memuat huruf (A-Za-z) dan angka; kalau tidak, hasilnya \"Kata sandi minimal 8 karakter dan "
    "mengandung huruf serta angka\". Dipakai di RegisterPage."
)
body(
    "**Test case.** Setiap test memakai pola Arrange\u2013Act\u2013Assert: siapkan data, panggil fungsi, lalu "
    "periksa hasilnya dengan expect. Total ada 21 test, masing-masing 7 test untuk formatRupiah, "
    "geserTanggal, dan validasiKataSandi, mencakup happy path, edge case, dan input tidak valid. Pengujian "
    "dijalankan dengan Vitest 5.1.2 di Node.js v24.22.1 (environment node) lewat npm test; konfigurasi di "
    "FRONT_END/vitest.config.js dan file test di FRONT_END/src/lib/__tests__/."
)

tabel(
    "Tabel 1", "Test case formatRupiah",
    ["No", "Jenis", "Input", "Hasil yang diharapkan", "Status"],
    [
        ["1", "Happy path", "15000", "Rp 15.000", "Lulus"],
        ["2", "Happy path", "1250000", "Rp 1.250.000", "Lulus"],
        ["3", "Edge case", "0", "Rp 0", "Lulus"],
        ["4", "Edge case", "undefined, null", "Rp 0, Rp 0", "Lulus"],
        ["5", "Edge case", "\"25000\"", "Rp 25.000", "Lulus"],
        ["6", "Edge case", "-5000", "Rp -5.000", "Lulus"],
        ["7", "Invalid input", "\"abc\"", "Rp NaN (tidak melempar error)", "Lulus"],
    ],
    widths=[0.8, 2.5, 3.0, 5.77, 1.9],
    aligns=["center", "left", "left", "left", "center"],
)

tabel(
    "Tabel 2", "Test case geserTanggal",
    ["No", "Jenis", "Input", "Hasil yang diharapkan", "Status"],
    [
        ["1", "Happy path", "(\"2026-12-28\", -6)", "2026-12-22", "Lulus"],
        ["2", "Edge case", "(\"2026-12-28\", 0)", "2026-12-28", "Lulus"],
        ["3", "Edge case", "(\"2026-03-01\", -1)", "2026-02-28", "Lulus"],
        ["4", "Edge case", "(\"2026-12-31\", 1)", "2027-01-01", "Lulus"],
        ["5", "Edge case", "(\"2028-03-01\", -1)", "2028-02-29", "Lulus"],
        ["6", "Edge case", "(\"2026-01-30\", 3)", "2026-02-02", "Lulus"],
        ["7", "Invalid input", "(\"bukan-tanggal\", -1)", "Melempar RangeError", "Lulus"],
    ],
    widths=[0.8, 2.5, 3.95, 4.82, 1.9],
    aligns=["center", "left", "left", "left", "center"],
)

tabel(
    "Tabel 3", "Test case validasiKataSandi",
    ["No", "Jenis", "Input", "Hasil yang diharapkan", "Status"],
    [
        ["1", "Happy path", "(\"Rahasia123\", \"Rahasia123\")", "\"\" (valid)", "Lulus"],
        ["2", "Edge case", "(\"Abcdefg1\", \"Abcdefg1\")", "\"\" (valid)", "Lulus"],
        ["3", "Invalid input", "(\"Rahasia123\", \"Rahasia124\")", "Pesan beda*", "Lulus"],
        ["4", "Edge case", "(\"Abc123\", \"Abc123\")", "Pesan lemah*", "Lulus"],
        ["5", "Invalid input", "(\"RahasiaPanjang\", \"RahasiaPanjang\")", "Pesan lemah*", "Lulus"],
        ["6", "Invalid input", "(\"12345678\", \"12345678\")", "Pesan lemah*", "Lulus"],
        ["7", "Edge case", "(\"\", \"\")", "Pesan lemah*", "Lulus"],
    ],
    widths=[0.8, 2.5, 5.5, 3.3, 1.87],
    aligns=["center", "left", "left", "left", "center"],
)
catatan = doc.add_paragraph(style="Catatan Tabel")
catatan.paragraph_format.space_after = Pt(8)
add_rich(
    catatan,
    "* Pesan beda = \"Konfirmasi kata sandi tidak sama\"; pesan lemah = \"Kata sandi minimal 8 karakter dan "
    "mengandung huruf serta angka\". Case 2 menguji batas tepat 8 karakter.",
    font="Arial", size=9, italic=True,
)

body(
    "**Hasil.** Semua test lulus: 2 file test, 21 test passed, 0 failed. Konsol npm test menampilkan "
    "\"Test Files 2 passed (2)\" dan \"Tests 21 passed (21)\"; tampilan Vitest UI ada pada Gambar 1. Form "
    "register di browser juga tetap menampilkan pesan \"Konfirmasi kata sandi tidak sama\" ketika konfirmasi "
    "tidak cocok.",
    before=2,
)
gambar_tunggal(
    "unit-testing.png",
    "Gambar 1. Output Vitest UI: 21 test lulus (21 passed, 0 gagal) dari 2 file test",
    width_cm=10.5,
    before=4,
)

# ===========================================================================
# SEBELUM OPTIMISASI
# ===========================================================================
heading("Pengujian Performa Sebelum Optimisasi :")
body(
    "Audit memakai Lighthouse 13.9.1 lewat command line, Node.js v24.22.1, dan Chrome 159 mode headless. "
    "Frontend dibangun dengan npm run build lalu halaman disajikan oleh server statis lokal "
    "tools/serve-dist.mjs di http://localhost:4173 dengan kompresi Brotli/gzip, cache immutable untuk aset, "
    "dan fallback SPA agar kondisinya mendekati hosting produksi. Mode mobile memakai pengaturan bawaan "
    "Lighthouse, sedangkan mode desktop memakai --preset=desktop. Setiap mode dijalankan tiga kali dan yang "
    "disimpan adalah run median berdasarkan skor Performance. Fokus audit ada di halaman utama (landing page) "
    "pada rute /; halaman /register saya periksa terpisah sebagai tambahan setelah optimisasi."
)

tabel(
    "Tabel 4", "Hasil Lighthouse halaman utama sebelum optimisasi",
    ["Target", "Perf.", "A11y", "BP", "SEO", "FCP / LCP / TBT / CLS"],
    [
        ["Halaman utama (mobile)", "97", "91", "100", "90", "1,6 s / 2,5 s / 60 ms / 0"],
        ["Halaman utama (desktop)", "100", "91", "100", "90", "0,5 s / 0,7 s / 0 ms / 0"],
    ],
    widths=[4.55, 1.13, 1.2, 0.95, 1.1, 5.04],
    aligns=["left", "center", "center", "center", "center", "center"],
)
catatan = doc.add_paragraph(style="Catatan Tabel")
add_rich(
    catatan,
    "Perf. = Performance, A11y = Accessibility, BP = Best Practices. FCP dan LCP dalam detik, TBT dalam "
    "milidetik, CLS tanpa satuan.",
    font="Arial", size=9, italic=True,
)

body(
    "Skor Performance halaman utama 97 di mobile (tiga run: 97, 96, 97) dan 100 di desktop. Best Practices "
    "sudah 100 sejak awal, sedangkan Accessibility dan SEO masing-masing 91 dan 90 di kedua mode. Empat "
    "rekomendasi utama dari hasil audit:",
    before=4,
)
numbered(
    1,
    "**Perbaiki kontras warna.** Tombol \"Login Sekarang\" memakai teks putih di atas biru #2186FF dengan "
    "rasio 3,54:1, masih di bawah batas 4,5:1 untuk teks normal. Hanya satu elemen yang gagal sehingga "
    "Accessibility tertahan di 91. Teks bantuan abu-abu muda (2,60:1) di halaman login dan register baru "
    "ketahuan saat verifikasi tambahan.",
)
numbered(
    2,
    "**Lengkapi SEO.** index.html belum punya meta description dan judulnya masih terlalu umum, sehingga SEO "
    "tertahan di 90.",
)
numbered(
    3,
    "**Hilangkan render-blocking dari Google Fonts.** Font Plus Jakarta Sans dimuat lewat @import dari "
    "fonts.googleapis.com di baris paling atas index.css. Request CSS pihak ketiga itu memakan 817 ms ditambah "
    "CSS aplikasi 152 ms (estimasi total 960 ms di mobile), dan network-dependency-tree-insight menandai "
    "fonts.googleapis.com serta fonts.gstatic.com sebagai rantai kritis.",
)
numbered(
    4,
    "**Kurangi JavaScript tidak terpakai.** Lighthouse memperkirakan 39 KiB (47,65%) dari bundel utama "
    "index-D8vDlkcu.js (305,42 kB, gzip 97,51 kB) tidak terpakai di landing page. Penyebabnya import "
    "\"./ionicons\" di main.jsx yang mendaftarkan seluruh komponen ikon secara global padahal landing page "
    "tidak memakai ikon. Sebagai temuan tambahan, gambar promo register momo masak.png masih berformat PNG "
    "75,05 KB dan belum punya atribut dimensi.",
    after=6,
)

gambar_pasangan(
    "before/lighthouse-before-mobile.png", "(a) Mobile \u2014 97/91/100/90",
    "before/lighthouse-before-desktop.png", "(b) Desktop \u2014 100/91/100/90",
    "Gambar 2. Laporan Lighthouse halaman utama sebelum optimisasi",
    widths_cm=[6.5, 6.5],
)

# ===========================================================================
# OPTIMISASI PERFORMA
# ===========================================================================
heading("Optimisasi Performa :")
body(
    "Ada lima perubahan yang saya terapkan. Semuanya hanya di frontend (HTML, CSS, JavaScript, dan aset); "
    "desain utama dan fitur aplikasi tetap sama."
)
numbered(
    1,
    "**Self-host font Plus Jakarta Sans dan preload.** Baris @import Google Fonts di src/index.css dihapus. "
    "Dua font variable subset latin (normal 27.348 byte dan italic 29.600 byte) diunduh ke "
    "FRONT_END/public/fonts/ dan didaftarkan dengan @font-face memakai font-display: swap dan unicode-range "
    "latin, lalu font normal ditambahkan <link rel=\"preload\" ... as=\"font\" type=\"font/woff2\" "
    "crossorigin> di index.html. Landing page tidak lagi menghubungi domain Google Fonts; request CSS 817 ms "
    "hilang dan estimasi render-blocking turun dari 960 ms menjadi 150 ms (hanya CSS aplikasi).",
)
numbered(
    2,
    "**Memisahkan kode ikon dari entry utama.** Import \"./ionicons\" dihapus dari src/main.jsx dan "
    "dipindahkan ke DashboardLayout.jsx, LoginPage.jsx, dan RegisterPage.jsx, satu-satunya bagian yang memakai "
    "<ion-icon>. Ukuran entry utama turun dari 305,42 kB (gzip 97,51 kB) menjadi 264,05 kB (gzip 84,23 kB), "
    "sedangkan kode ikon pindah ke chunk bersama 42,22 kB (gzip 13,79 kB) yang baru diunduh di halaman login, "
    "register, dan dashboard. Transfer JavaScript landing page turun dari 83.059 byte menjadi 72.038 byte, "
    "estimasi unused JavaScript turun dari 39 KiB menjadi 34 KiB, dan total berat halaman turun dari 119 KiB "
    "menjadi 108 KiB.",
)
numbered(
    3,
    "**Memperbaiki kontras warna.** Warna biru utama #2186FF diganti #0B63CE dan warna hover #086BDC diganti "
    "#084FA8 di 15 berkas. Rasio teks putih di atas biru tombol naik dari 3,55:1 menjadi 5,69:1 (hover "
    "7,79:1); teks biru di atas latar blue-100 4,66:1 dan di atas blue-50 5,23:1, semuanya memenuhi batas "
    "4,5:1. Teks bantuan text-gray-400 (2,60:1) di LoginPage dan RegisterPage dinaikkan menjadi text-gray-500 "
    "(4,83:1), sehingga elemen yang gagal kontras menjadi nol.",
)
numbered(
    4,
    "**Menambahkan meta description, theme-color, dan judul deskriptif.** index.html kini memuat meta "
    "description tentang fungsi aplikasi, theme-color #0b63ce, dan judul \"Warung UMKM \u2014 Aplikasi "
    "Pengelolaan Warung\" (sebelumnya \"WARUNG UMKM\"). Temuan meta-description hilang dan SEO naik dari 90 "
    "ke 100.",
)
numbered(
    5,
    "**Mengganti gambar PNG dengan WebP.** src/assets/momo masak.png (480\u00d7480, 75,05 KB) diganti "
    "momo masak.webp (480\u00d7480, kualitas 80, 31,80 KB), hemat 43,25 KB atau 57,6%. Import di "
    "RegisterPage.jsx diarahkan ke WebP, lalu RegisterPromo.jsx diberi width=\"480\", height=\"480\", "
    "decoding=\"async\", fetchPriority=\"high\", dan alt \"Ilustrasi Momo memasak\". Sempat saya beri "
    "loading=\"lazy\", tetapi audit tambahan /register menunjukkan gambar itu adalah elemen LCP di desktop "
    "sehingga atribut lazy dihapus dan diganti prioritas tinggi.",
    after=6,
)
body(
    "Setelah perubahan, npm run lint bersih tanpa error maupun warning, npm test tetap 2 file dan 21 test "
    "lulus, dan npm run build berhasil. Saya cek ulang alurnya dengan Playwright pada build produksi: "
    "landing, login, register, dashboard, menu, pesanan (termasuk modal buat pesanan), dan riwayat berjalan "
    "tanpa error konsol; seluruh ikon dan gambar WebP tampil. File yang berubah: FRONT_END/index.html, "
    "src/index.css, src/main.jsx, src/Layouts/DashboardLayout.jsx, src/Pages/LoginPage.jsx, "
    "src/Pages/RegisterPage.jsx, src/Components/Organisms/RegisterPromo.jsx, 15 berkas warna (Button.jsx, "
    "Spinner.jsx, MenuStatCard.jsx, TabPesanan.jsx, AsistenAI.jsx, InsightAI.jsx, MenuCard.jsx, MenuForm.jsx, "
    "PesananForm.jsx, PesananList.jsx, statusPesanan.js, DashboardLayout.jsx, DashboardPage.jsx, "
    "LandingPage.jsx, Riwayat.jsx), package.json, package-lock.json, .gitignore, dan README.md. File baru: "
    "src/lib/validasi.js, dua file test di src/lib/__tests__/, vitest.config.js, dua font WOFF2 di "
    "public/fonts/, src/assets/momo masak.webp, skrip tools/audit.mjs, tools/serve-dist.mjs, "
    "tools/screenshot-report.mjs, serta artefak docs/lighthouse/ dan docs/screenshots/. File "
    "src/assets/momo masak.png dihapus.",
    before=6,
)

# ===========================================================================
# SESUDAH OPTIMISASI
# ===========================================================================
heading("Pengujian Performa Sesudah Optimisasi :")
body(
    "Audit diulang dengan perintah dan pengaturan yang sama supaya hasilnya bisa dibandingkan. Build produksi "
    "disajikan ulang di http://localhost:4173 dan diukur tiga run per mode dengan Lighthouse 13.9.1."
)
tabel(
    "Tabel 5", "Perbandingan Lighthouse halaman utama sebelum dan sesudah optimisasi",
    ["Metrik", "Sebelum (mobile)", "Sesudah (mobile)", "Sebelum (desktop)", "Sesudah (desktop)"],
    [
        ["Performance", "97", "100", "100", "100"],
        ["Accessibility", "91", "100", "91", "100"],
        ["Best Practices", "100", "100", "100", "100"],
        ["SEO", "90", "100", "90", "100"],
        ["FCP", "1,6 s", "0,8 s", "0,5 s", "0,2 s"],
        ["LCP", "2,5 s", "1,8 s", "0,7 s", "0,4 s"],
        ["TBT", "60 ms", "30 ms", "0 ms", "0 ms"],
        ["CLS", "0", "0", "0", "0"],
        ["Speed Index", "1,6 s", "0,9 s", "0,5 s", "0,3 s"],
    ],
    widths=[3.57, 2.6, 2.6, 2.6, 2.6],
    aligns=["left", "center", "center", "center", "center"],
)
body(
    "**Hasil halaman utama.** Semua kategori sekarang 100 di mobile dan desktop. Di mobile, tiga run "
    "Performance menghasilkan 99, 100, dan 100 (median 100), sedangkan di desktop ketiga run 100. FCP mobile "
    "turun 50% dari 1,6 s ke 0,8 s, LCP dari 2,5 s ke 1,8 s, TBT dari 60 ms ke 30 ms, dan Speed Index dari "
    "1,6 s ke 0,9 s; CLS tetap 0. Di desktop FCP turun dari 0,5 s ke 0,2 s, LCP dari 0,7 s ke 0,4 s, dan "
    "Speed Index dari 0,5 s ke 0,3 s, dengan TBT dan CLS tetap di nilai terbaik. Temuan color-contrast dan "
    "meta-description sudah hilang. Pada render-blocking-insight hanya tersisa CSS aplikasi (estimasi 150 ms) "
    "dan unused-javascript turun ke estimasi 34 KiB; keduanya masih muncul sebagai catatan informatif, tetapi "
    "skor kategori sudah 100.",
    before=8,
)
body(
    "**Hasil halaman /register (pemeriksaan tambahan).** Satu run per mode setelah semua perbaikan: desktop "
    "100/100/100/100 (LCP 0,5 s, TBT 30 ms), mobile 94/100/100/100 (LCP 2,4 s, TBT 200 ms; hanya LCP dan TBT "
    "yang belum optimal). Kontras sudah 0 elemen gagal dan gambar WebP 31,80 KB termuat pada ukuran "
    "480\u00d7480. Angka mobile ini belum setara halaman utama karena halaman register lebih berat dan "
    "pengukurannya hanya satu run."
)
gambar_pasangan(
    "after/lighthouse-after-mobile.png", "(a) Mobile \u2014 100/100/100/100",
    "after/lighthouse-after-desktop.png", "(b) Desktop \u2014 100/100/100/100",
    "Gambar 3. Laporan Lighthouse halaman utama sesudah optimisasi",
    widths_cm=[6.5, 6.5],
    table_width=13.97,
)

body(
    "**Tampilan aplikasi.** Gambar 4 dan Gambar 5 menunjukkan halaman utama dan dashboard setelah "
    "optimisasi, diambil dari build produksi dengan backend lokal dan data seed. Screenshot lain (register, "
    "validasi kata sandi, login, menu, pesanan, modal pesanan, riwayat, dan dashboard mobile) tersimpan di "
    "docs/screenshots/after/.",
    before=4,
    keep_next=True,
)
gambar_pasangan(
    "after/app-desktop.png", "(a) LandingPage",
    "after/dashboard-desktop-viewport.png", "(b) Dashboard",
    "Gambar 4. Tampilan aplikasi versi desktop (1440\u00d7900)",
    widths_cm=[6.5, 6.5],
)
gambar_pasangan(
    "after/app-mobile.png", "(a) LandingPage",
    "after/dashboard-mobile.png", "(b) Dashboard",
    "Gambar 5. Tampilan aplikasi versi mobile (390\u00d7844)",
    widths_cm=[4.15, 4.15],
)
gambar_tunggal(
    "after/register-validasi.png",
    "Gambar 6. Form register menampilkan pesan \"Konfirmasi kata sandi tidak sama\" dari validasiKataSandi",
    width_cm=13.5,
    before=8,
)

# ===========================================================================
# KESIMPULAN
# ===========================================================================
heading("Kesimpulan :")
body(
    "Ketiga fungsi berhasil diuji dengan 21 test case dan semuanya lulus. Karena fungsi tetap dipakai "
    "aplikasi, tidak ada perubahan perilaku pada halaman; form register juga tetap menampilkan pesan validasi "
    "yang sama."
)
body(
    "Setelah optimisasi, halaman utama mendapat skor 100/100/100/100 di mobile dan desktop, dengan FCP 0,8 s, "
    "LCP 1,8 s, dan TBT 30 ms di mobile serta FCP 0,2 s, LCP 0,4 s, dan TBT 0 ms di desktop. Halaman /register "
    "juga bersih dari temuan kontras dan SEO. Semua bukti pengujian dan screenshot tersimpan di folder docs/, "
    "laporan Lighthouse lengkap ada di docs/lighthouse/, dan README proyek sudah diperbarui."
)

par = doc.add_paragraph()
par.paragraph_format.space_before = Pt(10)
par.paragraph_format.space_after = Pt(8)
par.paragraph_format.line_spacing = 1.15
par.paragraph_format.keep_with_next = True
r = par.add_run("Link Github :")
style_run(r, name="Calibri", size=12, color="000000")

par = doc.add_paragraph()
par.paragraph_format.space_before = Pt(0)
par.paragraph_format.space_after = Pt(0)
par.paragraph_format.line_spacing = 1.15
r_id = par.part.relate_to(URL_REPO, RT.HYPERLINK, is_external=True)
link_run = par.add_run("Bangbyan/Tugas_Pengweb")
style_run(link_run, name="Calibri", size=12, color=LINK_COLOR, underline=True)
hlink = OxmlElement("w:hyperlink")
hlink.set(qn("r:id"), r_id)
hlink.append(link_run._r)
par._p.append(hlink)

# ---------------------------------------------------------------------------
# Simpan
# ---------------------------------------------------------------------------
doc.core_properties.title = "Tugas 12 - Unit Testing dan Optimasi Frontend Warung UMKM"
doc.core_properties.author = NAMA
doc.core_properties.subject = "Laporan Tugas 12 (BAB 12)"
doc.core_properties.keywords = "unit testing, vitest, lighthouse, optimasi frontend, warung umkm"

doc.save(OUT)
print("DOCX tersimpan:", OUT)
