#!/usr/bin/env python3
"""Uji bahwa daftar Swing + Skor >= 70 benar-benar himpunan bagian daftar swing.

Kenapa ada: sejak PR #25 langkah swing70 menjalankan screener atas
hasil/swing.csv (8 baris). Skor selalu dihitung ulang, termasuk median PER/PBV
per sektor, dan dengan 8 baris hampir tiap sektor punya kurang dari tiga
pembanding. Bagian valuasi jadi kosong, bobotnya dibagi ulang, dan Skor naik
sekitar 6 poin: TAPG 82 di swing.csv terbaca 88 di swing70.csv (data 30 Des
2026). Keanggotaannya kebetulan masih benar malam itu, tapi emiten berskor 64
bisa ikut masuk di malam lain.

Uji ini menjalankan dua perintah screening persis seperti tertulis di
.github/workflows/screening-malam.yml terhadap hasil/semua.csv terakhir, lalu
memeriksa bahwa swing70 = baris swing yang Skor-nya >= 70, dengan Skor yang
sama persis. Tanpa jaringan. Membaca data malam sebelumnya, jadi seperti tes
dashboard ia hanya jalan di Tes Offline, tidak di Screening Malam.

Pemakaian:
    python scripts/uji_swing70.py        # dari akar repo

Keluar dengan kode 1 bila ada pemeriksaan yang gagal.
"""

import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

AKAR = Path(__file__).resolve().parent.parent
WORKFLOW = AKAR / ".github/workflows/screening-malam.yml"
gagal = 0


def periksa(nama: str, dapat, harap):
    global gagal
    lulus = dapat == harap
    print(f"  {'ok  ' if lulus else 'GAGAL'} {nama}" + ("" if lulus else f": dapat {dapat!r}, harap {harap!r}"))
    if not lulus:
        gagal += 1


def perintah(awalan_nama: str) -> list[str]:
    """Argumen screener.py dari langkah workflow yang namanya diawali teks ini.

    Dibaca dengan pengurai kecil, bukan PyYAML, supaya tes ini tidak menambah
    dependensi: langkahnya berbentuk `- name: ...`, `if: ...`, lalu `run: >`
    dengan baris perintah yang menjorok lebih dalam.
    """
    baris = WORKFLOW.read_text().splitlines()
    awal = [i for i, b in enumerate(baris)
            if b.strip().startswith("- name:")
            and b.split("- name:", 1)[1].strip().startswith(awalan_nama)]
    if len(awal) != 1:
        sys.exit(f"Langkah '{awalan_nama}' ditemukan {len(awal)} kali di {WORKFLOW.name}")
    i = awal[0] + 1
    while not baris[i].strip().startswith("run:"):
        i += 1
    jorok_run = len(baris[i]) - len(baris[i].lstrip())
    isi = []
    for b in baris[i + 1:]:
        if b.strip() and len(b) - len(b.lstrip()) <= jorok_run:
            break
        isi.append(b.strip())
    argumen = shlex.split(" ".join(isi))
    assert argumen[:2] == ["python", "screener.py"], argumen
    return argumen[2:]


def nilai(argumen: list[str], opsi: str) -> str:
    return argumen[argumen.index(opsi) + 1]


swing = perintah("Screening swing (")
swing70 = perintah("Screening swing + Skor")

print("Perintah di workflow")
periksa("swing70 membaca tabel yang sama dengan swing",
        nilai(swing70, "--dari-csv"), nilai(swing, "--dari-csv"))
tanpa_keluaran = lambda a: [x for i, x in enumerate(a)  # noqa: E731
                            if x != "--output" and (i == 0 or a[i - 1] != "--output")]
periksa("swing70 = aturan swing + --min-skor 70",
        tanpa_keluaran(swing70), tanpa_keluaran(swing) + ["--min-skor", "70"])

sumber = AKAR / nilai(swing, "--dari-csv")
if not sumber.exists():
    print(f"\n{sumber.relative_to(AKAR)} belum ada — uji hasil dilewati.")
else:
    with tempfile.TemporaryDirectory() as tmp:
        keluaran = {}
        for nama, argumen in (("swing", swing), ("swing70", swing70)):
            argumen = list(argumen)
            argumen[argumen.index("--output") + 1] = str(Path(tmp) / f"{nama}.csv")
            r = subprocess.run([sys.executable, "screener.py", *argumen], cwd=AKAR,
                               capture_output=True, text=True)
            if r.returncode != 0:
                print(r.stderr[-2000:])
            periksa(f"screener {nama} berhasil", r.returncode, 0)
            keluaran[nama] = pd.read_csv(Path(tmp) / f"{nama}.csv")

    a, b = keluaran["swing"], keluaran["swing70"]
    harap = a[pd.to_numeric(a["Skor"], errors="coerce") >= 70]
    print(f"Hasil atas {sumber.relative_to(AKAR)}: {len(a)} swing, {len(b)} swing70")
    periksa("swing70 = baris swing dengan Skor >= 70",
            sorted(b["Ticker"]), sorted(harap["Ticker"]))
    skor_a = dict(zip(a["Ticker"], pd.to_numeric(a["Skor"], errors="coerce")))
    beda = {t: (skor_a.get(t), s) for t, s in zip(b["Ticker"], pd.to_numeric(b["Skor"]))
            if skor_a.get(t) != s}
    periksa("Skor swing70 sama persis dengan Skor swing", beda, {})

print()
if gagal:
    print(f"{gagal} pemeriksaan GAGAL")
    sys.exit(1)
print("Semua pemeriksaan lulus.")
