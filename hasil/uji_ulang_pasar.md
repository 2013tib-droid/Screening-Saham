# Uji Ulang Filter Pasar untuk Daftar Swing

Dihitung 2026-12-30T06:36:44Z oleh `uji_ulang_pasar.py`. Sinyal swing 2024-04-01 – 2026-12-29 (653 hari bursa), 402 emiten ber-harga.

> ⚠️ **Bias survivorship.** Universe = daftar emiten hari ini. Angka absolutnya terlalu bagus; perbandingan antar-filter lebih bisa dipegang daripada angkanya sendiri.

## Portofolio 10 posisi, tahan 21 hari bursa

Median dari 20 urutan acak pengisian slot (rentang min–maks dalam kurung). `HariBoleh%` = porsi hari bursa yang filternya mengizinkan beli.

### Daftar swing

| Filter | HariBoleh% | MaxDD% | Total% | CAGR%Median | Keterisian% | TransaksiMedian |
|---|---|---|---|---|---|---|
| Tanpa filter | 100,0 | −52,5 (−58,0 … −47,5) | −12,8 (−33,4 … +31,5) | −4,84 | 94,6 | 300 |
| IHSG > MA50 | 46,9 | −22,1 (−27,4 … −14,9) | +81,4 (+52,3 … +210,0) | +24,14 | 60,8 | 189 |
| Sejak FTD | 22,8 | −34,7 (−43,3 … −26,5) | −26,6 (−35,8 … −13,8) | −10,62 | 32,3 | 101 |
| IHSG > MA50 & sejak FTD | 10,6 | −7,6 (−8,3 … −6,3) | +34,8 (+25,2 … +42,7) | +11,46 | 12,9 | 40 |
| Sejak FTD (tanpa batas hari ke-7) | 51,8 | −46,7 (−59,0 … −35,5) | −31,4 (−50,6 … −6,2) | −12,79 | 67,7 | 211 |
| IHSG > MA50 & sejak FTD (tanpa batas) | 34,3 | −25,2 (−30,7 … −18,3) | +36,2 (+0,8 … +72,2) | +11,88 | 45,0 | 140 |
| DD aktif < 5 | 60,6 | −46,5 (−57,1 … −39,4) | −38,2 (−54,3 … −22,4) | −16,05 | 74,6 | 232 |
| IHSG > MA50 & DD < 5 | 37,1 | −24,5 (−32,5 … −15,3) | +33,4 (+8,2 … +50,4) | +11,02 | 51,1 | 159 |
| Breadth > 50% | 51,5 | −44,4 (−53,0 … −32,6) | +9,7 (−18,6 … +68,3) | +3,41 | 63,4 | 197 |
| IHSG > MA50 & breadth > 50% | 45,9 | −20,0 (−33,0 … −13,1) | +112,1 (+60,9 … +177,2) | +31,39 | 54,3 | 169 |

### Saham likuid acak (pembanding)

| Filter | HariBoleh% | MaxDD% | Total% | CAGR%Median | Keterisian% | TransaksiMedian |
|---|---|---|---|---|---|---|
| Tanpa filter | 100,0 | −55,4 (−62,8 … −29,3) | −12,1 (−58,0 … +108,8) | −4,56 | 95,4 | 300 |
| IHSG > MA50 | 46,9 | −22,8 (−32,8 … −14,8) | +41,7 (−3,2 … +120,8) | +13,49 | 61,1 | 190 |
| Sejak FTD | 22,8 | −41,2 (−50,6 … −29,2) | −29,0 (−46,2 … −10,0) | −11,71 | 33,5 | 110 |
| IHSG > MA50 & sejak FTD | 10,6 | −8,6 (−11,1 … −6,2) | +9,0 (−5,1 … +33,0) | +3,16 | 12,9 | 40 |
| Sejak FTD (tanpa batas hari ke-7) | 51,8 | −44,3 (−54,8 … −31,7) | −18,5 (−43,8 … +14,5) | −7,14 | 68,9 | 220 |
| IHSG > MA50 & sejak FTD (tanpa batas) | 34,3 | −20,9 (−28,6 … −15,0) | +42,6 (−18,9 … +148,7) | +13,73 | 45,0 | 140 |
| DD aktif < 5 | 60,6 | −41,8 (−59,3 … −30,8) | −1,7 (−50,4 … +80,7) | −0,64 | 77,2 | 240 |
| IHSG > MA50 & DD < 5 | 37,1 | −19,6 (−27,6 … −14,7) | +40,4 (−13,9 … +98,8) | +13,12 | 51,5 | 160 |
| Breadth > 50% | 51,5 | −51,4 (−61,5 … −36,9) | −14,1 (−39,4 … +128,8) | −5,37 | 64,3 | 200 |
| IHSG > MA50 & breadth > 50% | 45,9 | −22,7 (−31,0 … −14,5) | +59,5 (+1,9 … +265,9) | +18,46 | 54,7 | 170 |

