# Uji Ulang Tren vs Swing

Dihitung 2026-12-30T06:34:44Z oleh `uji_ulang_tren.py`. Sinyal 2024-04-01 – 2026-12-29, 402 emiten ber-harga dari universe 402 emiten.

> ⚠️ **Bias survivorship.** Universe-nya daftar emiten *hari ini* (400 emiten terbesar per hari ini + daftar kurasi). Emiten yang dulu naik lalu ambruk, mengecil, atau delisting tidak ada di data. Angka absolutnya terlalu bagus, dan biasnya lebih besar untuk aturan momentum (TT/RS) yang membeli sesudah saham naik kencang. Kolom selisih terhadap saham acak (universe yang sama) menghapus sebagian bias itu, tidak seluruhnya.

## Per sinyal: selisih vs saham likuid acak

Aturan uji winrate: beli di pembukaan sesi sesudah sinyal, biaya 0,15% + 0,25%, pick ulang tidak dihitung. `SelisihSE%` = galat baku per tanggal beli; selisih yang kurang dari ±2×SE belum bisa dibedakan dari nol.

### Hari bursa ke-5

| Aturan | Filter | Posisi | Winrate% | RataLaba% | RataAcak% | Selisih% | SelisihSE% | MenangVsAcak% |
|---|---|---|---|---|---|---|---|---|
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | Tanpa filter | 1.884 | 40,5 | −0,87 | −0,68 | −0,19 | ±0,28 | 42,3 |
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | IHSG > MA50 | 1.181 | 42,7 | +0,12 | +0,11 | +0,01 | ±0,35 | 41,4 |
| TT = 8 | Tanpa filter | 1.053 | 46,2 | +0,66 | −0,27 | +0,94 | ±0,45 | 46,9 |
| TT = 8 | IHSG > MA50 | 733 | 48,0 | +1,84 | +0,28 | +1,56 | ±0,76 | 46,1 |
| TT ≥ 7 | Tanpa filter | 1.619 | 44,5 | +0,06 | −0,40 | +0,46 | ±0,32 | 45,3 |
| TT ≥ 7 | IHSG > MA50 | 1.137 | 45,6 | +0,97 | +0,12 | +0,84 | ±0,57 | 44,1 |
| RS ≥ 80 saja | Tanpa filter | 1.481 | 43,0 | +0,08 | −0,58 | +0,66 | ±0,39 | 44,2 |
| RS ≥ 80 saja | IHSG > MA50 | 945 | 43,3 | +1,05 | −0,09 | +1,13 | ±0,81 | 44,2 |

### Hari bursa ke-10

| Aturan | Filter | Posisi | Winrate% | RataLaba% | RataAcak% | Selisih% | SelisihSE% | MenangVsAcak% |
|---|---|---|---|---|---|---|---|---|
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | Tanpa filter | 1.876 | 41,4 | −0,86 | −0,81 | −0,06 | ±0,40 | 43,1 |
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | IHSG > MA50 | 1.181 | 45,0 | +0,89 | +0,64 | +0,26 | ±0,47 | 42,0 |
| TT = 8 | Tanpa filter | 1.051 | 47,2 | +1,93 | 0,00 | +1,93 | ±0,62 | 46,5 |
| TT = 8 | IHSG > MA50 | 733 | 50,2 | +3,97 | +1,14 | +2,83 | ±1,04 | 46,4 |
| TT ≥ 7 | Tanpa filter | 1.613 | 43,8 | +0,84 | −0,15 | +0,99 | ±0,41 | 45,0 |
| TT ≥ 7 | IHSG > MA50 | 1.137 | 47,2 | +2,28 | +1,05 | +1,23 | ±0,79 | 43,5 |
| RS ≥ 80 saja | Tanpa filter | 1.471 | 46,0 | +0,56 | −0,45 | +1,01 | ±0,50 | 45,8 |
| RS ≥ 80 saja | IHSG > MA50 | 945 | 48,4 | +2,82 | +0,97 | +1,85 | ±1,07 | 46,8 |

