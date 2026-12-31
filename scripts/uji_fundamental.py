#!/usr/bin/env python3
"""Uji pengambilan lapkeu yang tertinggal di perbarui_fundamental.py.

Kenapa ada: per 30 Des 2026, 176 dari 402 emiten di data/fundamental.csv
masih memakai laporan Juni padahal batas kuartal III sudah lewat dua bulan.
Penyebabnya jadwal, bukan galat: workflow hanya jalan sekali per musim
(5 Nov), sebelum Yahoo memasukkan laporan sebagian emiten. Perbaikannya run
mingguan dengan --hanya-tertinggal. Yang diuji di sini:

- periode_wajib(): laporan mana yang mestinya sudah ada pada suatu tanggal;
- --hanya-tertinggal hanya menyentuh emiten yang periodenya lebih tua;
- baris cache tidak pernah mundur ke periode yang lebih tua;
- baris yang isinya tidak berubah mempertahankan stempel Diperbarui-nya.

Sengaja tanpa jaringan: yfinance diganti modul tiruan.

Pemakaian:
    python scripts/uji_fundamental.py        # dari akar repo

Keluar dengan kode 1 bila ada pemeriksaan yang gagal.
"""

import sys
import types
from datetime import date
from pathlib import Path

import pandas as pd

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR))
sys.path.insert(0, str(AKAR / "scripts"))

import perbarui_fundamental as pf  # noqa: E402

gagal = 0


def periksa(nama: str, dapat, harap):
    global gagal
    lulus = dapat == harap
    print(f"  {'ok  ' if lulus else 'GAGAL'} {nama}" + ("" if lulus else f": dapat {dapat!r}, harap {harap!r}"))
    if not lulus:
        gagal += 1


# --- periode_wajib ---------------------------------------------------------
print("periode_wajib")
for hari, harap in [
    ("2026-12-30", "2026-09-30"),   # kuartal III, batas 31 Okt sudah lewat
    ("2026-10-31", "2026-06-30"),   # tepat di hari batas: belum lewat
    ("2026-11-01", "2026-09-30"),
    ("2027-01-15", "2026-09-30"),   # tahunan baru wajib sesudah 31 Maret
    ("2027-03-31", "2026-09-30"),
    ("2027-04-01", "2026-12-31"),
    ("2027-05-01", "2027-03-31"),
    ("2026-07-31", "2026-03-31"),
    ("2026-08-01", "2026-06-30"),
]:
    periksa(f"per {hari}", pf.periode_wajib(date.fromisoformat(hari)).isoformat(), harap)


