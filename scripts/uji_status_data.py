#!/usr/bin/env python3
"""Uji kesegaran data: isi_close_terakhir, kolom TglHarga, dan status_data.py.

Kenapa ada: ketiganya menentukan apakah satu run malam di-commit atau
dilewati. Salahnya tidak terlihat di tabel mana pun — run yang seharusnya
dilewati malah mencatat pick lama sebagai pick baru, atau run yang
seharusnya jalan malah berhenti diam-diam. Jadi semuanya diuji terhadap
keadaan buatan yang jawabannya sudah diketahui.

Sengaja tanpa jaringan: yfinance diganti modul tiruan.

Pemakaian:
    python scripts/uji_status_data.py        # dari akar repo

Keluar dengan kode 1 bila ada pemeriksaan yang gagal.
"""

import csv
import json
import os
import subprocess
import sys
import tempfile
import types
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR))
sys.path.insert(0, str(AKAR / "scripts"))

import screener  # noqa: E402
import status_data as sd  # noqa: E402

WIB = timezone(timedelta(hours=7))
gagal = 0


def periksa(nama: str, dapat, harap):
    global gagal
    lulus = dapat == harap
    print(f"  {'ok  ' if lulus else 'GAGAL'} {nama}" + ("" if lulus else f": dapat {dapat!r}, harap {harap!r}"))
    if not lulus:
        gagal += 1


def hist_buatan(tanggal: list[str], close: list[float], volume: list[float]) -> pd.DataFrame:
    idx = pd.DatetimeIndex([pd.Timestamp(t) for t in tanggal]).tz_localize(WIB)
    c = np.array(close, dtype=float)
    return pd.DataFrame({"Open": c, "High": c, "Low": c, "Close": c,
                         "Volume": np.array(volume, dtype=float)}, index=idx)


def epoch(teks: str) -> int:
    return int(datetime.fromisoformat(teks).replace(tzinfo=WIB).timestamp())


print("=== isi_close_terakhir ===")
h = hist_buatan(["2026-12-24", "2026-12-28", "2026-12-29"], [5190, 5174, float("nan")], [300, 280, 0])
meta = {"regularMarketPrice": 5201.5, "regularMarketTime": epoch("2026-12-29T16:00:05"),
        "regularMarketVolume": 310, "regularMarketDayHigh": 5210, "regularMarketDayLow": 5150}
isi = screener.isi_close_terakhir(h, meta)
periksa("Close kosong diisi dari metadata", float(isi["Close"].iloc[-1]), 5201.5)
periksa("Volume 0 diisi dari metadata", float(isi["Volume"].iloc[-1]), 310.0)
periksa("Low diisi", float(isi["Low"].iloc[-1]), 5150.0)
periksa("jumlah bar tetap", len(isi), 3)
periksa("bar sebelumnya tidak berubah", float(isi["Close"].iloc[-2]), 5174.0)
periksa("kondisi_pasar kini per 29 Des",
        screener.kondisi_pasar(pd.concat([hist_buatan(
            [str(date(2026, 9, 1) + timedelta(days=i)) for i in range(60)],
            [5000.0] * 60, [1] * 60), isi])["Close"])["tanggal"], "2026-12-29")

h2 = hist_buatan(["2026-12-24", "2026-12-28"], [5190, 5174], [300, 280])
isi2 = screener.isi_close_terakhir(h2, meta)
periksa("bar yang belum ada ditambahkan", len(isi2), 3)
periksa("... bertanggal 29 Des", isi2.index[-1].date().isoformat(), "2026-12-29")
periksa("... zona waktu indeks dipertahankan", str(isi2.index.tz), str(h2.index.tz))

h3 = hist_buatan(["2026-12-28", "2026-12-29"], [5174, 5190], [280, 300])
periksa("Close yang sudah ada tidak ditimpa",
        float(screener.isi_close_terakhir(h3, meta)["Close"].iloc[-1]), 5190.0)

siang = dict(meta, regularMarketTime=epoch("2026-12-29T11:00:00"))
periksa("harga tengah sesi diabaikan",
        bool(pd.isna(screener.isi_close_terakhir(h, siang)["Close"].iloc[-1])), True)

besok = datetime.now(WIB) + timedelta(days=1)
while besok.weekday() >= 5:
    besok += timedelta(days=1)
belum = dict(meta, regularMarketTime=int(besok.replace(hour=16, minute=0).timestamp()))
periksa("sesi yang belum final diabaikan", len(screener.isi_close_terakhir(h2, belum)), 2)

