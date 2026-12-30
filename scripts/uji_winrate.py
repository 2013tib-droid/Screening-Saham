#!/usr/bin/env python3
"""Uji simulasi uji_winrate.py dengan harga buatan.

Kenapa ada: hasil uji winrate berupa satu angka persen yang tidak bisa
dicocokkan dengan apa pun. Kalau tanggal belinya bergeser satu hari, atau
biaya jual lupa dipotong, angkanya tetap tampak masuk akal — cuma salah.
Jadi matematikanya diuji terhadap harga yang sudah diketahui jawabannya,
bukan terhadap data pasar.

Harganya sengaja dibuat sendiri, bukan ditarik dari Yahoo: uji yang butuh
jaringan akan gagal karena alasan yang tidak ada hubungannya dengan kodenya,
dan uji yang hasilnya berubah tiap hari tidak bisa memvonis apa-apa.

Pemakaian:
    python scripts/uji_winrate.py        # dari akar repo

Keluar dengan kode 1 bila ada pemeriksaan yang gagal, jadi bisa dipakai di CI.
"""

import json
import subprocess
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from uji_winrate import (  # noqa: E402
    KODE_IHSG, LEMBAR_PER_LOT, MIN_EMITEN_PEMBANDING, WIB, pembanding,
    per_emiten, ringkas, selaraskan_kalender, simulasi, tambah_pembanding,
    tanggal_beli,
)

gagal = 0


def periksa(nama: str, dapat, harap):
    global gagal
    if dapat == harap or (isinstance(harap, float) and isinstance(dapat, (int, float))
                          and abs(dapat - harap) < 1e-6):
        print(f"  ok   {nama}")
    else:
        gagal += 1
        print(f"  GAGAL {nama}: dapat {dapat!r}, seharusnya {harap!r}")


def bar(kode: str, mulai: date, closes: list[float], opens: list[float] | None = None):
    """Deret bar harian berturut-turut, satu bar per hari (tanpa akhir pekan).

    Akhir pekan sengaja diabaikan: yang diuji adalah hitungan "hari bursa
    ke-N", dan simulasinya menghitung itu dari urutan bar yang ada, bukan dari
    kalender. Deret rapat justru membuat pergeseran satu bar langsung
    kelihatan.
    """
    opens = opens if opens is not None else closes
    return pd.DataFrame([
        {"Ticker": kode, "Tanggal": (mulai + timedelta(days=i)).isoformat(),
         "Open": o, "High": max(o, c), "Low": min(o, c), "Close": c}
        for i, (o, c) in enumerate(zip(opens, closes))
    ])


print("== Tanggal beli: sesi pertama yang dibuka SESUDAH screening ==")
b = bar("AAAA", date(2026, 3, 2), [100, 101, 102, 103])
# Run malam 18:00 WIB tanggal 2 Maret: sesi 2 Maret sudah tutup, jadi bar
# pertama yang bisa dipakai adalah 3 Maret.
periksa("run malam -> bar besoknya",
        tanggal_beli(b, datetime(2026, 3, 2, 18, 0, tzinfo=WIB)), 1)
# Run pagi 08:00 WIB tanggal 3 Maret: sesi hari itu belum buka, jadi bar
# 3 Maret masih terbeli.
periksa("run pagi -> bar hari itu juga",
        tanggal_beli(b, datetime(2026, 3, 3, 8, 0, tzinfo=WIB)), 1)
# Run 09:30 WIB: sesi sudah telanjur dibuka, harga pembukaannya lewat.
periksa("run saat sesi berjalan -> bar berikutnya",
        tanggal_beli(b, datetime(2026, 3, 3, 9, 30, tzinfo=WIB)), 2)
periksa("cap waktu UTC dikonversi ke WIB",
        tanggal_beli(b, datetime(2026, 3, 2, 11, 0, tzinfo=timezone.utc)), 1)
periksa("screening sesudah bar terakhir -> tidak ada yang bisa dibeli",
        tanggal_beli(b, datetime(2026, 4, 1, 18, 0, tzinfo=WIB)), None)


def riwayat_satu(kode: str, waktu: str) -> pd.DataFrame:
    return pd.DataFrame([{"Tanggal": waktu[:10], "Waktu": waktu, "Ticker": kode,
                          "Nama": kode, "Status": "BUY", "Skor": 70,
                          "HargaScreening": 100}])