IHSG beli-dan-tahan: total −29,8%, drawdown terdalam −46,3% (2026-01-20 → 2026-11-03).

## Per sinyal: selisih vs saham likuid acak, hari bursa ke-21

| Filter | Posisi | TanggalBeli | RataLaba% | RataAcak% | Selisih% | SelisihSE% | MedianSelisih% | MenangVsAcak% |
|---|---|---|---|---|---|---|---|---|
| Tanpa filter | 1.861 | 556 | −0,85 | −0,36 | −0,49 | ±0,61 | −2,86 | 39,1 |
| IHSG > MA50 | 1.181 | 286 | +2,32 | +2,28 | +0,04 | ±0,68 | −3,33 | 37,8 |
| Sejak FTD | 384 | 108 | −2,24 | −3,31 | +1,06 | ±1,53 | −0,68 | 46,4 |
| IHSG > MA50 & sejak FTD | 176 | 57 | +2,29 | −0,41 | +2,70 | ±1,98 | +0,18 | 50,6 |
| Sejak FTD (tanpa batas hari ke-7) | 1.219 | 290 | −1,24 | −0,66 | −0,57 | ±0,78 | −3,28 | 37,7 |
| IHSG > MA50 & sejak FTD (tanpa batas) | 874 | 206 | +1,87 | +1,92 | −0,05 | ±0,90 | −3,77 | 36,8 |
| DD aktif < 5 | 1.376 | 340 | +0,40 | +0,27 | +0,13 | ±0,72 | −2,91 | 39,0 |
| IHSG > MA50 & DD < 5 | 947 | 224 | +3,16 | +2,72 | +0,44 | ±0,86 | −3,17 | 38,1 |
| Breadth > 50% | 1.315 | 313 | +0,31 | +0,68 | −0,38 | ±0,90 | −3,45 | 37,9 |
| IHSG > MA50 & breadth > 50% | 1.126 | 280 | +2,70 | +2,60 | +0,10 | ±0,69 | −3,40 | 37,8 |

## Keadaan pasar di periode uji

- Follow-through day: 6 kali (2024-06-28, 2024-11-25, 2025-02-17, 2026-04-01, 2026-06-12, 2026-11-12).
- Follow-through day tanpa batas hari ke-7: 11 kali (2024-05-15, 2024-06-28, 2024-11-25, 2025-01-15, 2025-02-17, 2025-04-22, 2025-08-12, 2026-02-11, 2026-04-01, 2026-06-12, 2026-11-12); hari berkeadaan NAIK 51,8%.
- Hari bursa berkeadaan NAIK (sejak FTD): 22,8%; DD aktif ≥ 5: 39,4% hari; distribution day: 124.
- IHSG > MA50: 46,9% hari; breadth > 50%: 51,5% hari.

Breadth hitungan ulang vs `hasil/breadth.csv` (426 tanggal, 2025-03-14 – 2026-12-29): rata-rata selisih 0,05 poin, maks 2,5; sisi terhadap 50% sama di 100,0% tanggal.