sabtu = dict(meta, regularMarketTime=epoch("2026-12-26T16:00:00"))
periksa("waktu akhir pekan diabaikan", len(screener.isi_close_terakhir(h2, sabtu)), 2)
periksa("metadata kosong = tidak berubah", len(screener.isi_close_terakhir(h2, None)), 2)
periksa("metadata tanpa harga = tidak berubah",
        len(screener.isi_close_terakhir(h2, {"regularMarketTime": meta["regularMarketTime"]})), 2)

print("\n=== ambil_histori: TglHarga ===")
# 260 bar hari kerja sampai 29 Des; ABCD bar terakhirnya Close kosong tapi
# metadata berisi penutupan, EFGH memang belum diperbarui (berhenti 28 Des).
hari = pd.bdate_range(end="2026-12-29", periods=260)


class TiruanTicker:
    def __init__(self, kode):
        self.kode = kode
        n = len(hari) if kode != "EFGH.JK" else len(hari) - 1
        c = np.linspace(1000, 1200, n)
        v = np.full(n, 1e6)
        if kode == "ABCD.JK":
            c[-1], v[-1] = np.nan, 0
        if kode == "MNOP.JK":      # bar "libur" Yahoo: harga datar, volume 0
            c[-1], v[-1] = c[-2], 0
        if kode == "QRST.JK":      # lonjakan volume 3x di hari terakhir
            v[-1] = 3e6
        self._h = pd.DataFrame({"Open": c, "High": c, "Low": c, "Close": c, "Volume": v},
                               index=hari[:n].tz_localize(WIB))

    def history(self, period="2y"):
        return self._h.copy()

    @property
    def history_metadata(self):
        if self.kode == "ABCD.JK":
            return {"regularMarketPrice": 1210.0, "regularMarketTime": epoch("2026-12-29T16:01:00"),
                    "regularMarketVolume": 2e6}
        return {}


sys.modules["yfinance"] = types.SimpleNamespace(Ticker=TiruanTicker)
df = screener.ambil_histori(["ABCD.JK", "EFGH.JK", "IJKL.JK", "MNOP.JK", "QRST.JK"])
tgl = dict(zip(df["Ticker"], df["TglHarga"]))
periksa("ABCD per 29 Des sesudah Close diisi", tgl.get("ABCD"), "2026-12-29")
periksa("ABCD harga dari metadata", int(df.set_index("Ticker").loc["ABCD", "Harga"]), 1210)
periksa("ABCD VolSpike dari volume metadata", float(df.set_index("Ticker").loc["ABCD", "VolSpike"]) > 1.5, True)
periksa("EFGH tetap per 28 Des", tgl.get("EFGH"), "2026-12-28")
periksa("IJKL per 29 Des", tgl.get("IJKL"), "2026-12-29")
periksa("TglHarga ikut kolom CSV", "TglHarga" in screener.KOLOM_EKSTRA, True)
periksa("bar volume 0 dibuang: MNOP per 28 Des", tgl.get("MNOP"), "2026-12-28")
periksa("... VolSpike MNOP dari bar transaksi terakhir, bukan 0",
        float(df.set_index("Ticker").loc["MNOP", "VolSpike"]), 1.0)
periksa("VolSpike = hari ini / rata-rata 20 hari sebelumnya (3x -> 3,0, bukan 2,73)",
        float(df.set_index("Ticker").loc["QRST", "VolSpike"]), 3.0)
periksa("Vol20 tetap memuat hari ini (likuiditas)",
        float(df.set_index("Ticker").loc["QRST", "Vol20(jt)"]), 1.1)

print("\n=== status_data: sesi final terakhir ===")
f = lambda s: sd.sesi_final_terakhir(datetime.fromisoformat(s).replace(tzinfo=WIB)).isoformat()  # noqa: E731
periksa("Selasa 18:17 -> hari itu", f("2026-12-29T18:17"), "2026-12-29")
periksa("Rabu 01:49 -> Selasa", f("2026-12-30T01:49"), "2026-12-29")
periksa("Rabu 10:00 -> Selasa", f("2026-12-30T10:00"), "2026-12-29")
periksa("Senin 09:00 -> Jumat", f("2026-12-28T09:00"), "2026-12-25")
periksa("Sabtu siang -> Jumat", f("2026-12-26T12:00"), "2026-12-25")
periksa("16:15 tepat sudah final", f("2026-12-29T16:15"), "2026-12-29")