print("\n== Pembulatan lot dan modal ==")
# Harga beli 1.000 -> satu lot 100.000 -> 100 lot pas dari modal 10 juta.
harga = per_emiten(bar("BBBB", date(2026, 3, 2), [1000, 1000, 1000]))
p = simulasi(riwayat_satu("BBBB", "2026-03-02T11:00:00Z"), harga,
             modal=10_000_000, hari=1, fee_beli=0.15, fee_jual=0.25)
periksa("lot penuh", int(p["Lot"].iloc[0]), 100)
periksa("lembar", int(p["Lembar"].iloc[0]), 100 * LEMBAR_PER_LOT)
periksa("modal termasuk fee beli", int(p["Modal"].iloc[0]), round(10_000_000 * 1.0015))

# Harga 3.120: satu lot 312.000, modal 10 juta cuma cukup 32 lot (9.984.000).
# Sisanya menganggur — dibulatkan ke bawah, bukan ke atas.
harga = per_emiten(bar("CCCC", date(2026, 3, 2), [3120, 3120, 3120]))
p = simulasi(riwayat_satu("CCCC", "2026-03-02T11:00:00Z"), harga,
             modal=10_000_000, hari=1, fee_beli=0, fee_jual=0)
periksa("lot dibulatkan ke bawah", int(p["Lot"].iloc[0]), 32)
periksa("sisa modal tidak dipakai", int(p["Modal"].iloc[0]), 9_984_000)

# Satu lot lebih mahal daripada modal: posisinya tidak ada, bukan dipaksakan.
harga = per_emiten(bar("DDDD", date(2026, 3, 2), [150_000, 150_000, 150_000]))
p = simulasi(riwayat_satu("DDDD", "2026-03-02T11:00:00Z"), harga,
             modal=10_000_000, hari=1, fee_beli=0, fee_jual=0)
periksa("harga di atas modal satu lot -> dilewati", len(p), 0)


# Harga nol lolos dari dropna: nilainya ada, cuma tidak masuk akal.
harga = per_emiten(bar("EEE0", date(2026, 3, 2), [0, 0, 0]))
p = simulasi(riwayat_satu("EEE0", "2026-03-02T11:00:00Z"), harga,
             modal=10_000_000, hari=1, fee_beli=0, fee_jual=0)
periksa("harga beli nol -> dilewati, tidak membagi nol", len(p), 0)


print("\n== Laba dihitung dari pembukaan, sesudah dua biaya ==")
# Beli di pembukaan 1.000, tutup hari beli 1.000, besoknya 1.100 (+10%).
harga = per_emiten(bar("EEEE", date(2026, 3, 2), [1000, 1000, 1100],
                       opens=[1000, 1000, 1050]))
p = simulasi(riwayat_satu("EEEE", "2026-03-02T11:00:00Z"), harga,
             modal=10_000_000, hari=1, fee_beli=0.15, fee_jual=0.25)
periksa("beli di pembukaan, bukan penutupan", float(p["HargaBeli"].iloc[0]), 1000.0)
periksa("tanggal beli", p["TanggalBeli"].iloc[0], "2026-03-03")
# Hari0 = harga rata, jadi yang tersisa persis kedua biaya:
# (1 - 0,0025) / 1,0015 - 1 = -0,3993%
periksa("hari beli rata harga -> rugi sebesar biaya", float(p["Hari0%"].iloc[0]), -0.4)
# Hari1 = +10% harga: 1,1 * (1 - 0,0025) / 1,0015 - 1 = +9,5606%
periksa("hari berikutnya +10% harga", float(p["Hari1%"].iloc[0]), 9.56)
periksa("Laba% = hari terakhir yang ada datanya", float(p["Laba%"].iloc[0]), 9.56)
periksa("HariKe", int(p["HariKe"].iloc[0]), 1)
periksa("jendela tuntas", p["Selesai"].iloc[0], "Ya")


print("\n== Jendela yang belum tuntas ==")
# Jendela diminta 5 hari, harga cuma tersedia 3 bar sesudah beli.
harga = per_emiten(bar("FFFF", date(2026, 3, 2), [100, 100, 110, 120]))
p = simulasi(riwayat_satu("FFFF", "2026-03-02T11:00:00Z"), harga,
             modal=10_000_000, hari=5, fee_beli=0, fee_jual=0)