# --- yfinance tiruan ---------------------------------------------------------
def laporan(periode_terbaru: str, laba: float = 100.0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Laba rugi dan neraca kuartalan buatan: lima kuartal berurutan."""
    akhir = pd.Timestamp(periode_terbaru)
    kolom = [akhir - pd.offsets.QuarterEnd(i) for i in range(5)]
    q = pd.DataFrame({k: [1000.0, laba] for k in kolom},
                     index=["Total Revenue", "Net Income Common Stockholders"])
    b = pd.DataFrame({k: [5000.0, 10.0] for k in kolom},
                     index=["Common Stock Equity", "Ordinary Shares Number"])
    return q, b


YAHOO: dict[str, tuple[pd.DataFrame, pd.DataFrame]] = {}
DIPANGGIL: list[str] = []


class TickerTiruan:
    def __init__(self, tkr: str):
        DIPANGGIL.append(tkr)
        q, b = YAHOO[tkr]
        self.info = {"shortName": tkr, "financialCurrency": "IDR"}
        self.quarterly_financials = q
        self.quarterly_balance_sheet = b
        self.quarterly_cashflow = pd.DataFrame()
        self.financials = pd.DataFrame()
        self.balance_sheet = pd.DataFrame()
        self.cashflow = pd.DataFrame()


sys.modules["yfinance"] = types.SimpleNamespace(Ticker=TickerTiruan)


def baris_cache(kode: str, periode: str, diperbarui: str = "2026-11-05") -> dict:
    q, b = laporan(periode)
    d = pf.hitung_fundamental(f"{kode}.JK", {"shortName": f"{kode}.JK", "financialCurrency": "IDR"},
                              q, b, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame())
    d["Diperbarui"] = diperbarui
    return d


# Cache lama: AAAA sudah kuartal III, BBBB dan CCCC masih Juni, DDDD baru
# masuk universe (belum ada di cache).
cache = pd.DataFrame([baris_cache("AAAA", "2026-09-30"),
                      baris_cache("BBBB", "2026-06-30"),
                      baris_cache("CCCC", "2026-06-30")],
                     columns=pf.KOLOM_FUNDAMENTAL)
# Bolak-balik lewat CSV, persis seperti run sungguhan membaca cache.
tmp = AKAR / "scripts" / "__pycache__"
tmp.mkdir(exist_ok=True)
jalur = tmp / "uji_fundamental_cache.csv"
cache.to_csv(jalur, index=False)
cache = pd.read_csv(jalur)
jalur.unlink()

YAHOO.update({
    "AAAA.JK": laporan("2026-09-30"),
    "BBBB.JK": laporan("2026-09-30", laba=120.0),   # Yahoo sudah punya Q3
    "CCCC.JK": laporan("2026-06-30"),               # Yahoo masih Juni
    "DDDD.JK": laporan("2026-09-30"),
})
hari = date(2026, 12, 30)
tickers = ["AAAA.JK", "BBBB.JK", "CCCC.JK", "DDDD.JK"]

print("hitung_tertinggal")
periksa("cache lama: 2 tertinggal", pf.hitung_tertinggal(cache, hari), 2)

print("--hanya-tertinggal")
DIPANGGIL.clear()
hasil = pf.ambil_fundamental(tickers, cache, 0, hanya_tertinggal=True, hari_ini=hari)
per = hasil.set_index("Ticker")
periksa("yang mutakhir tidak ditarik", DIPANGGIL, ["BBBB.JK", "CCCC.JK", "DDDD.JK"])
periksa("BBBB naik ke kuartal III", per.loc["BBBB", "Periode"], "2026-09-30")
periksa("BBBB stempelnya hari ini", per.loc["BBBB", "Diperbarui"], date.today().isoformat())
periksa("CCCC tetap Juni", per.loc["CCCC", "Periode"], "2026-06-30")
periksa("CCCC tidak berubah: stempel lama", per.loc["CCCC", "Diperbarui"], "2026-11-05")
periksa("emiten baru ikut", per.loc["DDDD", "Periode"], "2026-09-30")
periksa("AAAA tetap ada", per.loc["AAAA", "Periode"], "2026-09-30")
periksa("sisa tertinggal: 1", pf.hitung_tertinggal(hasil, hari), 1)
periksa("urutan dan jumlah baris", list(per.index), ["AAAA", "BBBB", "CCCC", "DDDD"])

print("tanpa --hanya-tertinggal")
DIPANGGIL.clear()
pf.ambil_fundamental(tickers, cache, 0, hari_ini=hari)
periksa("semua ditarik", DIPANGGIL, tickers)

print("tidak pernah mundur")
YAHOO["AAAA.JK"] = laporan("2026-06-30", laba=50.0)   # kuartal III hilang di Yahoo
hasil = pf.ambil_fundamental(["AAAA.JK"], cache, 0, hari_ini=hari).set_index("Ticker")
periksa("AAAA tetap kuartal III", hasil.loc["AAAA", "Periode"], "2026-09-30")
periksa("AAAA labanya yang lama", hasil.loc["AAAA", "LabaBersih"], cache.set_index("Ticker").loc["AAAA", "LabaBersih"])

print("_sama_isi")
a = baris_cache("EEEE", "2026-09-30")
periksa("beda stempel saja = sama", pf._sama_isi(a, {**a, "Diperbarui": "2020-01-01"}), True)
periksa("None vs NaN = sama", pf._sama_isi({**a, "DPS": None}, {**a, "DPS": float("nan")}), True)
periksa("laba beda = tidak sama", pf._sama_isi(a, {**a, "LabaBersih": a["LabaBersih"] + 1}), False)
periksa("kosong vs isi = tidak sama", pf._sama_isi({**a, "DER": None}, {**a, "DER": 0.5}), False)

print()
if gagal:
    print(f"{gagal} pemeriksaan GAGAL")
    sys.exit(1)
print("Semua pemeriksaan lulus.")