print("\n=== status_data: perlu jalan ===")
jam = datetime.fromisoformat("2026-12-29T20:17").replace(tzinfo=WIB)
periksa("meta lama tanpa tanggalData -> jalan", sd.perlu_jalan({"diperbarui": "x"}, jam)[0], True)
periksa("data kemarin -> jalan", sd.perlu_jalan({"tanggalData": "2026-12-28", "emiten": 400,
                                                 "emitenTertinggal": 2}, jam)[0], True)
periksa("data hari ini lengkap -> dilewati", sd.perlu_jalan({"tanggalData": "2026-12-29", "emiten": 400,
                                                             "emitenTertinggal": 5}, jam)[0], False)
periksa("data hari ini tapi >10% tertinggal -> jalan",
        sd.perlu_jalan({"tanggalData": "2026-12-29", "emiten": 400, "emitenTertinggal": 41}, jam)[0], True)
periksa("lewat tengah malam, data kemarin sudah ada -> dilewati",
        sd.perlu_jalan({"tanggalData": "2026-12-29", "emiten": 400, "emitenTertinggal": 0},
                       datetime.fromisoformat("2026-12-30T03:00").replace(tzinfo=WIB))[0], False)

print("\n=== status_data: data baru ===")
r = {"tanggalData": "2026-12-29", "emiten": 400, "emitenTertinggal": 10}
periksa("tanggal lebih baru -> baru", sd.data_baru({"tanggalData": "2026-12-28"}, r)[0], True)
periksa("tanggal sama, sama lengkap -> tidak", sd.data_baru({"tanggalData": "2026-12-29",
                                                             "emitenTertinggal": 10}, r)[0], False)
periksa("tanggal sama, lebih lengkap -> baru", sd.data_baru({"tanggalData": "2026-12-29",
                                                             "emitenTertinggal": 90}, r)[0], True)
periksa("tanggal lebih lama -> tidak", sd.data_baru({"tanggalData": "2026-12-30"}, r)[0], False)
periksa("meta lama tanpa tanggal -> baru", sd.data_baru({}, r)[0], True)
periksa("semua.csv tanpa TglHarga -> baru", sd.data_baru({"tanggalData": "2026-12-29"}, None)[0], True)

print("\n=== status_data: CLI ===")
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    semua = d / "semua.csv"
    with semua.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Ticker", "Harga", "TglHarga"])
        for i in range(20):
            w.writerow([f"S{i:02d}", 100, "2026-12-29" if i < 18 else "2026-12-23"])
    ring = sd.ringkas_semua(semua)
    periksa("modus TglHarga", ring["tanggalData"], "2026-12-29")
    periksa("jumlah tertinggal", ring["emitenTertinggal"], 2)

    meta_p = d / "meta.json"
    meta_p.write_text(json.dumps({"diperbarui": "2026-12-28T21:30:19Z", "tanggalData": "2026-12-29",
                                  "emiten": 20, "emitenTertinggal": 2}))
    keluar = d / "out"

    def cli(*argumen):
        keluar.write_text("")
        env = dict(os.environ, GITHUB_OUTPUT=str(keluar))
        subprocess.run([sys.executable, str(AKAR / "scripts/status_data.py"), *argumen],
                       check=True, capture_output=True, env=env)
        return keluar.read_text().strip()

    periksa("banding: data sama -> baru=false", cli("banding", "--meta", str(meta_p), "--semua", str(semua)),
            "baru=false")
    periksa("banding --paksa -> baru=true",
            cli("banding", "--meta", str(meta_p), "--semua", str(semua), "--paksa"), "baru=true")
    cli("tulis-meta", "--meta", str(meta_p), "--semua", str(semua))
    m = json.loads(meta_p.read_text())
    periksa("tulis-meta: tanggalData", m.get("tanggalData"), "2026-12-29")
    periksa("tulis-meta: emitenTertinggal", m.get("emitenTertinggal"), 2)
    periksa("tulis-meta: diperbarui ada", bool(m.get("diperbarui")), True)
    periksa("perlu: tulis output lanjut", cli("perlu", "--meta", str(meta_p)).startswith("lanjut="), True)

print("\n" + ("Semua pemeriksaan lolos." if not gagal else f"{gagal} pemeriksaan GAGAL."))
sys.exit(1 if gagal else 0)