periksa("hari yang sudah ada terisi", float(p["Hari2%"].iloc[0]), 20.0)
periksa("hari yang belum sampai dibiarkan kosong", pd.isna(p["Hari3%"].iloc[0]), True)
periksa("posisi berjalan ditandai belum selesai", p["Selesai"].iloc[0], "Tidak")
periksa("HariKe berhenti di data terakhir", int(p["HariKe"].iloc[0]), 2)


print("\n== Puncak dan jatuh terdalam ==")
# Naik dulu ke +30%, lalu balik ke -10%. Laba akhir -10%, tapi pernah +30%.
harga = per_emiten(bar("GGGG", date(2026, 3, 2), [100, 100, 130, 90]))
p = simulasi(riwayat_satu("GGGG", "2026-03-02T11:00:00Z"), harga,
             modal=10_000_000, hari=2, fee_beli=0, fee_jual=0)
periksa("Puncak%", float(p["Puncak%"].iloc[0]), 30.0)
periksa("Jatuh%", float(p["Jatuh%"].iloc[0]), -10.0)
periksa("Laba% tetap nilai akhir", float(p["Laba%"].iloc[0]), -10.0)


print("\n== Ringkasan per hari ke-N ==")
# Tiga posisi: satu menang, satu rugi, satu jendelanya cuma sampai hari 1.
riwayat = pd.concat([riwayat_satu("HHHH", "2026-03-02T11:00:00Z"),
                     riwayat_satu("IIII", "2026-03-02T11:00:00Z"),
                     riwayat_satu("JJJJ", "2026-03-02T11:00:00Z")], ignore_index=True)
harga = per_emiten(pd.concat([
    bar("HHHH", date(2026, 3, 2), [100, 100, 110, 120]),   # +10%, +20%
    bar("IIII", date(2026, 3, 2), [100, 100, 90, 80]),     # -10%, -20%
    bar("JJJJ", date(2026, 3, 2), [100, 100, 105]),        # +5%, lalu habis
], ignore_index=True))
p = simulasi(riwayat, harga, modal=10_000_000, hari=2, fee_beli=0, fee_jual=0)
r = ringkas(p, hari=2).set_index("Hari")
periksa("hari 1: tiga posisi terhitung", int(r.loc[1, "Posisi"]), 3)
periksa("hari 1: dua menang dari tiga", float(r.loc[1, "Winrate%"]), 66.7)
periksa("hari 1: rata-rata (10-10+5)/3", float(r.loc[1, "RataLaba%"]), 1.67)
periksa("hari 1: median", float(r.loc[1, "MedianLaba%"]), 5.0)
# Posisi JJJJ tidak punya hari ke-2, jadi tidak boleh ikut menghitung.
periksa("hari 2: hanya posisi yang sampai situ", int(r.loc[2, "Posisi"]), 2)
periksa("hari 2: winrate dari dua posisi", float(r.loc[2, "Winrate%"]), 50.0)
periksa("hari 2: total rupiah 20% - 20% dari 10 juta", int(r.loc[2, "TotalLabaRp"]), 0)
periksa("hari 2: terbaik", float(r.loc[2, "Terbaik%"]), 20.0)
periksa("hari 2: terburuk", float(r.loc[2, "Terburuk%"]), -20.0)


print("\n== Emiten tanpa data harga ==")
p = simulasi(riwayat_satu("ZZZZ", "2026-03-02T11:00:00Z"),
             per_emiten(bar("AAAA", date(2026, 3, 2), [100, 100])),
             modal=10_000_000, hari=1, fee_beli=0, fee_jual=0)
periksa("dilewati, tidak meledak", len(p), 0)


print("\n== Pick ulang: saham yang masih dipegang tidak dibeli lagi ==")
# Satu saham, dipilih di bar 0, 2, 5, dan 6 dengan jendela 5 hari. Posisi
# pertama dibeli bar 1 dan dijual di penutupan bar 6. Pick bar 2 (beli bar 3)
# dan bar 5 (beli bar 6 — hari terakhir masa pegang) masih jatuh di dalamnya;
# pick bar 6 (beli bar 7) sudah di luarnya dan membuka posisi baru.
harga = per_emiten(bar("KKKK", date(2026, 3, 2), [100] * 14))
riwayat = pd.concat([riwayat_satu("KKKK", f"2026-03-0{d}T11:00:00Z")
                     for d in (2, 4, 7, 8)], ignore_index=True)