### Hari bursa ke-21

| Aturan | Filter | Posisi | Winrate% | RataLaba% | RataAcak% | Selisih% | SelisihSE% | MenangVsAcak% |
|---|---|---|---|---|---|---|---|---|
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | Tanpa filter | 1.861 | 39,9 | −0,85 | −0,36 | −0,49 | ±0,61 | 39,1 |
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | IHSG > MA50 | 1.181 | 45,7 | +2,32 | +2,28 | +0,04 | ±0,68 | 37,8 |
| TT = 8 | Tanpa filter | 1.046 | 45,0 | +2,82 | −0,27 | +3,09 | ±0,93 | 44,3 |
| TT = 8 | IHSG > MA50 | 733 | 49,4 | +6,89 | +2,03 | +4,86 | ±1,88 | 45,4 |
| TT ≥ 7 | Tanpa filter | 1.603 | 43,5 | +1,98 | −0,23 | +2,21 | ±0,66 | 43,2 |
| TT ≥ 7 | IHSG > MA50 | 1.137 | 46,8 | +5,23 | +2,10 | +3,13 | ±1,19 | 43,3 |
| RS ≥ 80 saja | Tanpa filter | 1.457 | 45,7 | +2,43 | −0,42 | +2,85 | ±0,91 | 44,7 |
| RS ≥ 80 saja | IHSG > MA50 | 945 | 48,8 | +6,85 | +2,05 | +4,79 | ±2,17 | 46,2 |

## Ketahanan: apakah selisihnya datang dari segelintir saham?

Hari bursa ke-21. `MedianSelisih%` = median per posisi; `SelisihPangkas%` = rata-rata sesudah membuang 5% posisi teratas dan terbawah; `SelisihTanpa10%` = rata-rata sesudah membuang semua posisi dari 10 emiten penyumbang selisih terbesar. Kalau selisih rata-rata positif tapi ketiga kolom ini mendekati nol atau negatif, keunggulannya bergantung pada beberapa saham yang meledak — persis bagian yang paling rawan bias survivorship.

| Aturan | Filter | Posisi | Selisih% | MedianSelisih% | SelisihPangkas% | SelisihTanpa10% | MenangVsAcak% |
|---|---|---|---|---|---|---|---|
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | Tanpa filter | 1.861 | −0,49 | −2,86 | −2,08 | −1,50 | 39,1 |
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | IHSG > MA50 | 1.181 | +0,04 | −3,33 | −2,16 | −1,50 | 37,8 |
| TT = 8 | Tanpa filter | 1.046 | +3,09 | −2,37 | +0,02 | +0,75 | 44,3 |
| TT = 8 | IHSG > MA50 | 733 | +4,86 | −2,46 | +1,27 | +1,55 | 45,4 |
| TT ≥ 7 | Tanpa filter | 1.603 | +2,21 | −2,70 | −0,45 | +0,69 | 43,2 |
| TT ≥ 7 | IHSG > MA50 | 1.137 | +3,13 | −2,67 | +0,16 | +0,86 | 43,3 |
| RS ≥ 80 saja | Tanpa filter | 1.457 | +2,85 | −1,85 | +0,06 | +1,18 | 44,7 |
| RS ≥ 80 saja | IHSG > MA50 | 945 | +4,79 | −2,11 | +1,27 | +2,17 | 46,2 |

### 10 penyumbang selisih terbesar (hari ke-21, tanpa filter)

**Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2)**

| Ticker | Posisi | JumlahSelisih% | RataSelisih% | PorsiDariTotal% |
|---|---|---|---|---|
| BUVA | 8 | +335,90 | +41,99 | – |
| PTRO | 16 | +281,60 | +17,60 | – |
| MDIA | 5 | +158,10 | +31,63 | – |
| DEWA | 15 | +146,10 | +9,74 | – |
| ENRG | 15 | +146,00 | +9,73 | – |
| MINA | 9 | +139,60 | +15,51 | – |
| WIFI | 13 | +136,40 | +10,50 | – |
| RAJA | 18 | +116,90 | +6,50 | – |
| TINS | 20 | +115,20 | +5,76 | – |
| TAPG | 19 | +111,70 | +5,88 | – |

