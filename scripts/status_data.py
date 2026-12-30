#!/usr/bin/env python3
"""Seberapa segar data screening, dan apakah run ini perlu jalan / di-commit.

Kenapa ada: cron GitHub Actions bukan jam yang tepat. Run yang dijadwalkan
18:17 WIB sepanjang Desember 2026 baru jalan antara 23:46 dan 05:23 WIB, dan
beberapa baru jalan keesokan harinya saat bursa sudah buka (10 Des 08:30,
11 Des 11:24, 16 Des 12:01). Di sisi lain, Yahoo kadang belum memperbarui bar
penutupan: run 4, 16, 21 dan 28 Des 2026 menulis ulang angka yang hampir
seluruhnya sama dengan run sebelumnya, tapi tetap di-commit sebagai "Hasil
screening" baru dan pick-nya masuk riwayat_swing.csv sebagai pick baru.

Jadi workflow kini dijadwalkan beberapa kali per malam, dan skrip ini yang
memutuskan:

    perlu       sebelum apa pun: apakah penutupan sesi terakhir sudah pernah
                diproses (hasil/meta.json)? Kalau sudah, run terjadwal
                berikutnya berhenti dalam hitungan detik.
    banding     sesudah data ditarik: apakah hasil/semua.csv lebih baru (atau
                lebih lengkap) daripada yang terakhir di-commit? Kalau tidak,
                daftar turunan, uji winrate, dan commit dilewati.
    tulis-meta  menulis hasil/meta.json: cap waktu run, tanggal data, dan
                jumlah emiten yang masih tertinggal — dibaca dashboard.

Sengaja hanya stdlib: langkah "perlu" jalan di job terpisah tanpa
pip install, supaya run yang dilewati benar-benar murah.

Keluaran `perlu`/`banding` ditulis ke $GITHUB_OUTPUT (lanjut=true|false atau
baru=true|false) bila variabel itu ada, dan selalu dicetak ke layar.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

WIB = timezone(timedelta(hours=7))
# Sama dengan screener.JAM_DATA_FINAL: sesudah jam ini penutupan hari itu
# dianggap final.
JAM_DATA_FINAL = time(16, 15)
# Emiten yang disuspensi atau jarang ditransaksikan memang selalu tertinggal
# sedikit. Di atas porsi ini, datanya dianggap belum lengkap.
PORSI_TERTINGGAL_MAKS = 0.10


def sesi_final_terakhir(sekarang: datetime) -> date:
    """Tanggal sesi bursa terakhir yang penutupannya sudah final.

    Hari libur bursa tidak diketahui di sini (tidak ada kalender resmi yang
    bisa dibaca tanpa jaringan), jadi pada hari libur jawabannya tanggal
    libur itu — data tidak akan pernah sampai ke sana, dan run akan jalan
    lalu berhenti di langkah `banding` tanpa commit. Itu biaya yang diterima.
    """
    s = sekarang.astimezone(WIB)
    d = s.date()
    if d.weekday() < 5 and s.time() >= JAM_DATA_FINAL:
        return d
    d -= timedelta(days=1)
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d


def batas_tertinggal(total: int) -> int:
    return int(total * PORSI_TERTINGGAL_MAKS)


def ringkas_semua(path: str | Path) -> dict | None:
    """Tanggal data (modus TglHarga), jumlah emiten, dan yang tertinggal.

    None bila berkasnya tidak ada atau belum punya kolom TglHarga (hasil dari
    versi screener sebelum kolom itu ditambahkan).
    """
    p = Path(path)
    if not p.exists():
        return None
    with p.open(newline="", encoding="utf-8") as f:
        baris = list(csv.DictReader(f))
    if not baris or "TglHarga" not in baris[0]:
        return None
    tgl = [b["TglHarga"].strip() for b in baris if (b.get("TglHarga") or "").strip()]
    if not tgl:
        return None
    hitung = Counter(tgl)
    # Modus, bukan maksimum: satu emiten yang kebetulan sudah diperbarui
    # tidak boleh membuat seluruh tabel tampak per hari itu. Kalau seri,
    # ambil yang lebih baru.
    tanggal = max(hitung, key=lambda t: (hitung[t], t))
    return {
        "tanggalData": tanggal,
        "emiten": len(baris),
        "emitenTertinggal": sum(1 for b in baris
                                if (b.get("TglHarga") or "").strip() < tanggal),
    }


def baca_meta(path: str | Path) -> dict:
    p = Path(path)
    if not p.exists():
        return {}
    try:
        isi = json.loads(p.read_text())
    except (ValueError, OSError):
        return {}
    return isi if isinstance(isi, dict) else {}


def perlu_jalan(meta: dict, sekarang: datetime) -> tuple[bool, str]:
    """Run terjadwal perlu jalan bila penutupan sesi final terakhir belum diproses."""
    tgl = meta.get("tanggalData")
    if not tgl:
        return True, "meta.json belum mencatat tanggal data"
    target = sesi_final_terakhir(sekarang).isoformat()
    if tgl < target:
        return True, f"data terakhir per {tgl}, sesi final terakhir {target}"
    total = int(meta.get("emiten") or 0)
    tertinggal = int(meta.get("emitenTertinggal") or 0)
    if total and tertinggal > batas_tertinggal(total):
        return True, (f"data per {tgl} sudah ada, tapi {tertinggal} dari {total} "
                      f"emiten masih tertinggal")
    return False, f"penutupan {tgl} sudah diproses — run ini dilewati"


def data_baru(meta_lama: dict, ringkas: dict | None) -> tuple[bool, str]:
    """Apakah data yang baru ditarik layak menggantikan yang terakhir di-commit."""
    if ringkas is None:
        return True, "tanggal data tidak bisa dibaca — diperlakukan sebagai baru"
    lama = meta_lama.get("tanggalData")
    baru = ringkas["tanggalData"]
    if not lama:
        return True, f"data per {baru} (meta lama tanpa tanggal data)"
    if baru > lama:
        return True, f"data per {baru}, sebelumnya {lama}"
    if baru < lama:
        return False, f"data per {baru} lebih lama dari yang sudah di-commit ({lama})"
    t_lama = meta_lama.get("emitenTertinggal")
    if t_lama is not None and ringkas["emitenTertinggal"] < int(t_lama):
        return True, (f"data per {baru} sama, tapi lebih lengkap "
                      f"({ringkas['emitenTertinggal']} tertinggal, sebelumnya {t_lama})")
    return False, f"data per {baru} sama dengan yang sudah di-commit — tidak ada yang baru"


def tulis_output(kunci: str, nilai: bool) -> None:
    berkas = os.environ.get("GITHUB_OUTPUT")
    if berkas:
        with open(berkas, "a", encoding="utf-8") as f:
            f.write(f"{kunci}={'true' if nilai else 'false'}\n")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="perintah", required=True)

    a = sub.add_parser("perlu", help="perlukah run terjadwal ini jalan")
    a.add_argument("--meta", default="hasil/meta.json")

    b = sub.add_parser("banding", help="apakah data yang baru ditarik lebih baru")
    b.add_argument("--meta", default="hasil/meta.json")
    b.add_argument("--semua", default="hasil/semua.csv")
    b.add_argument("--paksa", action="store_true",
                   help="selalu anggap baru (dipakai input 'paksa' workflow_dispatch)")

    c = sub.add_parser("tulis-meta", help="tulis hasil/meta.json")
    c.add_argument("--meta", default="hasil/meta.json")
    c.add_argument("--semua", default="hasil/semua.csv")

    args = p.parse_args(argv)
    sekarang = datetime.now(timezone.utc)

    if args.perintah == "perlu":
        lanjut, alasan = perlu_jalan(baca_meta(args.meta), sekarang)
        print(alasan)
        tulis_output("lanjut", lanjut)
        return 0

    if args.perintah == "banding":
        baru, alasan = data_baru(baca_meta(args.meta), ringkas_semua(args.semua))
        if args.paksa and not baru:
            baru, alasan = True, alasan + " (dipaksa lewat input workflow)"
        print(alasan)
        tulis_output("baru", baru)
        return 0

    meta = {"diperbarui": sekarang.strftime("%Y-%m-%dT%H:%M:%SZ")}
    ringkas = ringkas_semua(args.semua)
    if ringkas:
        meta.update(ringkas)
    Path(args.meta).parent.mkdir(parents=True, exist_ok=True)
    Path(args.meta).write_text(json.dumps(meta) + "\n")
    print(json.dumps(meta))
    return 0


if __name__ == "__main__":
    sys.exit(main())