p = simulasi(riwayat, harga, modal=10_000_000, hari=5, fee_beli=0, fee_jual=0)
periksa("pick pertama posisi baru", p["Ulang"].tolist()[0], "Tidak")
periksa("pick di tengah masa pegang = ulang", p["Ulang"].tolist()[1], "Ya")
periksa("beli tepat di hari jual posisi lama = masih ulang", p["Ulang"].tolist()[2], "Ya")
periksa("sesudah masa pegang lewat = posisi baru", p["Ulang"].tolist()[3], "Tidak")
r = ringkas(p, hari=5).set_index("Hari")
periksa("ringkas tidak menghitung pick ulang", int(r.loc[0, "Posisi"]), 2)


print("\n== Kalender bursa: bar libur dan bar yang belum final ==")
# Deret rapat 25 hari untuk IHSG dan 20 emiten. Hari ke-5 dibolongkan dari
# IHSG; di hari itu emiten A00 dan A01 punya bar libur (volume 0), sisanya
# tidak punya bar sama sekali -> harus dibuang.
tgl = [(date(2026, 3, 2) + timedelta(days=i)).isoformat() for i in range(25)]


def deret(kode, closes, volume=1e7, opens=None, tanggal=None):
    tanggal = tanggal or tgl[:len(closes)]
    opens = opens or closes
    vol = volume if isinstance(volume, list) else [volume] * len(closes)
    return pd.DataFrame({"Ticker": kode, "Tanggal": tanggal, "Open": opens, "High": closes,
                         "Low": closes, "Close": closes, "Volume": vol})


libur = tgl[5]
bars = {KODE_IHSG: deret(KODE_IHSG, [100] * 24, tanggal=[t for t in tgl if t != libur])}
for i in range(20):
    b = deret(f"A{i:02d}", [100] * 25)
    if i >= 2:
        b = b[b["Tanggal"] != libur]
    else:
        b.loc[b["Tanggal"] == libur, "Volume"] = 0
    bars[f"A{i:02d}"] = b.reset_index(drop=True)
s = selaraskan_kalender(bars, sekarang=datetime(2026, 4, 1, 18, 0, tzinfo=WIB))
periksa("bar libur ber-volume 0 dibuang", libur in set(s["A00"]["Tanggal"]), False)
periksa("bar hari bursa biasa tetap", len(s["A00"]), 24)
# Kebalikannya: yang bolong bar IHSG, tapi seluruh emiten bertransaksi.
bars_ok = {k: (v if k == KODE_IHSG else deret(k, [100] * 25)) for k, v in bars.items()}
s = selaraskan_kalender(bars_ok, sekarang=datetime(2026, 4, 1, 18, 0, tzinfo=WIB))
periksa("bar IHSG bolong tapi emiten ramai -> hari bursa tetap diakui",
        libur in set(s["A00"]["Tanggal"]), True)
# Run jam 11:00 di tanggal bar terakhir: bar itu masih berjalan.
s = selaraskan_kalender(bars_ok, sekarang=datetime.fromisoformat(tgl[24] + "T11:00:00+07:00"))
periksa("bar hari ini dibuang selama sesi belum final", tgl[24] in set(s["A00"]["Tanggal"]), False)
s = selaraskan_kalender(bars_ok, sekarang=datetime.fromisoformat(tgl[24] + "T18:00:00+07:00"))
periksa("sesudah 16:15 bar hari ini dipakai", tgl[24] in set(s["A00"]["Tanggal"]), True)


print("\n== Pembanding: IHSG dan saham acak ==")
# 60 hari: IHSG naik 1 poin sehari (jadi di atas MA50), lalu beli di bar 58
# pada harga 158 dan tahan satu hari sampai 159. Tiga puluh emiten likuid
# datar di 1000 lalu bergerak L_i = i% di bar 59 (rata-rata 14,5%). Satu
# emiten tidur (+400%) dan satu yang disuspensi di hari beli tidak boleh ikut.
tgl = [(date(2026, 1, 1) + timedelta(days=i)).isoformat() for i in range(60)]
k = 58
bars = {KODE_IHSG: deret(KODE_IHSG, [100.0 + i for i in range(60)])}
for i in range(MIN_EMITEN_PEMBANDING):
    bars[f"L{i:02d}"] = deret(f"L{i:02d}", [1000.0] * 59 + [1000.0 * (1 + i / 100)])