**TT = 8**

| Ticker | Posisi | JumlahSelisih% | RataSelisih% | PorsiDariTotal% |
|---|---|---|---|---|
| BUVA | 7 | +306,40 | +43,77 | 9,5 |
| WIFI | 15 | +305,10 | +20,34 | 9,5 |
| JARR | 4 | +291,10 | +72,77 | 9,0 |
| INDS | 2 | +284,10 | +142,06 | 8,8 |
| INET | 10 | +258,00 | +25,80 | 8,0 |
| MLPT | 4 | +239,10 | +59,78 | 7,4 |
| NATO | 2 | +235,50 | +117,74 | 7,3 |
| PTRO | 18 | +235,40 | +13,08 | 7,3 |
| RMKE | 4 | +169,40 | +42,35 | 5,2 |
| FPNI | 2 | +166,50 | +83,24 | 5,2 |

**TT ≥ 7**

| Ticker | Posisi | JumlahSelisih% | RataSelisih% | PorsiDariTotal% |
|---|---|---|---|---|
| BUVA | 10 | +388,00 | +38,80 | 11,0 |
| WIFI | 17 | +324,00 | +19,06 | 9,2 |
| PTRO | 18 | +287,10 | +15,95 | 8,1 |
| INDS | 2 | +284,10 | +142,06 | 8,0 |
| JARR | 6 | +272,70 | +45,45 | 7,7 |
| MLPT | 4 | +239,10 | +59,78 | 6,8 |
| IMPC | 6 | +194,90 | +32,49 | 5,5 |
| INET | 11 | +171,90 | +15,63 | 4,9 |
| DEWA | 16 | +170,40 | +10,65 | 4,8 |
| RMKE | 4 | +169,40 | +42,35 | 4,8 |

**RS ≥ 80 saja**

| Ticker | Posisi | JumlahSelisih% | RataSelisih% | PorsiDariTotal% |
|---|---|---|---|---|
| WIFI | 18 | +355,10 | +19,73 | 8,6 |
| BUVA | 14 | +344,90 | +24,64 | 8,3 |
| PTRO | 20 | +333,10 | +16,65 | 8,0 |
| INDS | 4 | +282,70 | +70,66 | 6,8 |
| JARR | 16 | +260,30 | +16,27 | 6,3 |
| NATO | 4 | +236,70 | +59,16 | 5,7 |
| IMPC | 12 | +204,40 | +17,03 | 4,9 |
| VKTR | 14 | +203,30 | +14,52 | 4,9 |
| MLPT | 6 | +189,10 | +31,52 | 4,6 |
| BNBR | 9 | +158,60 | +17,62 | 3,8 |

## Portofolio 10 posisi, tahan 21 hari bursa

Median dari 20 urutan acak pengisian slot (rentang min–maks dalam kurung). Ekuitas awal 1, tanpa pembulatan lot.