bars["TIDUR"] = deret("TIDUR", [1000.0] * 59 + [5000.0], volume=1e3)
suspen = deret("SUSP", [1000.0] * 59 + [9000.0])
bars["SUSP"] = suspen[suspen["Tanggal"] != tgl[k]].reset_index(drop=True)
universe = set(bars) - {KODE_IHSG}

b = pembanding([tgl[k]], bars, universe, hari=1, fee_beli=0, fee_jual=0).iloc[0]
periksa("IHSG hari ke-1: 159/158 - 1", b["IHSG1%"], round((159 / 158 - 1) * 100, 2))
periksa("IHSG di atas MA50 pada malam screening", b["IHSGdiAtasMA50"], "Ya")
periksa("emiten tidur & yang disuspensi tidak ikut", int(b["AcakJumlah"]), MIN_EMITEN_PEMBANDING)
periksa("saham acak = rata-rata emiten likuid", b["Acak1%"], 14.5)
periksa("hari ke-0 saham acak rata", b["Acak0%"], 0.0)

b = pembanding([tgl[k]], bars, universe, hari=1, fee_beli=0.15, fee_jual=0.25).iloc[0]
periksa("biaya ikut dikenakan ke pembanding",
        b["Acak0%"], round(((1 - 0.0025) / 1.0015 - 1) * 100, 2))

sedikit = {f"L{i:02d}" for i in range(MIN_EMITEN_PEMBANDING - 1)}
b = pembanding([tgl[k]], bars, sedikit, hari=1, fee_beli=0, fee_jual=0).iloc[0]
periksa("emiten likuid terlalu sedikit -> saham acak dikosongkan", pd.isna(b["Acak1%"]), True)
periksa("... tapi IHSG tetap terisi", pd.isna(b["IHSG1%"]), False)

b = pembanding(["2026-12-31"], bars, universe, hari=1, fee_beli=0, fee_jual=0).iloc[0]
periksa("tanggal beli di luar kalender -> kosong, tidak meledak", pd.isna(b["IHSG0%"]), True)

print("\n== Selisih terhadap saham acak ==")
banding = pembanding([tgl[k]], bars, universe, hari=1, fee_beli=0, fee_jual=0)
posisi = pd.DataFrame({
    "Ticker": ["X", "Y"], "TanggalBeli": [tgl[k]] * 2, "HariKe": [1, 1],
    "Laba%": [20.0, 10.0], "Hari0%": [0.0, 0.0], "Hari1%": [20.0, 10.0],
    "Modal": [10_000_000] * 2, "Ulang": ["Tidak", "Tidak"],
})
p = tambah_pembanding(posisi, banding)
periksa("Selisih% posisi = Laba% - Acak%", float(p["Selisih%"].iloc[0]), 5.5)
r = ringkas(p, hari=1, banding=banding).set_index("Hari")
periksa("ringkas: rata-rata saham acak", float(r.loc[1, "RataAcak%"]), 14.5)
periksa("ringkas: selisih rata-rata (5,5 - 4,5)/2", float(r.loc[1, "Selisih%"]), 0.5)
periksa("ringkas: satu dari dua mengalahkan saham acak", float(r.loc[1, "MenangVsAcak%"]), 50.0)
periksa("tanpa pembanding kolomnya kosong, bukan error",
        pd.isna(ringkas(p, hari=1).set_index("Hari").loc[1, "Selisih%"]), True)


print("\n== --daftar tren: aturan sama, berkas terpisah ==")
# Satu repo tiruan di direktori sementara: swing.csv dan tren.csv memuat pick
# yang SAMA. Kalau aturan simulasinya benar-benar sama, kedua winrate.csv
# harus identik baris per baris; dan menjalankan --daftar tren tidak boleh
# menyentuh satu pun berkas milik swing.
AKAR = Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    (d / "hasil").mkdir()
    tgl = [(date(2026, 1, 1) + timedelta(days=i)).isoformat() for i in range(80)]
    harga = [deret(KODE_IHSG, [100.0 + i for i in range(80)], tanggal=tgl)]
    for i in range(MIN_EMITEN_PEMBANDING + 2):
        harga.append(deret(f"L{i:02d}", [1000.0 + i * (j % 7) for j in range(80)], tanggal=tgl))
    pd.concat(harga, ignore_index=True).to_csv(d / "harga.csv", index=False)
    pick = pd.DataFrame({"Ticker": ["L03", "L07"], "Nama": ["Tiga", "Tujuh"],
                         "Status": ["BUY", "BUY"], "Skor": [60, 70], "Harga": [1000, 1000]})
    pick.to_csv(d / "hasil/swing.csv", index=False)
    pick.to_csv(d / "hasil/tren.csv", index=False)
    pd.DataFrame({"Ticker": [f"L{i:02d}" for i in range(MIN_EMITEN_PEMBANDING + 2)]}) \
        .to_csv(d / "hasil/semua.csv", index=False)
    (d / "hasil/meta.json").write_text(json.dumps({"diperbarui": tgl[60] + "T11:00:00Z"}))

    def jalan(*arg):
        return subprocess.run([sys.executable, str(AKAR / "uji_winrate.py"),
                               "--harga-csv", "harga.csv", *arg],
                              cwd=d, capture_output=True, text=True)

    r = jalan("--daftar", "tren")
    periksa("run --daftar tren berhasil", r.returncode, 0)
    ada = {p.name for p in (d / "hasil").iterdir()}
    periksa("arsip tren terpisah", "riwayat_tren.csv" in ada, True)
    periksa("keluaran tren terpisah",
            {"winrate_tren.csv", "winrate_tren_ringkas.csv", "winrate_tren_pembanding.csv",
             "winrate_tren_meta.json"} <= ada, True)
    periksa("berkas swing tidak tersentuh",
            ada & {"riwayat_swing.csv", "winrate.csv", "winrate_ringkas.csv",
                   "winrate_pembanding.csv", "winrate_meta.json"}, set())
    meta = json.loads((d / "hasil/winrate_tren_meta.json").read_text())
    periksa("meta mencatat nama daftar", meta.get("daftar"), "tren")

    r = jalan()
    periksa("run swing (bawaan) berhasil", r.returncode, 0)
    sw = pd.read_csv(d / "hasil/winrate.csv")
    tr = pd.read_csv(d / "hasil/winrate_tren.csv")
    periksa("pick sama -> hasil simulasi identik", sw.equals(tr), True)
    periksa("ringkasan identik", pd.read_csv(d / "hasil/winrate_ringkas.csv")
            .equals(pd.read_csv(d / "hasil/winrate_tren_ringkas.csv")), True)
    periksa("arsip swing hanya berisi pick swing",
            len(pd.read_csv(d / "hasil/riwayat_swing.csv")), 2)

    # Uji paralel Skor >= 70: swing70.csv himpunan bagian swing.csv (di sini
    # cuma L07, Skor 70). Hasil posisinya harus sama persis dengan baris L07
    # di winrate.csv swing, dan berkas daftar lain tidak boleh berubah.
    sebelum = {f: (d / "hasil" / f).read_bytes() for f in ("riwayat_swing.csv", "winrate.csv")}
    pick[pick["Skor"] >= 70].to_csv(d / "hasil/swing70.csv", index=False)
    r = jalan("--daftar", "swing70")
    periksa("run --daftar swing70 berhasil", r.returncode, 0)
    ada = {p.name for p in (d / "hasil").iterdir()}
    periksa("arsip & keluaran swing70 terpisah",
            {"riwayat_swing70.csv", "winrate_swing70.csv", "winrate_swing70_ringkas.csv",
             "winrate_swing70_pembanding.csv", "winrate_swing70_meta.json"} <= ada, True)
    periksa("berkas swing tidak berubah",
            all((d / "hasil" / f).read_bytes() == b for f, b in sebelum.items()), True)
    s70 = pd.read_csv(d / "hasil/winrate_swing70.csv")
    periksa("swing70 hanya berisi pick Skor >= 70", sorted(s70["Ticker"]), ["L07"])
    periksa("posisi swing70 identik dengan baris yang sama di swing",
            s70.reset_index(drop=True).equals(sw[sw["Ticker"] == "L07"].reset_index(drop=True)), True)
    periksa("meta swing70 mencatat nama daftar",
            json.loads((d / "hasil/winrate_swing70_meta.json").read_text()).get("daftar"), "swing70")


print()
if gagal:
    print(f"{gagal} pemeriksaan gagal.")
    sys.exit(1)
print("Semua pemeriksaan lolos.")