| Aturan | Filter | MaxDD% | Total% | CAGR%Median | Keterisian% | TransaksiMedian |
|---|---|---|---|---|---|---|
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | Tanpa filter | −52,5 (−58,0 … −47,5) | −12,8 (−33,4 … +31,5) | −4,84 | 94,6 | 300 |
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | IHSG > MA50 | −22,1 (−27,4 … −14,9) | +81,4 (+52,3 … +210,0) | +24,14 | 60,8 | 189 |
| TT = 8 | Tanpa filter | −51,4 (−62,6 … −39,1) | +43,4 (−6,0 … +174,4) | +13,98 | 94,5 | 300 |
| TT = 8 | IHSG > MA50 | −30,9 (−42,2 … −19,7) | +193,3 (+43,8 … +401,1) | +47,80 | 61,1 | 190 |
| TT ≥ 7 | Tanpa filter | −53,1 (−62,5 … −38,2) | +4,1 (−35,8 … +94,0) | +1,46 | 95,4 | 300 |
| TT ≥ 7 | IHSG > MA50 | −25,6 (−35,5 … −18,4) | +165,7 (+47,0 … +379,2) | +42,58 | 61,1 | 190 |
| RS ≥ 80 saja | Tanpa filter | −64,1 (−76,3 … −45,4) | +43,8 (−45,6 … +100,5) | +14,07 | 95,4 | 300 |
| RS ≥ 80 saja | IHSG > MA50 | −35,2 (−50,2 … −29,1) | +199,6 (+66,5 … +560,9) | +48,92 | 61,1 | 190 |
| Saham likuid acak (pembanding) | Tanpa filter | −55,4 (−62,8 … −29,3) | −12,1 (−58,0 … +108,8) | −4,56 | 95,4 | 300 |
| Saham likuid acak (pembanding) | IHSG > MA50 | −22,8 (−32,8 … −14,8) | +41,7 (−3,2 … +120,8) | +13,49 | 61,1 | 190 |

IHSG beli-dan-tahan di periode yang sama: total −29,8%, drawdown terdalam −46,3% (2026-01-20 → 2026-11-03).

## Selisih hari ke-21 per semester (tanpa filter)

| Aturan | Semester | Posisi | RataLaba% | RataAcak% | Selisih% |
|---|---|---|---|---|---|
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | 2024-S1 | 131 | −0,02 | −0,22 | +0,20 |
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | 2024-S2 | 390 | +0,31 | +0,39 | −0,08 |
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | 2025-S1 | 230 | −1,15 | +1,18 | −2,33 |
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | 2025-S2 | 505 | +6,56 | +7,11 | −0,56 |
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | 2026-S1 | 427 | −9,52 | −8,71 | −0,81 |
| Swing lama (RSI ≤ 65, > MA200, VolSpike ≥ 1,2) | 2026-S2 | 178 | −3,85 | −5,33 | +1,48 |
| TT = 8 | 2024-S1 | 63 | −2,27 | +0,38 | −2,65 |
| TT = 8 | 2024-S2 | 226 | +3,16 | 0,00 | +3,16 |
| TT = 8 | 2025-S1 | 124 | +3,18 | +0,92 | +2,26 |
| TT = 8 | 2025-S2 | 332 | +13,88 | +6,17 | +7,71 |
| TT = 8 | 2026-S1 | 200 | −12,20 | −9,07 | −3,13 |
| TT = 8 | 2026-S2 | 101 | −1,88 | −6,47 | +4,59 |
| TT ≥ 7 | 2024-S1 | 121 | −1,15 | −0,26 | −0,89 |
| TT ≥ 7 | 2024-S2 | 321 | +1,92 | +0,24 | +1,68 |
| TT ≥ 7 | 2025-S1 | 186 | +1,88 | +0,77 | +1,11 |
| TT ≥ 7 | 2025-S2 | 501 | +11,02 | +6,54 | +4,48 |
| TT ≥ 7 | 2026-S1 | 312 | −9,37 | −9,24 | −0,12 |
| TT ≥ 7 | 2026-S2 | 162 | −1,58 | −5,84 | +4,26 |
| RS ≥ 80 saja | 2024-S1 | 140 | +0,71 | −0,06 | +0,78 |
| RS ≥ 80 saja | 2024-S2 | 263 | +2,68 | +0,38 | +2,30 |
| RS ≥ 80 saja | 2025-S1 | 191 | +3,80 | +1,27 | +2,53 |
| RS ≥ 80 saja | 2025-S2 | 337 | +15,99 | +6,88 | +9,11 |
| RS ≥ 80 saja | 2026-S1 | 301 | −9,09 | −7,22 | −1,87 |
| RS ≥ 80 saja | 2026-S2 | 225 | −2,85 | −4,84 | +1,99 |

