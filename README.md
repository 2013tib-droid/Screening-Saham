# Screening Saham Indonesia 🇮🇩

Screener saham Bursa Efek Indonesia (IDX) berbasis Python dengan **data gratis** dari Yahoo Finance — tanpa API key, tanpa biaya.

## API/Sumber Data Saham Indonesia yang Gratis

| Sumber | Gratis? | API Key | Catatan |
|---|---|---|---|
| **Yahoo Finance** (via library `yfinance`) | ✅ Ya, tanpa batas resmi | ❌ Tidak perlu | Dipakai proyek ini. Ticker IDX memakai suffix `.JK` (misal `BBCA.JK`). Ada harga historis, PER, PBV, ROE, dividen, market cap, dll. Tidak resmi (scraping API publik Yahoo), sesekali bisa berubah. |
| **Sectors.app** ⭐ | ✅ Free tier | ✅ Perlu (gratis) | **API pilihan untuk IDX.** Khusus Indonesia (& Singapura), coverage ~99% emiten tercatat. Fundamental, laporan keuangan, valuasi, sektor, indeks (IHSG). API-first, dokumentasi rapi. Kuota free tier terbatas — cek [sectors.app](https://sectors.app/). |
| **GoAPI** (goapi.io) | ✅ Free tier | ✅ Perlu (gratis) | Buatan Indonesia, ada endpoint khusus IDX: harga, profil emiten, indeks. Kuota terbatas di paket gratis. |
| **Finnhub** | ⚠️ Free tier ≠ IDX | ✅ Perlu | Free tier **hanya saham AS** — akses bursa internasional (termasuk IDX) butuh paket berbayar. Tidak cocok untuk screener gratis IDX. |
| **Alpha Vantage** | ⚠️ 25 request/hari | ✅ Perlu | Limit free tier cuma 25 request/hari — satu run screening LQ45 saja tidak cukup. Fundamental praktis hanya saham AS; cakupan IDX tidak jelas. |
| **Situs IDX (idx.co.id)** | ✅ | ❌ | Data resmi (ringkasan perdagangan, laporan keuangan) tapi tidak ada API publik resmi — biasanya diunduh manual/scraping. |

**Rekomendasi:** pakai `yfinance` sebagai sumber data utama (gratis, tanpa registrasi, semua kolom screener tersedia), dan **Sectors.app** sebagai API pelengkap terbaik saat butuh data yang yfinance lemah: laporan keuangan detail, emiten kecil di luar LQ45, dan breakdown sektor. Finnhub dan Alpha Vantage **tidak direkomendasikan** untuk IDX — free tier Finnhub tidak mencakup IDX sama sekali, dan limit 25 request/hari Alpha Vantage terlalu kecil untuk screening.

**Catatan kesegaran data:** untuk swing trading, data penutupan H-1 sudah cukup — screening dilakukan malam hari setelah pasar tutup, keputusan dieksekusi besok paginya. Delay 10–15 menit yfinance dan update harian Sectors.app sama sekali tidak jadi masalah untuk pola ini. Data real-time hanya relevan untuk scalping/intraday, dan untuk IDX praktis hanya tersedia lewat [layanan data berbayar BEI](https://www.idx.co.id/id/produk/layanan-data-bei/) atau GoAPI (kuota gratis kecil).

## Instalasi

```bash
pip install -r requirements.txt
```

## Cara Pakai

```bash
# Screening seluruh daftar default tanpa filter (LQ45 + grup konglomerasi)
python screener.py

# Value stock (medium risk): PER ≤ 15, PBV ≤ 3,5, ROE ≥ 15%
python screener.py --max-per 15 --max-pbv 3.5 --min-roe 15

# Fundamental terkuat: skor ≥ 70, diurut dari yang paling tinggi
python screener.py --min-skor 70 --urut Skor

# Saham dividen: yield ≥ 5%, market cap ≥ 50 triliun
python screener.py --min-dividen 5 --min-mcap 50

# Lapkeu terakhir bagus: laba kuartal naik ≥ 20% YoY, ROE ≥ 10%, valuasi belum mahal
python screener.py --min-laba-yoy 20 --min-roe 10 --max-per 25 --min-nilai 1

# Teknikal (medium risk): sedang koreksi (RSI ≤ 50) tapi masih uptrend jangka panjang
python screener.py --max-rsi 50 --di-atas-ma200

# Swing + konfirmasi volume: uptrend, belum overbought, dan volume mulai masuk
python screener.py --max-rsi 65 --di-atas-ma200 --min-volspike 1.2 --min-nilai 5

# Trend Template Minervini lengkap (8/8, termasuk RS ≥ 70) dan likuid
python screener.py --min-tt 8 --min-nilai 5

# Saham paling kuat dibanding pasar: RS ≥ 90
python screener.py --min-rs 90 --min-nilai 5 --urut RS

# Pakai satu daftar saja, atau gabungan beberapa daftar
python screener.py --tickers tickers/lq45.txt
python screener.py --tickers tickers/bakrie.txt tickers/salim.txt

# Hanya saham grup tertentu (cocokkan kolom Grup)
python screener.py --grup Prajogo Hapsoro

# Fundamental kuat, tanpa satu pun red flag, dan cukup likuid
python screener.py --min-skor 75 --tanpa-flag --min-nilai 5 --urut Skor

# Murah dibanding sektornya sendiri, bukan dibanding pasar secara umum
python screener.py --maks-per-sektor 0.7 --min-roe 12 --maks-der 1

# Filter ulang dari CSV hasil sebelumnya, tanpa fetch ulang dari internet
python screener.py --dari-csv hasil_screening.csv --min-dividen 5

# Laporan fundamental lengkap satu emiten (lihat bagian Analisa Satu Emiten)
python analisa.py BBCA

# Mode demo offline (data contoh, BUKAN data pasar riil)
python screener.py --demo --max-per 15 --min-roe 15

# Uji winrate: kalau daftar swing dibeli apa adanya, hasilnya bagaimana?
python uji_winrate.py
python uji_winrate.py --daftar tren      # sama, untuk daftar Tren (TT 8/8)

# Uji ulang historis: Tren / RS vs swing sejak April 2024 (butuh Yahoo)
python uji_ulang_tren.py

# Uji ulang filter pasar: MA50 vs FTD / distribution day / breadth (butuh Yahoo)
python uji_ulang_pasar.py
```

Hasil ditampilkan di terminal dan disimpan ke `hasil_screening.csv`.

### Filter yang tersedia

| Opsi | Arti |
|---|---|
| `--min-skor N` | Skor fundamental minimal (1–100), lihat [Kolom Skor](#kolom-skor) |
| `--max-per N` | Price-to-Earnings Ratio maksimal (PER negatif otomatis gugur) |
| `--max-pbv N` | Price-to-Book Value maksimal |
| `--maks-per-sektor N` | PER maksimal **relatif median sektornya** (0.8 = minimal 20% lebih murah dari sektornya) |
| `--maks-pbv-sektor N` | PBV maksimal relatif median sektornya |
| `--min-roe N` | Return on Equity minimal (%) |
| `--maks-der N` | Debt to Equity maksimal (mis. 1.0) |
| `--min-current-ratio N` | Current Ratio minimal (bank tidak punya kolom ini) |
| `--min-ocf-laba N` | Rasio arus kas operasi terhadap laba bersih minimal (0.8 = labanya sebagian besar benar-benar jadi kas) |
| `--sektor NAMA…` | Hanya sektor tertentu (mis. `--sektor Technology 'Real Estate'`) |
| `--min-laba-yoy N` | Pertumbuhan laba kuartal terakhir (YoY) minimal (%) — saringan "lapkeu terakhir bagus" |
| `--min-omzet-yoy N` | Pertumbuhan pendapatan kuartal terakhir (YoY) minimal (%) |
| `--min-dividen N` | Dividend yield minimal (%) |
| `--min-mcap N` | Market cap minimal (triliun Rp) |
| `--min-nilai N` | Nilai transaksi rata-rata 20 hari minimal (miliar Rp) — filter likuiditas |
| `--min-volspike N` | Volume terakhir minimal N× rata-rata 20 hari **sebelumnya** (mis. 1.5 = ada lonjakan minat). Sejak 30 Des 2026 rata-ratanya tidak lagi memuat hari ini, dan bar "libur" Yahoo (volume 0) dibuang sebelum semua indikator dihitung |
| `--max-rsi N` / `--min-rsi N` | Batas RSI-14 (≤30 oversold, ≥70 overbought) |
| `--di-atas-ma50` / `--di-atas-ma200` | Harga di atas moving average 50/200 hari |
| `--min-rs N` | Relative Strength minimal (1–99), lihat [Trend Template & RS](#trend-template--relative-strength-rs) |
| `--min-tt N` | Jumlah syarat Trend Template minimal (0–8; 8 = lolos semua) |
| `--syariah` / `--non-syariah` | Hanya saham yang masuk / tidak masuk [Daftar Efek Syariah](#saham-syariah-des) |
| `--grup NAMA…` | Hanya saham dari grup tertentu (mis. `--grup Salim Bakrie`) |
| `--status STATUS…` | Hanya saham dengan status tertentu (mis. `--status BUY BOW`) |
| `--urut KOLOM` | Urutkan hasil (default: PER) |
| `--dari-csv FILE` | Baca data dari CSV hasil sebelumnya, tanpa fetch ulang |

## Analisa Satu Emiten (`analisa.py`)

Screener menjawab *"dari 400 emiten, mana yang layak dilihat"*. Untuk pertanyaan berikutnya — *"emiten ini bagaimana persisnya"* — ada `analisa.py`, yang menghasilkan laporan Markdown lengkap dari data yang sudah ada, tanpa menarik apa pun dari internet:

```bash
python analisa.py BBCA                          # tampilkan di layar
python analisa.py ANTM --output analisa/ANTM.md # simpan ke file
```

Butuh `hasil/semua.csv` (dari run screener) karena median sektor dihitung dari harga terkini.

Isi laporannya: tabel skor lima kategori, rincian tiap metrik beserta bobot dan penyesuaian sektoralnya, angka pendukung dalam rupiah, kekuatan & kelemahan, red flags, status valuasi dengan nilai wajar dan margin of safety, tingkat keyakinan, dan rekomendasi Accumulate / Hold / Reduce / Avoid.

**Nilai wajar** ditaksir dari dua jangkar sekaligus — median PER sektor × EPS, dan median PBV sektor × nilai buku per saham — lalu dirata-ratakan. Keduanya dipakai bersama karena masing-masing punya titik butanya: PER runtuh saat labanya sedang tidak normal, PBV runtuh saat nilai bukunya tidak mencerminkan daya hasil. Laporan menyatakan **arah bias** taksirannya alih-alih menyembunyikannya:

- Kalau ROE-nya jauh di atas median sektor, jangkar PBV kemungkinan **merendahkan** nilai wajar — emiten yang menghasilkan imbal hasil di atas sektornya memang layak dihargai premium terhadap PBV median. Contoh nyata: BBCA (ROE 22,5% vs median sektor 7,8%) keluar sebagai "Overvalued 53%" kalau angkanya ditelan mentah, padahal jangkar PER-nya justru menunjuk harga wajar yang praktis sama dengan harga pasar.
- Kalau kedua jangkar berselisih lebih dari 2×, laporan menyatakan rata-ratanya tidak berarti banyak dan menyuruh memeriksa mana yang lebih relevan.
- Kalau margin of safety melewati ±100%, itu tanda penyebutnya nyaris nol, bukan diskon sebesar itu.

**DCF sengaja tidak dihitung.** Data yang ada hanya menyediakan pertumbuhan tiga tahun ke belakang; menurunkan proyeksi sepuluh tahun ke depan darinya menghasilkan angka yang terlihat presisi tapi sepenuhnya ditentukan asumsi yang dikarang sendiri.

**Yang tidak dihasilkan skrip ini:** bull/bear case, moat, katalis, dan kualitas manajemen. Semuanya menuntut penilaian atas hal yang tidak ada di laporan keuangan — rencana korporasi, posisi bersaing, rekam jejak manajemen memenuhi guidance. Bagian itu keluar sebagai tabel bukti dan pertanyaan terarah ("apakah labanya jadi kas?", "apakah manajemen mendilusi pemegang saham?") dengan angkanya sudah disiapkan, bukan sebagai kesimpulan yang dikarang.

**Tingkat keyakinan** mengukur seberapa jauh angka di laporan boleh dipercaya — bukan seberapa yakin sahamnya akan naik. Turun bila basisnya laporan tahunan (−25), metrik inti kosong (−6 per metrik), pembanding sektornya kurang dari 3 emiten (−15), likuiditasnya tipis (−10), atau emitennya bank (−10, karena NIM/NPL/CAR/LDR tidak tersedia di sumber gratis ini padahal itu metrik penilai utama sebuah bank).

### Panel rincian di dashboard

Klik (atau Enter) baris mana pun di dashboard untuk membuka **panel rincian** emiten itu: rekomendasi, skor per kategori, valuasi dan nilai wajar, kekuatan/kelemahan, red flag beserta artinya, tren & teknikal (MA, RS, Trend Template, 52 minggu, net asing), ringkasan laporan keuangan, plus rencana entri SMC dan broker summary bila emitennya kandidat swing. Di ponsel panelnya layar penuh dan ditutup dengan tombol Kembali. Tautan `…/#BBCA` langsung membuka panel BBCA, jadi bisa dibagikan.

Angka fundamentalnya datang dari analisa.py yang sama, bukan hitungan ulang di browser. Run malam menjalankan

```bash
python analisa.py --semua-json hasil/analisa.json
```

yang menulis ringkasan seluruh emiten di `hasil/semua.csv` (±500 KB, ±50 KB terkompresi). Dashboard baru mengambilnya saat panel pertama kali dibuka. Laporan Markdown dan panel memakai satu fungsi (`hitung_analisa`), jadi keduanya tidak bisa berbeda pendapat. Rincian per metrik dan bahan investment thesis tetap hanya ada di laporan lengkap (`python analisa.py BBCA`).

## Struktur Harga & Rencana Entri (`analisa_smc.py`)

Screener menjawab *"saham apa"*. `analisa.py` menjawab *"emiten ini bagaimana"*. Pertanyaan ketiga — *"masuk di harga berapa, batal di harga berapa"* — dijawab `analisa_smc.py`, yang membaca struktur harga dengan metode Smart Money Concepts:

```bash
python analisa_smc.py                        # dari hasil/swing.csv
python analisa_smc.py --detail               # + laporan struktur per timeframe
python analisa_smc.py --ticker BBCA TLKM     # ad-hoc, tanpa CSV
```

Hasilnya `hasil/swing_smc.csv`: zona entri, stop, target, risk/reward, dan satu label kesiapan (SIAP / PANTAU / TUNGGU / HINDARI / DATA KURANG) beserta alasannya. Mesin deteksinya ada terpisah di [`smc.py`](smc.py) — pivot fractal, BOS/CHoCH, fair value gap, order block, kolam likuiditas, sweep, dan premium/discount.

### Tiga timeframe, tanpa M15

`D1`, `SESI`, dan `H1`. Bar 15 menit sengaja tidak dipakai: untuk horizon swing saham isinya hampir seluruhnya noise mikro, dan zona yang lahir dari situ terlalu tipis untuk jadi dasar order.

**`SESI` adalah pengganti H4 untuk IDX.** Bucket 4 jam kalender tidak punya arti di sini — hari bursa cuma 6,5 jam dan terpotong jeda makan siang, jadi tiap bucket akan mencampur potongan sesi pagi dengan sesi siang, atau menempel ke gap semalam. Yang alami adalah sesi bursanya sendiri: data Yahoo jatuh persis di dua kelompok (09–11 dan 13–16, jam 12 nyaris selalu kosong), jadi satu hari = tepat dua bar. Bar sesi diturunkan dari bar 1 jam, jadi tidak menambah request ke Yahoo.

### Gap sesi bukan fair value gap

Emas jalan 24 jam, jadi imbalance tiga candle di sana murni order flow. Saham tutup tiap malam, jadi di timeframe intraday gap pembukaan sesi akan terbaca sebagai FVG **setiap hari**. Efeknya besar — pada 500 bar H1, SMSM menghasilkan 69 FVG tanpa filter dan 25 dengan filter; di M15 bahkan 15 dari 17 FVG-nya ternyata cuma gap semalam. Karena itu `fvg()` menolak pola yang ketiga barnya tidak berada di sesi yang sama. Untuk D1 dan SESI penolakan ini justru dimatikan: di sana bar berurutan memang selalu terpisah jeda bursa, dan lompatannya adalah sinyalnya.

### Kenapa banyak baris ditolak

Level yang benar secara struktur belum tentu bisa dipakai. Tanpa batas jarak, target bisa jatuh 81% di atas harga (equal-high dari puncak dua tahun lalu) atau 0,87% (kebetulan ada EQH persis di atas harga) — risk/reward yang lahir dari situ tidak mengukur apa pun. Karena itu setiap rencana harus lolos empat saringan sekaligus:

| Saringan | Menolak |
|---|---|
| Jarak entri | zona pullback yang terlalu jauh untuk ditunggu |
| Pita target | target yang terlalu rapat maupun terlalu jauh untuk satu ayunan |
| Lantai risiko | stop yang lebih rapat dari 1× ATR — di dalam gerak harian biasa, hampir pasti tersentuh |
| Lebar zona | "zona" yang begitu tinggi sampai hasilnya beda jauh tergantung di mana persisnya kena |

Ambangnya kombinasi **kelipatan ATR dan persentase harga**, dan yang berlaku selalu yang lebih ketat. Sendirian keduanya pincang: murni ATR gagal di saham bergejolak (IATA ber-ATR harian 9,2%, "8× ATR" berarti target 74%), murni persentase gagal di saham tenang (SMSM ber-ATR 1,0%, target 25% berarti 25 hari perdagangan searah tanpa jeda). Semua konstantanya ada di kepala `analisa_smc.py` dengan alasan masing-masing.

Baris yang ditolak **tetap muncul** di tabel lengkap dengan alasannya di kolom `Catatan` — "stop struktural terlalu lebar (10% dari harga)" lebih berguna daripada baris yang hilang diam-diam.

### Level dibulatkan ke fraksi harga IDX

Angka mentah keluar seperti 7.183,4 dan tidak bisa dipasang jadi order. Semua level dibulatkan ke fraksi yang sah (Rp 1 di bawah 200, Rp 2 sampai 500, Rp 5 sampai 2.000, Rp 10 sampai 5.000, Rp 25 di atasnya). Arah pembulatannya selalu yang membuat risk/reward **lebih konservatif**, tidak pernah lebih optimis.

### Ukuran posisi: beli berapa lot

Rencana entri menjawab "di harga berapa"; empat kolom berikutnya menjawab **"berapa lot"**, dengan risiko tetap per transaksi — kalau stop kena, ruginya kira-kira sama berapa pun harga dan lebar stop sahamnya:

```
lot = floor((modal × risiko%) / ((entri atas − stop) × 100))
```

| Kolom | Isi |
|---|---|
| `Lot` | Jumlah lot (1 lot = 100 lembar) |
| `NilaiPosisi` | `Lot × 100 × entri atas`, rupiah |
| `PorsiModal%` | Nilai posisi dibagi modal |
| `RisikoRp` | Rugi bila stop kena: `Lot × 100 × (entri atas − stop)` |

```bash
python analisa_smc.py                                      # modal Rp10 juta, risiko 1%, atap 25%
python analisa_smc.py --modal 50000000 --risiko 0.5 --maks-posisi 20
```

- **Entri atas, bukan tengah zona.** Order beli di zona bisa terisi di mana saja di dalamnya; yang termahal adalah skenario terburuk untuk risiko. (RR tetap dihitung dari tengah zona seperti sebelumnya.)
- **Fraksi harga IDX.** Entri dibulatkan ke atas dan stop ke bawah ke fraksi yang sah (`smc.bulatkan`), jadi pembulatan tidak pernah membuat risikonya terlihat lebih kecil. Level dari `susun_rencana` sudah sah, jadi biasanya tidak ada yang bergeser.
- **Atap 25% modal per posisi.** Stop yang sangat rapat membuat rumus risiko tetap meminta posisi raksasa — risiko 1% dengan stop 2% di bawah entri berarti setengah modal di satu saham, dan satu gap pembukaan bisa melompati stop mana pun. Kalau atap ini yang memotong, `RisikoRp` jadi di bawah jatahnya dan `Catatan` menyebutnya ("lot dibatasi atap 25% modal — risiko jadi Rp45.500 (0,91% modal)").
- **Tidak dipaksa ke 1 lot.** Kalau satu lot pun sudah melebihi jatah risiko (mis. entri 9.000, stop 7.900: Rp110.000 per lot > Rp100.000) atau melebihi atap porsi, `Lot` = 0 dan alasannya ditulis di `Catatan`.
- **Hanya untuk rencana utuh.** Baris tanpa RR (rencana ditolak, HINDARI karena tidak ada zona) tidak punya lot. Baris TUNGGU/HINDARI yang rencananya utuh tetap dihitung — itu ukuran posisi *bila* sinyalnya nanti berubah, bukan ajakan membeli sekarang.
- **Yang tidak dihitung:** biaya transaksi (0,15% + 0,25%) dan gap yang melompati stop. Rugi nyata saat stop kena bisa sedikit di atas `RisikoRp`.

Modal default Rp10 juta disamakan dengan uji winrate. Matematikanya diuji terhadap kasus yang jawabannya sudah diketahui: `python scripts/uji_pasar.py`.

## Uji Winrate Daftar Swing (`uji_winrate.py`)

Screening menjawab "saham apa yang lolos filter". Berkas ini menjawab pertanyaan yang tidak pernah dijawab siapa pun sesudahnya: **kalau daftar itu benar-benar dibeli, hasilnya bagaimana sebulan kemudian?**

```bash
python uji_winrate.py                          # perbarui arsip + hitung ulang
python uji_winrate.py --dari-git               # ikut bongkar riwayat commit swing.csv
python uji_winrate.py --modal 5000000 --hari 40
python uji_winrate.py --harga-csv contoh.csv   # dari berkas harga, tanpa Yahoo
python uji_winrate.py --tanpa-pembanding       # cepat: tanpa IHSG & saham acak
python uji_winrate.py --daftar tren            # daftar Tren, berkas terpisah
```

Keluarannya lima berkas di `hasil/`: `riwayat_swing.csv` (arsip pick harian), `winrate.csv` (satu baris per posisi plus kolom `Hari0%`–`Hari21%`), `winrate_ringkas.csv` (winrate, rata-rata laba, dan selisih terhadap pembanding per hari ke-N), `winrate_pembanding.csv` (IHSG dan saham acak per tanggal beli), dan `winrate_meta.json` (parameter simulasinya). Tampilannya ada di halaman **[Uji Winrate](dashboard/winrate.html)** di dashboard.

**Daftar Tren.** `--daftar tren` menguji `hasil/tren.csv` (Trend Template 8/8, nilai transaksi ≥ Rp5 miliar) dengan aturan simulasi, biaya, kalender bursa, pembanding IHSG/saham acak, dan penanganan pick ulang yang **sama persis** — yang beda cuma berkasnya: arsip `hasil/riwayat_tren.csv` (append-only, seperti `riwayat_swing.csv`) dan keluaran `hasil/winrate_tren.csv`, `winrate_tren_ringkas.csv`, `winrate_tren_pembanding.csv`, `winrate_tren_meta.json`. Hasil swing tidak pernah tertimpa. Run malam menjalankannya sesudah langkah swing dan memakai ulang harga yang sudah ditarik. Di halaman winrate ada pilihan **Daftar Swing / Daftar Tren** (`winrate.html?daftar=tren`).

⚠️ `tren.csv` baru ditulis sejak 16 November 2026, jadi sampelnya masih kecil dan seluruhnya berasal dari satu periode pasar — halaman winrate menuliskan itu di atas kartu angka. Sampai sampelnya tebal (ratusan posisi yang genap 21 hari), jawaban sementara datang dari [uji ulang historis](#uji-ulang-tren-vs-swing-uji_ulang_trenpy).

### Aturan simulasinya

Sepolos mungkin, dan itu disengaja — tidak ada stop loss, tidak ada target, tidak ada penilaian ulang di tengah jalan. Yang mau diukur adalah nilai **daftarnya sendiri**, bukan nilai manajemen posisi sesudahnya. Kalau daftar mentah saja sudah tidak menghasilkan, aturan keluar apa pun cuma menambal.

| Hal | Aturan | Kenapa begitu |
|---|---|---|
| Modal | Rp 10.000.000 per posisi, tetap | Modal yang berubah-ubah membuat hasil satu saham ikut bergantung pada berapa saham lain yang kebetulan lolos malam itu |
| Jumlah lot | `floor(modal / (harga × 100))` | Satu lot = 100 lembar; di bawah itu cuma bisa lewat pasar negosiasi. Sisa modal menganggur, tidak dipaksakan naik |
| Harga beli | **Pembukaan sesi berikutnya** | Screening malam jalan jam 18-an WIB — penutupan yang dipakainya sudah lewat dan tidak bisa dibeli siapa pun |
| Biaya | 0,15% beli, 0,25% jual | Tarif broker daring yang lazim (selisihnya pajak penjualan 0,1%). Diperhitungkan di tiap hari ke-N, bukan cuma di akhir |
| Jendela | 21 hari **bursa** (≈ 1 bulan kalender) | Akhir pekan dan libur bursa tidak dihitung |
| Kalender | Hari bursa IHSG | Yahoo mengirim bar "libur" (volume 0, harga datar) untuk sebagian emiten — 1.741 bar pada Mei–Sep 2026. Dibiarkan, pick malam 24 Agu tercatat dibeli di "pembukaan" 25 Agu yang tidak pernah ada, dan hari ke-N emiten itu maju satu dari emiten lain yang dibeli di sesi yang sama |
| Bar hari ini | Dibuang sebelum 16:15 WIB | Sama dengan screener: penutupan sementara di tengah sesi bukan penutupan |
| Hari ke-0 | Penutupan hari beli itu sendiri | Hampir selalu negatif tipis: itu ongkos masuknya, bukan kerugian pasar |
| Pick ulang | Tidak dihitung sebagai posisi baru | Saham yang muncul lagi selagi posisi sebelumnya masih dipegang (dibeli ≤ 21 hari bursa lalu). Orang yang mengikuti daftarnya membeli sekali, bukan tiap malam. Barisnya tetap ada di `winrate.csv` dengan `Ulang = Ya` |

### Pembanding: IHSG dan saham acak

Winrate sendirian tidak menjawab apa-apa. Pada 11 Agu – 8 Sep 2026 winrate hari ke-5 daftar swing 67% — tapi IHSG naik 6,5% di periode yang sama, dan hampir semua saham ikut naik. Karena itu tiap posisi dibandingkan dengan dua hal yang dibeli di **pembukaan sesi yang sama, dengan biaya yang sama**:

- **IHSG** — pasar secara umum, tertimbang kapitalisasi (didominasi bank dan saham raksasa).
- **Saham acak** — rata-rata sederhana seluruh emiten di `hasil/semua.csv` yang pada malam screening punya nilai transaksi 20 hari ≥ Rp5 miliar, yaitu syarat likuiditas daftar swing itu sendiri. Biasanya 170-an emiten. Ini pembanding yang jujur: kalau daftar swing tidak mengalahkannya, labanya cuma ikut pasar dan pemilihan sahamnya tidak menambah apa-apa.

Biaya sengaja ikut dikenakan ke pembanding, supaya daftar yang sama sekali tidak lebih pintar dari pasar keluar dengan selisih ≈ 0, bukan −0,4% hanya karena pembandingnya dibeli gratis. Kalau emiten likuid yang dapat harga malam itu kurang dari 30, kolom saham acak dikosongkan alih-alih diisi rata-rata segelintir emiten.

Yang dibaca: kolom `Selisih%` (laba posisi dikurangi saham acak) dan `MenangVsAcak%` (porsi posisi yang mengalahkan saham acak). Daftar tanpa kemampuan memilih keluar di sekitar 0% dan 50%, berapa pun winrate-nya. Per 10 Sep 2026: selisih hari ke-5 −0,19%, hari ke-10 +0,64%, hari ke-15 −0,02% — belum ada keunggulan. Uji ulang aturan yang sama ke April 2024 – September 2026 (7.500-an sinyal) memberi kesimpulan yang sama.

`winrate_pembanding.csv` berisi satu baris per tanggal beli, bukan per posisi — semua pick yang dibeli di sesi yang sama berbagi pembanding yang sama persis. Kolom `IHSGdiAtasMA50` mencatat kondisi pasar pada malam screening; di halaman winrate itu jadi filter untuk memeriksa aturan [kondisi pasar](#kondisi-pasar-ihsg-vs-ma50) dengan data yang benar-benar terjadi.

Bagian yang paling gampang salah adalah harga beli. Memakai penutupan hari screening berarti memberi simulasinya kemampuan melihat masa depan sebesar satu hari — dan pada saham yang lolos justru karena volumenya masuk hari itu, satu hari adalah bagian terbesar kenaikannya. Winrate-nya akan terlihat jauh lebih bagus daripada yang bisa dicapai siapa pun.

### Arsip pick, dan dari mana datanya

Uji ini butuh catatan pick harian, sementara `hasil/swing.csv` ditimpa tiap malam. Karena itu ada `hasil/riwayat_swing.csv` yang hanya **bertambah**: sekali sebuah pick tercatat, ia tidak pernah dihapus meski daftar hari ini sudah tidak memuatnya. Justru itu intinya — yang diuji adalah keputusan yang diambil malam itu, bukan daftar yang berlaku sekarang.

Isi awalnya tidak menunggu sebulan: tiap run malam sejak Agustus 2026 sudah meng-commit `hasil/swing.csv`, jadi riwayat commit-nya adalah catatan pick yang lengkap. `--dari-git` membongkarnya sekali ke arsip. Di GitHub Actions checkout-nya dangkal (`fetch-depth: 1`) sehingga flag itu tidak menemukan apa-apa di sana — makanya arsipnya di-commit ke repo, dan run malam cukup menambahinya.

### Yang belum dijawabnya

- **Sampelnya menyusut ke kanan.** Tiap hari ke-N hanya menghitung posisi yang benar-benar sudah sampai ke situ, jadi winrate hari ke-21 selalu punya sampel jauh lebih sedikit daripada hari ke-1. Bacalah bersama kolom `Posisi`, jangan sendirian.
- **Total rupiah bukan satu portofolio.** Tiap posisi punya modalnya sendiri, jadi total rupiahnya adalah jumlah seluruh posisi yang pernah dibuka, bukan hasil satu portofolio Rp 10 juta.
- **Universe saham acak adalah daftar hari ini.** Emiten yang sudah delisting tidak ikut. Untuk jendela sebulan pengaruhnya kecil.
- **Slippage, antrean order, dan auto reject diabaikan.** Semua order diasumsikan terisi persis di harga pembukaan.

Matematikanya diuji terhadap harga buatan yang jawabannya sudah diketahui: `python scripts/uji_winrate.py`. Uji itu sengaja tidak menyentuh jaringan — uji yang hasilnya berubah tiap hari tidak bisa memvonis apa-apa.

### Hitung ulang tanpa run malam

Workflow **Uji Winrate Swing** (`.github/workflows/uji-winrate.yml`) menghitung ulang uji ini saja, tanpa screening 400 emiten yang makan ~20 menit: tab **Actions → Uji Winrate Swing → Run workflow**. Ada empat input — daftar (swing/tren), bongkar riwayat git, modal per posisi, dan panjang jendela — jadi parameter lain bisa dicoba tanpa mengubah run malam.

### Uji Paralel Swing + Skor ≥ 70

Dugaan yang diuji: pick swing dengan Skor fundamental rendah jauh lebih buruk, jadi daftar swing yang disaring Skor ≥ 70 seharusnya lebih baik. Dugaan ini lahir dari data Agu–Des 2026 (157 posisi genap 21 hari): Skor ≤ 60 rata-rata −6,3 poin vs saham acak, Skor ≥ 70 sekitar 8 poin lebih baik daripada di bawah 70. Tapi pola yang sama muncul di **seluruh** saham likuid (bukan khas daftar swing), sebagian besar terjadi saat IHSG di bawah MA50 — kondisi yang sudah dilarang aturan pasar — dan saat IHSG di atas MA50 bedanya cuma sekitar 1 poin (39 vs 39 posisi). Ambang 80 tidak terbukti lebih baik dari 70.

Karena dugaannya lahir dari data itu sendiri, mengujinya lagi di data yang sama tidak membuktikan apa-apa. Jadi sejak 30 Des 2026 run malam menulis `hasil/swing70.csv` (aturan `swing.csv` yang sama ditambah `--min-skor 70`, dijalankan atas tabel lengkap `semua.csv` supaya Skor-nya sama persis dengan di `swing.csv`) dan mengujinya dengan aturan winrate yang sama persis (`uji_winrate.py --daftar swing70`), dengan arsip sendiri `hasil/riwayat_swing70.csv` yang **sengaja tidak diisi mundur**. Daftar swing, SMC, broker, dan dashboard utama tidak berubah. Hasilnya di halaman winrate, pilihan **Swing + Skor ≥ 70** (`winrate.html?daftar=swing70`).

Ambang keputusan, ditulis sebelum datanya ada:

- sekitar **200 posisi genap 21 hari** di daftar ini (simpangan baku selisih vs saham acak per posisi ±18 poin; 200 cukup untuk selisih 5 poin, selisih 3 poin butuh ±580),
- sebagian besar dibeli saat **IHSG di atas MA50**,
- selisih vs saham acak minimal **5 poin lebih baik** daripada Daftar Swing pada tanggal screening yang sama.

Sebelum ketiganya terpenuhi, angka di halaman itu bukan alasan mengubah daftar swing. Uji mundur ke sebelum Agustus 2026 butuh laporan keuangan historis sesuai tanggal terbitnya, yang tidak ada di cache Yahoo repo ini.

## Kondisi Pasar (IHSG vs MA50)

Dashboard utama punya satu bilah di bawah judul: **IHSG di atas atau di bawah MA50-nya**, per penutupan terakhir. Aturannya mekanis — posisi swing baru hanya dibuka saat IHSG di atas MA50; posisi yang sudah dipegang tidak ikut disuruh keluar.

Ini satu-satunya aturan yang dalam uji ulang April 2024 – Desember 2026 konsisten memperbaiki hasil daftar swing. Alternatifnya — follow-through day, distribution day, dan breadth — sudah diuji ulang dengan cara yang sama dan tidak ada yang jelas lebih baik ([angkanya](#uji-ulang-filter-pasar-uji_ulang_pasarpy)). Uji ulangnya menerapkan aturan `swing.csv` (RSI ≤ 65, di atas MA200, VolSpike ≥ 1,2, nilai transaksi ≥ Rp5 miliar) ke histori harga universe hari ini:

| | Tanpa filter pasar | Hanya beli saat IHSG > MA50 |
|---|---|---|
| Simulasi portofolio 10 posisi, tahan 21 hari: kerugian terdalam | −52% | −22% |
| Keunggulan per sinyal vs saham likuid acak | ≈ 0% | ≈ 0% |

Baris kedua penting: filter ini **tidak membuat pemilihan sahamnya lebih pintar**. Yang ia lakukan adalah menahan pembelian selama pasar sedang jatuh — terutama Januari–Juni 2026, ketika IHSG turun dari 9.135 ke 5.342 dan rata-rata posisi swing yang dibuka di semester itu rugi 9,5% dalam sebulan. MA200 ikut ditampilkan sebagai konteks: di atas MA50 tapi di bawah MA200 berarti pemulihan, belum tren naik jangka panjang.

Angkanya ditulis `screener.py --output-pasar hasil/pasar.json` di langkah pertama run malam. Bar terakhir `^JKSE` dari Yahoo sering datang dengan penutupan kosong sampai berjam-jam sesudah bursa tutup, sehingga IHSG dulu tertinggal sehari dari data saham (6 dari 21 run sejak 27 Nov 2026). Sekarang penutupan itu diisi dari metadata chart Yahoo (`regularMarketPrice`) — hanya bila waktunya sudah lewat 15:49 WIB pada hari kerja dan sesinya sudah final, dan tidak pernah menimpa penutupan yang sudah ada (`isi_close_terakhir` di `screener.py`; perlakuan yang sama berlaku untuk tiap emiten). Kalau request IHSG gagal, screening tetap jalan dan berkas lamanya dibiarkan; dashboard membandingkan tanggalnya dengan waktu run dan menandai bilahnya "belum diperbarui" bila tertinggal lebih dari 4 hari.

Uji ulang itu punya batas yang perlu diingat: universe-nya daftar emiten **hari ini**, jadi emiten yang dulu kecil lalu naik kencang ikut terhitung (bias survivorship) — angka absolutnya terlalu bagus, perbandingan antar-aturannya lebih bisa dipegang. Aturan ini juga baru diuji di satu siklus pasar. Halaman winrate punya filter "Dipilih saat IHSG > / < MA50" untuk memeriksanya terus dengan pick yang benar-benar terjadi.

## Breadth Pasar

Baris kedua bilah kondisi pasar di dashboard menjawab yang tidak dijawab IHSG: **berapa persen saham yang trennya ikut naik**. IHSG tertimbang kapitalisasi dan didominasi segelintir bank dan saham raksasa — IHSG bisa di atas MA50 sementara mayoritas saham masih turun, atau sebaliknya.

| Angka | Arti |
|---|---|
| `DiAtasMA50%` / `DiAtasMA200%` | Persentase saham likuid yang penutupannya di atas MA50 / MA200-nya sendiri |
| `TinggiBaru` / `RendahBaru` | Jumlah saham likuid yang mencetak penutupan tertinggi / terendah 52 minggu hari itu |
| `Emiten` | Jumlah saham likuid hari itu — penyebut persentasenya |

"Likuid" = nilai transaksi rata-rata 20 hari ≥ Rp5 miliar **pada tanggal itu** (bukan hari ini), syarat yang sama dengan daftar swing dan pembanding saham acak di uji winrate; biasanya 150–200 emiten. Saham tidur sengaja tidak dihitung: ratusan saham yang tidak bergerak akan menenggelamkan angkanya.

Dihitung `screener.py --output-breadth hasil/breadth.csv` dari histori 2 tahun yang memang sudah ditarik untuk screening — tidak ada request tambahan. Berkasnya berisi satu baris per hari bursa; tiap malam tanggal yang masih tercakup histori dihitung ulang, tanggal yang lebih tua dibiarkan, jadi catatannya terus memanjang. Bar "libur" dari Yahoo (volume 0) dibuang, dan tanggal dengan kurang dari 30 emiten likuid tidak ditulis. Dashboard menampilkan angka terakhir plus `DiAtasMA50%` 20 hari bursa sebelumnya supaya arahnya terbaca.

Batasnya sama dengan uji ulang filter IHSG: universe-nya daftar emiten **hari ini**, jadi angka masa lalu ikut terkena bias survivorship. Dan ini **bukan aturan beli** — konteks. "Beli hanya saat > 50% saham likuid di atas MA50" sudah [diuji ulang](#uji-ulang-filter-pasar-uji_ulang_pasarpy): sebagai pengganti MA50 hasilnya jauh lebih buruk, sebagai pelengkap perbaikannya masih di dalam derau.

## Distribution Day & Follow-Through Day

Baris ketiga bilah kondisi pasar membaca IHSG dengan metode William O'Neil — dari harga **dan volume**. Angkanya ditulis `screener.py` ke `hasil/pasar.json` (kunci `distribusi` dan `ftd`) di langkah yang sama dengan MA50; logikanya di `hitung_dd_ftd()`.

| | Aturan |
|---|---|
| Distribution day (DD) | IHSG menutup turun ≥ 0,2% dengan volume lebih tinggi dari hari sebelumnya |
| DD gugur | Sesudah 25 sesi (hari DD = sesi ke-1), atau begitu IHSG **menutup** ≥ 5% di atas penutupan hari DD. Yang gugur tidak hidup lagi |
| Tekanan jual berat | ≥ 5 DD aktif |
| Titik terendah baru | Low di bawah Low terendah 25 sesi sebelumnya. Keadaan jadi KOREKSI dan hitungan rally diulang |
| Hari ke-1 rally | Sesi pertama sesudah titik terendah yang menutup di atas penutupan sebelumnya |
| Follow-through day (FTD) | Hari ke-4 s.d. ke-7 rally, IHSG naik ≥ 1,25% dengan volume lebih tinggi dari hari sebelumnya. Keadaan jadi NAIK sampai ada titik terendah baru |
| Rally batal | Titik terendahnya ditembus — itu sendiri titik terendah baru, jadi hitungannya mulai lagi dari sana |
| Lewat hari ke-7 tanpa FTD | Percobaan habis; menunggu titik terendah baru |

O'Neil sendiri tidak mendefinisikan "titik terendah baru" atau "pasar dalam koreksi" secara mekanis; jendela 25 sesi di sini adalah pilihan, disamakan dengan umur DD.

**Volume ^JKSE diperiksa dulu** sebelum fitur ini ditulis (Actions, 16 Nov 2026): 745 bar harian sejak Oktober 2023, tidak ada yang kosong atau nol kecuali bar sesi berjalan (Close kosong, volume 0 — Yahoo mengirimnya bahkan sesudah bursa tutup, jadi dibuang eksplisit). Median volume per bulan 130–555 juta, rasio volume hari ini/kemarin di kuantil 1%–99% cuma 0,53–1,86, tanpa lompatan satuan. Besarnya tampaknya dalam lot, bukan lembar; untuk aturan ini yang penting hanya konsisten antar-hari. `uji_ulang_pasar.py` berhenti dengan galat bila volume IHSG kurang dari 95% terisi — tidak diganti proksi.

Keadaan per 29 Des 2026 di data uji ulang: keadaan NAIK sejak FTD 12 November berakhir 15 Desember (KOREKSI), percobaan rally baru sudah di hari ke-6 dari titik terendah 17 Desember tanpa FTD, 7 DD masih aktif, IHSG di bawah MA50. Ini **konteks, bukan aturan beli** — lihat uji ulangnya di bawah.

## Uji Ulang Filter Pasar (`uji_ulang_pasar.py`)

Pertanyaannya: **apakah "boleh beli sejak FTD", "tahan bila DD ≥ 5", atau breadth memperbaiki aturan IHSG > MA50 untuk daftar swing?** Aturan sinyal, simulasi per sinyal, dan portofolio 10 posisi sama persis dengan [uji ulang Tren vs Swing](#uji-ulang-tren-vs-swing-uji_ulang_trenpy) (fungsinya dipakai ulang); yang diganti hanya filter pasarnya, dibaca pada penutupan malam sinyal. Periode sinyal 1 April 2024 – 29 Desember 2026 (653 hari bursa), 402 emiten, 20 urutan acak per portofolio.

```bash
python uji_ulang_pasar.py                         # tarik harga dari Yahoo
python uji_ulang_pasar.py --harga-csv harga.csv   # tanpa jaringan
python scripts/uji_pasar.py                       # uji offline, data buatan
```

Dijalankan di **Actions → Uji Ulang Filter Pasar → Run workflow** (`.github/workflows/uji-ulang-pasar.yml`); hasilnya di [`hasil/uji_ulang_pasar.md`](hasil/uji_ulang_pasar.md) dan `hasil/uji_ulang_pasar_*.{csv,json}`. Breadth dihitung ulang dengan `hitung_breadth()` dari harga yang sama, karena `hasil/breadth.csv` baru terisi MA50-nya Februari 2025; di 426 tanggal yang tumpang tindih selisihnya rata-rata 0,05 poin dan sisinya terhadap 50% sama di semua tanggal.

**Kriteria "jelas lebih baik dari MA50"**, ditetapkan sebelum melihat angka: drawdown median lebih dangkal dengan rentang antar-urutan yang tidak tumpang tindih, **dan** total hasil tidak lebih rendah. Filter yang lebih sering menahan beli hampir pasti memangkas drawdown — karena itu kolom `HariBoleh%` dan baris saham acak ikut dibaca.

"FTD tanpa batas" adalah varian yang mengakui FTD di hari ke-4 rally **dan sesudahnya** (praktik IBD), bukan hanya hari ke-4–7; percobaan rally baru habis kalau titik terendahnya ditembus. Lihat [kelemahan FTD versi ini](#kelemahan-ftd-versi-ini--penting-dibaca) untuk alasan varian ini diuji.

### Portofolio 10 posisi, tahan 21 hari bursa

| Filter | Hari boleh beli | Swing: drawdown | Swing: total | Acak: drawdown | Acak: total |
|---|---|---|---|---|---|
| Tanpa filter | 100% | −52,5% (−58 … −48) | −13% | −55,4% | −12% |
| **IHSG > MA50** (aturan sekarang) | 47% | **−22,1%** (−27 … −15) | **+81%** (+52 … +210) | −22,8% | +42% |
| Sejak FTD | 23% | −34,7% (−43 … −27) | −27% | −41,2% | −29% |
| IHSG > MA50 & sejak FTD | 11% | −7,6% (−8 … −6) | +35% (+25 … +43) | −8,6% | +9% |
| Sejak FTD tanpa batas | 52% | −46,7% (−59 … −36) | −31% | −44,3% | −19% |
| IHSG > MA50 & FTD tanpa batas | 34% | −25,2% (−31 … −18) | +36% (+1 … +72) | −20,9% | +43% |
| DD aktif < 5 | 61% | −46,5% (−57 … −39) | −38% | −41,8% | −2% |
| IHSG > MA50 & DD < 5 | 37% | −24,5% (−33 … −15) | +33% (+8 … +50) | −19,6% | +40% |
| Breadth > 50% | 52% | −44,4% (−53 … −33) | +10% | −51,4% | −14% |
| IHSG > MA50 & breadth > 50% | 46% | −20,0% (−33 … −13) | +112% (+61 … +177) | −22,7% | +60% |

Median 20 urutan acak, rentang min–maks dalam kurung. IHSG beli-dan-tahan: −29,8%, drawdown −46,3%.

### Per sinyal, hari bursa ke-21 (selisih vs saham likuid acak)

| Filter | Posisi | Selisih | ± SE | Median selisih | Mengalahkan acak |
|---|---|---|---|---|---|
| Tanpa filter | 1.861 | −0,49% | 0,61 | −2,86% | 39% |
| IHSG > MA50 | 1.181 | +0,04% | 0,68 | −3,33% | 38% |
| Sejak FTD | 384 | +1,06% | 1,53 | −0,68% | 46% |
| IHSG > MA50 & sejak FTD | 176 | +2,70% | 1,98 | +0,18% | 51% |
| Sejak FTD tanpa batas | 1.219 | −0,57% | 0,78 | −3,28% | 38% |
| IHSG > MA50 & FTD tanpa batas | 874 | −0,05% | 0,90 | −3,77% | 37% |
| DD aktif < 5 | 1.376 | +0,13% | 0,72 | −2,91% | 39% |
| IHSG > MA50 & DD < 5 | 947 | +0,44% | 0,86 | −3,17% | 38% |
| Breadth > 50% | 1.315 | −0,38% | 0,90 | −3,45% | 38% |
| IHSG > MA50 & breadth > 50% | 1.126 | +0,10% | 0,69 | −3,40% | 38% |

### Cara membacanya

1. **Tidak ada yang jelas lebih baik dari MA50.** Tidak satu pun lolos kriteria di atas, termasuk FTD tanpa batas. MA50 tetap aturan beli; DD, FTD, dan breadth hanya ditampilkan sebagai konteks.
2. **Sebagai pengganti MA50, semuanya lebih buruk.** FTD sendirian (−34,7%, total −27%), FTD tanpa batas sendirian (−46,7%, −31%), DD < 5 sendirian (−46,5%, −38%), breadth sendirian (−44,4%, +10%) — semuanya drawdown lebih dalam *dan* hasil lebih rendah.
3. **"Tahan bila DD ≥ 5" di atas MA50 justru memperburuk:** drawdown sedikit lebih dalam (−24,5% vs −22,1%), total turun dari +81% ke +33%. DD ≥ 5 terjadi di 39% hari bursa — terlalu sering untuk jadi penanda bahaya di IHSG; ia juga menahan beli di reli.
4. **MA50 + FTD memangkas drawdown ke −7,6%, tapi dengan cara yang murah:** beli hanya diizinkan di 11% hari bursa, total hasil turun ke +35% (CAGR 11,5% vs 24,1%), dan portofolio saham acak dengan filter yang sama juga turun ke −8,6%. Itu efek "jarang di pasar", bukan pembacaan yang lebih tajam. Selisih per sinyalnya +2,70% ± 1,98 — sekitar 1,4 SE, 176 posisi dari 57 tanggal beli, belum bisa dibedakan dari nol. Per satuan drawdown (CAGR/drawdown 1,51 vs 1,09) ia sekarang lebih baik dari MA50 saja, tapi angka itu bertumpu pada median 40 transaksi portofolio dalam hampir tiga tahun — terlalu sedikit untuk dipegang.
5. **MA50 + FTD tanpa batas kalah dari MA50 saja di dua-duanya:** drawdown tidak membaik (−25,2% vs −22,1%, rentangnya tumpang tindih), total turun dari +81% ke +36%. Varian ini memang menangkap sebagian besar reli 2025 (lihat di bawah), tapi menambah satu FTD palsu di tengah kejatuhan 2026, dan di atas MA50 ia terutama memotong hari beli (34% vs 47%) yang ternyata menguntungkan.
6. **MA50 + breadth > 50% paling mendekati:** drawdown −20,0% vs −22,1% dengan total lebih tinggi (+112% vs +81%), dan beli diizinkan di 46% vs 47% hari. Tapi rentang antar-urutannya tumpang tindih lebar (−33…−13 vs −27…−15), dan pada saham acak drawdown-nya praktis sama (−22,7% vs −22,8%). Arahnya menarik, besarnya masih di dalam derau satu siklus pasar.
7. **Tidak ada filter yang membuat pemilihan sahamnya lebih pintar.** Median selisih per sinyal negatif di semua filter kecuali MA50 + FTD (+0,18%, praktis nol); temuan lama (daftar swing ≈ saham acak) tidak berubah.

### Kelemahan FTD versi ini — penting dibaca

Dengan aturan "FTD hanya di hari ke-4–7, sesudah itu tunggu titik terendah baru", IHSG cuma berkeadaan NAIK 22,8% dari periode uji, dalam enam blok: 28 Jun – 2 Agu 2024, 25–28 Nov 2024, 17–26 Feb 2025, 1–29 Apr 2026, 12 Jun – 21 Sep 2026, dan 12 Nov – 14 Des 2026. **Seluruh reli Mei 2025 – Januari 2026 (IHSG ±6.500 → 9.135) terlewat**: percobaan rally sesudah titik terendah awal April 2025 habis di hari ke-7 (21 April) tanpa hari yang naik ≥ 1,25% bervolume lebih tinggi; satu percobaan lagi (24 Juni – 3 Juli 2025) juga habis tanpa FTD; sesudah itu IHSG naik sampai puncaknya 20 Januari 2026 tanpa mencetak titik terendah 25 sesi yang baru — jadi tidak ada percobaan rally untuk dihitung.

**Varian tanpa batas hari ke-7 (diuji 18 Nov 2026)** — praktik IBD, yang masih mengakui FTD sesudah hari ke-7 — memperbaiki persis kelemahan itu: FTD naik dari 6 ke 11 kali dan keadaan NAIK dari 22,8% ke 51,8% hari bursa. Reli 2025 sebagian besar tertangkap: 22 Apr – 20 Jun 2025 (IHSG +5,6%) dan 12 Agu 2025 – 27 Jan 2026 (+15,3%). Tapi ia juga menyalakan FTD 11 Februari 2026, di tengah kejatuhan IHSG dari 9.135 (20 Januari) ke ±5.300 (keadaan NAIK sampai 6 Maret, IHSG 8.291 → 7.586, −8,5%), plus dua FTD lain (15 Mei 2024 dan 15 Januari 2025) yang hanya bertahan 2–3 minggu dengan IHSG sedikit turun. Hasil akhirnya [di tabel di atas](#portofolio-10-posisi-tahan-21-hari-bursa): sendirian lebih buruk dari FTD lama, dan di atas MA50 lebih buruk dari MA50 saja. Jadi angka "sejak FTD" yang buruk bukan semata akibat batas hari ke-7; di IHSG periode ini, FTD dalam kedua versinya tidak menambah apa pun di atas MA50.

Batas lain sama dengan uji ulang Tren vs Swing: bias survivorship (universe hari ini), satu siklus pasar, portofolio tanpa pembulatan lot. Matematikanya — DD, umur 25 sesi, gugur 5%, hari rally, FTD, tembus titik terendah, tanpa look-ahead, dan filter gabungan = irisan — diuji terhadap deret buatan di `scripts/uji_pasar.py`.

## Trend Template & Relative Strength (RS)

Uji winrate menunjukkan daftar swing tidak lebih baik dari saham likuid acak: "di atas MA200, RSI belum tinggi, volume masuk" menjaring separuh pasar saat pasar naik. Dua kolom ini mengajukan pertanyaan yang lain — apakah sahamnya sedang dalam tren naik yang tertata, **dan** termasuk yang paling kuat dibanding seluruh universe.

**RS (1–99)** — peringkat persentil kenaikan harga tertimbang terhadap seluruh emiten yang dipantau: `0,4 × naik 3 bulan + 0,2 × naik 6 bulan + 0,2 × naik 9 bulan + 0,2 × naik 12 bulan`. Kuartal terakhir dihitung dobel; ini pendekatan publik yang lazim untuk RS Rating IBD (rumus aslinya tertutup). RS 85 = lebih kuat dari 85% universe. Dihitung sekali saat menarik data, terhadap universe penuh — `--dari-csv` memakai angka dari CSV, bukan menghitung ulang terhadap tabel yang mungkin sudah tersaring. Kosong untuk emiten yang historinya belum setahun, atau bila universe kurang dari 30 emiten.

**TT (0–8)** — jumlah syarat Trend Template Mark Minervini yang terpenuhi:

| # | Syarat |
|---|---|
| 1 | Harga di atas MA150 dan MA200 |
| 2 | MA150 di atas MA200 |
| 3 | MA200 naik — lebih tinggi dari MA200 22 hari bursa lalu |
| 4 | MA50 di atas MA150 dan MA200 |
| 5 | Harga di atas MA50 |
| 6 | Harga minimal 30% di atas penutupan terendah 52 minggu |
| 7 | Harga paling jauh 25% di bawah penutupan tertinggi 52 minggu |
| 8 | RS ≥ 70 |

TT ditulis sebagai hitungan, bukan ya/tidak: 7 dari 8 (sering cuma RS yang kurang, atau baru turun dari puncak) layak masuk daftar pantau. Seperti Status, TT dihitung ulang tiap run dari kolom-kolom bahannya (`MA150`, `MA200Lalu`, `Tinggi52`, `Rendah52`, `RS`) yang ikut disimpan di CSV. Tinggi/rendah 52 minggu memakai **harga penutupan**, bukan high/low intraday, dan jendela waktunya hari kalender (3/6/9/12 bulan, 365 hari) — setahun IDX bukan persis 252 hari bursa. Karena itu histori yang ditarik sekarang 2 tahun, bukan 1.

Run malam menulis `hasil/tren.csv` (TT = 8 dan nilai transaksi ≥ Rp5 miliar) dan dashboard menampilkannya di tab **Tren**. Saat pasar sedang turun, tab ini wajar kosong — memang hampir tidak ada saham yang trennya tertata.

⚠️ **Ini hipotesis, belum terbukti dengan pick nyata.** Trend Template dan RS populer di pasar AS. Di IDX ia diuji dua cara: dengan pick nyata lewat `uji_winrate.py --daftar tren` (sampelnya baru mulai terkumpul), dan dengan [uji ulang historis](#uji-ulang-tren-vs-swing-uji_ulang_trenpy) April 2024 – sekarang. Daftar swing tetap memakai aturan lamanya. Matematikanya diuji terhadap harga buatan: `python scripts/uji_tren.py`.

## Uji Ulang Tren vs Swing (`uji_ulang_tren.py`)

Pertanyaannya: **apakah daftar Tren lebih baik dari daftar swing, dan dari saham likuid acak?** Pick nyata `tren.csv` baru terkumpul sejak November 2026, jadi jawaban sementara datang dari uji ulang: aturan yang sama diterapkan ke histori harga universe hari ini, **1 April 2024 – 29 Desember 2026** (653 hari bursa, 402 emiten), seolah screening malam sudah berjalan sejak itu.

```bash
python uji_ulang_tren.py                          # tarik harga dari Yahoo (~2 menit)
python uji_ulang_tren.py --harga-csv harga.csv    # tanpa jaringan
python scripts/uji_ulang_tren.py                  # uji matematikanya, harga buatan
```

Karena butuh Yahoo, ia dijalankan di **Actions → Uji Ulang Tren vs Swing → Run workflow** (`.github/workflows/uji-ulang-tren.yml`), yang meng-commit hasilnya ke `hasil/uji_ulang_tren*.{csv,json,md}` dan menyimpan harga yang ditarik sebagai artifact run. Ringkasan lengkapnya ada di [`hasil/uji_ulang_tren.md`](hasil/uji_ulang_tren.md).

**Yang dibandingkan** — empat aturan, semuanya dengan nilai transaksi ≥ Rp5 miliar, masing-masing dengan dan tanpa filter IHSG > MA50 (dibaca di penutupan malam sinyal):

| Kode | Aturan |
|---|---|
| swing | Aturan `swing.csv`: RSI ≤ 65, harga > MA200, VolSpike ≥ 1,2 |
| tt8 | Trend Template 8/8 (aturan `tren.csv`) |
| tt7 | Trend Template ≥ 7 |
| rs80 | RS ≥ 80 saja |

**Cara menghitungnya.** Per sinyal: fungsi `simulasi()` dan `pembanding()` dari `uji_winrate.py` dipakai apa adanya — beli di pembukaan sesi berikutnya, modal tetap, biaya 0,15% + 0,25%, pick ulang tidak dihitung, dibandingkan dengan rata-rata saham likuid yang dibeli di sesi yang sama. Per portofolio: 10 slot, tiap posisi baru 1/10 ekuitas, tahan 21 hari bursa; saat sinyal lebih banyak dari slot kosong urutannya diacak, diulang 20 kali, dan yang dilaporkan median beserta rentangnya. Indikator tiap tanggal dihitung hanya dari bar sampai tanggal itu, dan RS diperingkat terhadap universe **pada tanggal itu** (emiten yang belum punya histori setahun tidak ikut; yang sedang disuspensi ikut dengan bar terakhirnya). Uji offline mencocokkan tiap angka — MA, RSI, VolSpike, nilai transaksi, 52 minggu, RS, TT — dengan fungsi `screener.py` yang dijalankan atas histori yang dipotong di tanggal itu, dan memeriksa bahwa mengubah harga masa depan tidak menggeser satu pun angka masa lalu.

### Hasilnya: per sinyal, hari bursa ke-21

| Aturan | Filter | Posisi | Selisih vs acak | ± SE | Median selisih | Pangkas 5% | Tanpa 10 emiten teratas | Mengalahkan acak |
|---|---|---|---|---|---|---|---|---|
| swing | — | 1.861 | −0,49% | 0,61 | −2,86% | −2,08% | −1,50% | 39% |
| swing | IHSG > MA50 | 1.181 | +0,04% | 0,68 | −3,33% | −2,16% | −1,50% | 38% |
| tt8 | — | 1.046 | **+3,09%** | 0,93 | −2,37% | +0,02% | +0,75% | 44% |
| tt8 | IHSG > MA50 | 733 | **+4,86%** | 1,88 | −2,46% | +1,27% | +1,55% | 45% |
| tt7 | — | 1.603 | +2,21% | 0,66 | −2,70% | −0,45% | +0,69% | 43% |
| tt7 | IHSG > MA50 | 1.137 | +3,13% | 1,19 | −2,67% | +0,16% | +0,86% | 43% |
| rs80 | — | 1.457 | +2,85% | 0,91 | −1,85% | +0,06% | +1,18% | 45% |
| rs80 | IHSG > MA50 | 945 | +4,79% | 2,17 | −2,11% | +1,27% | +2,17% | 46% |

SE = galat baku yang dihitung per tanggal beli (pick di sesi yang sama bergerak bersama, jadi bukan sampel bebas). "Pangkas 5%" membuang 5% posisi teratas dan terbawah; "tanpa 10 emiten teratas" membuang semua posisi dari 10 emiten penyumbang selisih terbesar. Di hari ke-5 dan ke-10 polanya sama, lebih kecil: tt8 +0,94% dan +1,93%, swing −0,19% dan −0,06%.

### Hasilnya: portofolio 10 posisi

| Aturan | Drawdown terdalam, tanpa filter | Drawdown terdalam, IHSG > MA50 | Total hasil, IHSG > MA50 |
|---|---|---|---|
| swing | −52% | **−22%** | +81% (+52 … +210) |
| tt8 | −51% | −31% | +193% (+44 … +401) |
| tt7 | −53% | −26% | +166% (+47 … +379) |
| rs80 | −64% | −35% | +200% (+67 … +561) |
| saham likuid acak | −55% | −23% | +42% (−3 … +121) |
| IHSG beli-dan-tahan | −46% | | −30% (total, tanpa filter) |

Median 20 urutan acak; angka dalam kurung rentang min–maks.

### Cara membacanya

1. **Dibanding swing: ya, Tren lebih baik.** Di setiap ukuran — rata-rata, pangkas 5%, tanpa 10 emiten teratas — tt8 di atas swing, dengan atau tanpa filter. Swing sendiri kembali terkonfirmasi tidak punya kemampuan memilih (selisih ≈ 0, mediannya justru −3%), sama dengan uji ulang sebelumnya.
2. **Dibanding saham acak: belum terbukti.** Rata-rata selisih tt8 +3,1% (sekitar 3,3 SE dari nol) terlihat kuat, tapi **median pick-nya tetap kalah −2,4%** dan hanya 44% posisi mengalahkan saham acak. Keunggulannya datang dari ekor kanan: 10 emiten (BUVA, WIFI, JARR, INDS, INET, MLPT, NATO, PTRO, RMKE, FPNI) menyumbang ±77% total selisih tt8. Buang 5% posisi ekstrem dan selisihnya jadi +0,02%. Itu bukan otomatis cacat — strategi momentum memang hidup dari sedikit pemenang besar — tapi justru ekor kanan inilah yang paling terkena bias survivorship (lihat di bawah).
3. **Tidak konsisten antar-periode.** Selisih tt8 per semester (tanpa filter): 2024-S1 −2,7%, 2024-S2 +3,2%, 2025-S1 +2,3%, **2025-S2 +7,7%**, 2026-S1 −3,1%, 2026-S2 +4,6%. Satu semester reli menyumbang sebagian besar hasilnya.
4. **Tren tidak melindungi dari pasar turun.** Tanpa filter, semua daftar — termasuk saham acak — jatuh −51% s.d. −64%. Dengan filter IHSG > MA50, drawdown Tren (−31%) justru **lebih dalam** daripada swing (−22%) dan saham acak (−23%); RS ≥ 80 paling dalam (−35%). Total hasilnya lebih tinggi, tapi rentang antar-urutannya sangat lebar.
5. **Filter IHSG > MA50 tetap aturan yang paling berpengaruh**, di semua daftar: drawdown kira-kira separuhnya.
6. **TT 8/8 tidak lebih baik dari RS ≥ 80 saja.** Syarat MA-nya hampir tidak menambah apa-apa di atas RS; TT ≥ 7 lebih lemah dari keduanya.

**Kesimpulan:** belum ada alasan mengganti aturan `swing.csv` dengan Trend Template. Tren mengalahkan swing, tapi keunggulannya terhadap saham acak bertumpu pada segelintir saham yang meledak, terkonsentrasi di satu semester, dan disertai drawdown yang lebih dalam. Yang menentukan sekarang adalah pick nyata: `uji_winrate.py --daftar tren` terus mengumpulkannya tiap malam.

### ⚠️ Bias survivorship — kenapa angka ini terlalu bagus

Universe-nya daftar emiten **hari ini**: 400 emiten terbesar per hari ini (`tickers/idx.txt`) plus daftar kurasi. Emiten yang dulu naik lalu ambruk, mengecil, atau delisting tidak ada di data. Akibatnya:

- **Angka absolut terlalu bagus.** Contoh paling jelas: portofolio saham likuid acak dengan filter IHSG menghasilkan +42%, sementara IHSG sendiri −30% di periode yang sama. Sebagian besar selisih itu adalah bias universe, bukan kepintaran.
- **Aturan momentum terkena paling parah.** TT dan RS membeli saham yang sedang naik kencang. Saham yang naik ratusan persen lalu bertahan besar ada di universe hari ini *karena* kenaikan itu — dan merekalah 10 penyumbang terbesar di atas. Saham yang naik kencang lalu ambruk keluar dari 400 terbesar dan hilang dari data, padahal Tren juga akan membelinya.
- **Kolom selisih hanya menghapus sebagian.** Saham acak diambil dari universe yang sama sehingga ikut menikmati bias itu, tapi tidak sebesar daftar yang justru menyaring saham terkuat.

Batas lain: uji ini satu siklus pasar (reli 2025, kejatuhan Januari–Juni 2026); portofolio tidak membulatkan lot dan menjual emiten yang disuspensi di penutupan terakhirnya; angka bisa bergeser sedikit (±1% jumlah posisi) antar-run karena Yahoo kadang mengirim data yang sedikit berbeda. Simulasi portofolio di sini dipakai ulang oleh [uji ulang filter pasar](#uji-ulang-filter-pasar-uji_ulang_pasarpy), jadi angka swing-nya sama di kedua tempat (−52,5% tanpa filter, −22,1% dengan IHSG > MA50); angka di [Kondisi Pasar](#kondisi-pasar-ihsg-vs-ma50) memakai hasil yang sama.

## Kolom Status

Tiap saham dapat satu label ringkas yang merangkum posisi harganya terhadap tren:

| Status | Arti | Aturannya |
|---|---|---|
| **BUY** | Tren naik, momentum sehat, volume masuk | Harga > MA50 dan > MA200, RSI 50–70, VolSpike ≥ 1,2 |
| **BOW** | *Buy on weakness* — uptrend jangka panjang tapi sedang koreksi | Harga > MA200, tapi harga < MA50 **atau** RSI ≤ 50 |
| **HOLD** | Sudah naik tinggi atau volume sepi — tahan, jangan kejar | Harga > MA200 dan RSI ≥ 70, atau tanpa konfirmasi volume |
| **WSE** | *Wait & see* — sinyal campur | Harga > MA50 tapi masih < MA200; atau downtrend dengan RSI ≤ 30 |
| **JUAL** | Tren turun, belum ada tanda pembalikan | Harga < MA50 **dan** < MA200, RSI > 30 |
| **TIPIS** | Likuiditas tidak memadai | Nilai transaksi < 1 miliar Rp/hari (dicek lebih dulu dari semua aturan lain) |
| **-** | Data tidak lengkap | Harga/MA50/MA200/RSI ada yang kosong |

Aturannya diperiksa berurutan, label pertama yang cocok dipakai, dan sengaja dibuat konservatif: kalau sinyalnya tidak jelas jawabannya WSE, bukan BUY. Status selalu dihitung ulang tiap run (tidak dibaca dari CSV lama), jadi kalau aturannya diubah, seluruh tabel ikut menyesuaikan.

⚠️ **Status ini bukan rekomendasi beli/jual.** Ini murni aturan mekanis dari empat angka teknikal — tidak tahu apa pun soal berita emiten, laporan keuangan, rencana korporasi, atau aliran dana bandar. Saham berstatus JUAL bisa saja justru sedang di titik balik, dan yang BUY bisa langsung turun besoknya. Pakai sebagai penyaring awal, bukan sebagai keputusan.

Batas likuiditas `AMBANG_LIKUID` dan seluruh ambang lain ada di bagian atas `screener.py` — silakan disesuaikan dengan gaya trading Anda.

## Kolom Skor

Kalau **Status** merangkum sisi teknikal, **Skor** merangkum sisi fundamental: satu angka **1–100** yang menjawab "perusahaan ini sehat atau tidak". Makin tinggi makin sehat — untung besar, tumbuh, dan valuasinya belum kemahalan.

Skor disusun dari **lima kategori** berbobot tetap, masing-masing berisi beberapa komponen:

| Kategori | Bobot | Komponen |
|---|---|---|
| **Valuasi** | 25 | `PERvsSektor`, `PBVvsSektor`, `PER`, `EV/EBITDA`, `Dividen%` |
| **Profitabilitas & Kualitas Laba** | 25 | `ROE%`, `ROA%`, `MarginBersih%`, `MarginOperasi%`, `OCF/Laba` |
| **Kesehatan Keuangan** | 20 | `DER`, `UtangBersih/EBITDA`, `InterestCoverage`, `CurrentRatio`, `QuickRatio` |
| **Pertumbuhan** | 20 | `LabaYoY%`, `OmzetYoY%`, `LabaCAGR3%`, `OmzetCAGR3%`, `TahunLabaNaik` |
| **Arus Kas & Alokasi Modal** | 10 | `FCFYield%`, `Payout%`, `SahamYoY%`, `Capex/OCF` |

Perbandingan terhadap **median sektor** diberi porsi terbesar di kategori valuasi, karena angka absolut tidak bisa membedakan PBV 2,5 di bank dari PBV 2,5 di emiten batubara.

Tiap komponen dipetakan ke skala 0–100 lewat interpolasi linier antar titik acuan (mis. ROE 15% → 65, ROE 30% → 95; DER 0,6 → 78, DER 2,5 → 22). Sebagian komponen sengaja **berpuncak di tengah**, bukan makin tinggi makin baik: `Payout%` 30–50% dinilai terbaik karena 0% berarti tidak berbagi hasil sementara di atas 100% berarti dividennya melebihi laba; `Capex/OCF` begitu juga, karena capex sangat rendah bisa berarti bisnis ringan modal tapi bisa juga berarti perusahaannya berhenti berinvestasi.

Bobot dan titik acuannya ada di `BOBOT_KATEGORI` dan `KOMPONEN_SKOR` pada `screener.py`. Skor tiap kategori ikut tersimpan di CSV (`SkorValuasi`, `SkorProfitabilitas`, …) supaya angka totalnya bisa dibongkar — dua emiten berskor 70 bisa sampai ke sana lewat jalan yang sangat berbeda.

Cara bacanya:

| Skor | Arti |
|---|---|
| **90–100** | Exceptional |
| **80–89** | Excellent |
| **65–79** | Good |
| **50–64** | Average / Fair |
| **35–49** | Weak |
| **< 35** | Poor / hindari |
| *(kosong)* | Data fundamentalnya terlalu sedikit untuk disimpulkan |

### Penyesuaian sektoral

Satu set bobot tidak berlaku untuk semua industri, jadi `PENYESUAIAN_SEKTOR` mengalikan bobot komponen tertentu per sektor (faktor 0 = komponennya tidak dipakai sama sekali, porsinya dibagi ulang):

| Sektor | Penyesuaian | Alasan |
|---|---|---|
| **Perbankan & Jasa Keuangan** | DER, Net Debt/EBITDA, Current/Quick Ratio, Interest Coverage, EV/EBITDA dimatikan; `PBVvsSektor` ×1,6 dan `ROE%` ×1,4 | Neraca bank tidak mengenal aset lancar, dan utangnya adalah dana pihak ketiga — itu bisnisnya, bukan bebannya. P/B dan ROE memang metrik utama untuk menilai bank |
| **Energi & Komoditas** | `UtangBersih/EBITDA` ×1,6, `FCFYield%` ×1,3; `PER` ×0,6, `LabaYoY%` ×0,7 | Yang menentukan bertahan-tidaknya melewati siklus adalah utang bersih terhadap kas yang dihasilkan, bukan laba satu tahun yang kebetulan sedang di puncak harga komoditas |
| **Properti & Konstruksi** | `DER` ×1,5, `CurrentRatio` ×1,3, `OCF/Laba` ×1,3 | Gearing dan kemampuan mendanai proyek yang menentukan; laba akuntansinya sering mendahului kasnya |
| **Consumer & Retail** | `MarginBersih%` ×1,4, `MarginOperasi%` ×1,3, `OCF/Laba` ×1,3 | Yang membedakan pemenang adalah margin yang bertahan dan kas yang benar-benar masuk |
| **Teknologi** | `PER` ×0,4, `EV/EBITDA` ×0,5, `Dividen%` ×0,3; `OmzetYoY%` ×1,5, `FCFYield%` ×1,4, `SahamYoY%` ×1,5 | Toleransi valuasi lebih tinggi, tapi ditagih lebih keras soal kualitas pertumbuhan, kas yang terbakar, dan dilusi |

### Kolom Flag (red flags)

Kolom `Flag` menandai kondisi yang **menolak dirata-ratakan**. Skor adalah rata-rata, dan rata-rata bisa menutupi satu cacat berat dengan banyak angka bagus — emiten berekuitas negatif tetap bisa dapat skor menengah kalau valuasinya kebetulan tampak murah. Karena itu Flag dihitung terpisah dan **tidak** mengurangi Skor; keduanya menjawab pertanyaan berbeda.

| Kode | Arti |
|---|---|
| `ekuitas-` | Ekuitas negatif — kewajiban melebihi seluruh asetnya |
| `rugi` | Masih merugi pada periode terakhir |
| `OCF-` / `FCF-` | Arus kas operasi / arus kas bebas negatif |
| `kas<laba` | Kas operasi kurang dari separuh laba — kualitas laba dipertanyakan |
| `DER>3` | Utang lebih dari tiga kali ekuitas |
| `bunga<1.5` | Laba operasi nyaris tidak menutup beban bunga |
| `laba-30%` | Laba turun lebih dari 30% YoY |
| `dilusi` | Jumlah saham bertambah lebih dari 10% setahun |
| `payout>100` | Dividen melebihi laba — belum tentu bisa dipertahankan |

Flag `OCF-`, `FCF-`, `kas<laba`, dan `DER>3` **dimatikan untuk sektor perbankan** dengan alasan yang sama seperti bobotnya: arus kas operasi bank sering negatif karena penyaluran kredit menyerap kas, dan itu tanda bank sedang tumbuh. Dibiarkan menyala, flag ini akan menandai hampir seluruh sektor dan berhenti berarti.

Saring dengan `--tanpa-flag` (buang yang punya flag apa pun) atau `--kecuali-flag rugi ekuitas-` (buang yang tertentu saja).

Beberapa hal lain soal perhitungannya:

- **Komponen kosong dibuang, bobotnya dibagi ulang** ke komponen lain dalam kategori yang sama. Jadi bank tidak dihukum karena tidak punya current ratio, dan emiten yang belum bagi dividen tidak otomatis kalah dari yang sudah.
- **Kategori yang datanya kurang dari 40% bobotnya dibuang seluruhnya**, dan bobot kategorinya dibagi ulang ke kategori lain.
- **Kalau kategori yang tersisa kurang dari separuh total bobot, skornya dikosongkan** — angka yang disusun dari dua-tiga komponen lebih menyesatkan daripada berguna.
- **PER, PBV, atau EV/EBITDA nol/negatif dihitung 0, bukan dilewati.** PER negatif berarti perusahaannya rugi dan PBV negatif berarti ekuitasnya minus; kalau dilewati, emiten rugi justru diuntungkan karena komponen terburuknya menghilang.
- Seperti Status, Skor **selalu dihitung ulang tiap run** dan tidak dibaca dari CSV lama, jadi mengubah bobot langsung berlaku ke seluruh tabel.

⚠️ **Skor ini juga bukan rekomendasi.** Ia cuma merangkum enam angka — tidak tahu soal kualitas manajemen, prospek industri, atau apakah laba kuartal lalu berasal dari penjualan aset. Skor tinggi dengan Status JUAL artinya perusahaannya bagus tapi harganya sedang turun tren; dua kolom itu menjawab pertanyaan yang berbeda dan sengaja tidak digabung.

Beban utang, likuiditas, margin, dan arus kas **sudah ikut terambil** dan tersimpan di CSV hasil (lihat bagian berikut), hanya belum masuk ke rumus Skor.

## Cache Fundamental

Laporan keuangan cuma berubah empat kali setahun, sedangkan harga berubah tiap hari. Karena itu keduanya diambil terpisah:

| | Kapan | Yang diambil | Skrip |
|---|---|---|---|
| **Fundamental** | Per kuartal | Laba rugi, neraca, arus kas (~20 menit untuk 400 emiten) | `scripts/perbarui_fundamental.py` → `data/fundamental.csv` |
| **Teknikal** | Tiap malam | Histori harga & volume saja | `screener.py` |

```bash
python scripts/perbarui_fundamental.py                 # seluruh universe
python scripts/perbarui_fundamental.py --maks-umur 80  # hanya yang sudah basi
python scripts/perbarui_fundamental.py --hanya-tertinggal  # hanya yang periodenya tertinggal
```

Sejak workflow **Fundamental Kuartalan** ada, ini berjalan otomatis di bulan-bulan setelah batas penyampaian laporan ke IDX — April (tahunan audited), Mei (kuartal I), Agustus (semester I), dan November (kuartal III), tiap tanggal 5 — dan mengambil ulang seluruh universe.

**Ditambah run mingguan, tiap Sabtu 10:17 WIB, khusus emiten yang tertinggal.** Yahoo memasukkan lapkeu IDX berminggu-minggu sesudah batas penyampaian, jadi satu run per musim selalu tertinggal sebagian: run 5 Nov 2026 menemukan kuartal III untuk 212 emiten, sedangkan 176 lainnya (termasuk BBRI, INDF, CPIN, KLBF) masih Juni — dan tanpa run lain mereka tetap Juni sampai April, ikut menentukan Skor tiap malam. Run Sabtu memakai `--hanya-tertinggal`: hanya emiten yang `Periode`-nya lebih tua dari laporan terbaru yang batasnya sudah lewat (31 Okt → kuartal III, 31 Mar → tahunan, 30 Apr → kuartal I, 31 Jul → semester I) atau yang belum punya baris sama sekali. Kalau semuanya sudah mutakhir, run itu tidak menarik apa pun.

Dua pengaman ikut berlaku di kedua mode: baris yang periodenya lebih baru **tidak pernah ditimpa** jawaban Yahoo yang periodenya lebih tua, dan baris yang isinya tidak berubah mempertahankan stempel `Diperbarui`-nya (jadi run Sabtu tanpa laporan baru tidak menghasilkan commit, dan `Diperbarui` tetap berarti "kapan angkanya terakhir berubah"). Tombol *Run workflow* manual defaultnya juga mode tertinggal; pilih `semua` untuk mengambil ulang seluruh universe.

Workflow itu **menolak commit** kalau cache-nya tidak wajar (kurang dari 100 baris, atau kurang dari 70% punya EPS). Skrip mempertahankan baris lama saat satu emiten gagal diambil, jadi kegagalan sebagian tidak terlihat dari exit code — tanpa pemeriksaan ini, Yahoo yang sedang rusak total bisa mendorong cache kosong yang membuat seluruh kolom Skor menghilang malam itu juga.

Sebelumnya `screener.py` menarik `.info` untuk 400-an emiten **tiap malam** hanya demi ROE dan dua angka pertumbuhan — angka yang sama persis selama tiga bulan. Pemisahan ini bukan cuma menghemat request; karena biayanya tidak lagi ditanggung harian, laporan keuangan penuh jadi terjangkau. Yang ikut tersimpan di CSV hasil sekarang: margin kotor/operasi/bersih, ROA, DER, Net Debt/EBITDA, current & quick ratio, interest coverage, OCF/Laba, FCF Yield, payout, CAGR 3 tahun, dan perubahan jumlah saham beredar (dilusi).

Tiga hal yang perlu diketahui soal datanya:

- **Kolom `Basis`** menandai cara angka labanya didapat. `TTM` = empat kuartal berurutan. `TTM-gabungan` = tahun buku terakhir + YTD tahun ini − YTD tahun lalu; ini yang paling sering dipakai, karena bar kuartal September 2025 hilang di hampir semua emiten IDX dan penjumlahan empat kuartal biasa akan menyeberangi lubang itu. `Tahunan` = terpaksa memakai laporan tahunan, jadi bisa beberapa bulan basi.
- **Laporan berdenominasi USD dikonversi ke rupiah.** Banyak emiten batubara, energi, dan sebagian utilitas menyusun laporan keuangannya dalam dolar sementara sahamnya diperdagangkan dalam rupiah. Tanpa konversi, EPS dan harga berasal dari satuan berbeda dan PER meleset ~17.000×: ADRO terbaca 146.821 alih-alih 8,3, dan median PER sektor Energy sempat 155.093. Kolom `MataUang` mencatat mata uang laporan aslinya. Yield dividen tidak ikut dikonversi — `dividendRate` Yahoo memang sudah dalam mata uang perdagangan.
- **Rasio yang tidak berlaku dibiarkan kosong, bukan diisi nol.** Bank tidak memisahkan aset lancar dan tidak melaporkan gross profit maupun EBITDA, jadi current ratio dan Net Debt/EBITDA-nya memang tidak ada. `Net Debt/EBITDA` juga dikosongkan saat EBITDA negatif — penyebut minus membuat utang besar terbaca sebagai rasio kecil yang menyesatkan.
- **`PERvsSektor` dan `PBVvsSektor`** membandingkan valuasi terhadap median sektornya: 1,0 = persis median, 0,7 = 30% lebih murah, 1,4 = 40% lebih mahal. Ini yang membuat valuasi bisa dibaca lintas industri — PBV 2,5 di bank dan PBV 2,5 di emiten batubara bukan hal yang sama. Kosong bila sektornya berisi kurang dari tiga pembanding.

## Kolom Mana yang Berubah Tiap Hari

Pemisahan di atas gampang disalahpahami jadi "kolom teknikal harian, kolom fundamental kuartalan". Kenyataannya ada tiga kelompok, dan kelompok tengahnya yang paling sering salah dibaca.

| Kelompok | Kolom | Berubah |
|---|---|---|
| **Murni harga** | `Harga`, `Vol20(jt)`, `Nilai(M)`, `VolSpike`, `RSI14`, `MA50`, `MA150`, `MA200`, `RS`, `TT`, `Naik3B%`–`Naik12B%`, `Tinggi52`, `Rendah52`, `Status`, `NetAsing*` | Tiap hari bursa |
| **Rasio harga ÷ lapkeu** | `PER`, `PBV`, `PERvsSektor`, `PBVvsSektor`, `Dividen%`, `MarketCap(T)`, `EV/EBITDA`, `FCFYield%`, `SkorValuasi` | **Tiap hari bursa** |
| **Murni lapkeu** | `ROE%`, `ROA%`, `LabaYoY%`, `OmzetYoY%`, `DER`, semua margin, `CurrentRatio`, `QuickRatio`, `InterestCoverage`, `OCF/Laba`, `Payout%`, CAGR, `EPS`, `BVPS`, dan seluruh pos laporan keuangan | Per kuartal |

Kelompok kedua ikut bergerak harian karena penyebutnya memang dihitung ulang tiap run dari harga penutupan (`df["PER"] = harga / eps` di `screener.py`), bukan diambil jadi dari Yahoo. EPS-nya baru berubah tiap kuartal, tapi PER-nya berubah tiap hari.

Ikutannya: **`Skor` total pun bergeser harian**, karena `SkorValuasi` adalah salah satu komponennya. Jadi kalau skor sebuah emiten naik padahal tidak ada laporan keuangan baru, penyebabnya hampir pasti **harganya turun** — valuasinya jadi terlihat murah — bukan bisnisnya membaik. Untuk memastikan, bandingkan kolom `SkorValuasi` dengan empat skor lainnya: kalau hanya yang pertama yang berubah, itu murni gerakan harga.

## Saham Syariah (DES)

Kolom `Syariah` menjawab satu pertanyaan: apakah emiten itu tercantum di **Daftar Efek Syariah (DES)** yang ditetapkan OJK.

**Nilainya disalin dari daftar resmi, bukan dihitung sendiri.** Ini keputusan yang disengaja. Kriteria DES memang sebagian berupa rasio yang bisa dihitung — utang berbasis bunga terhadap total aset ≤ 45%, pendapatan non-halal terhadap total pendapatan ≤ 10% — tapi kriteria pertamanya kualitatif (jenis usaha tidak bertentangan dengan prinsip syariah), dan "utang berbasis bunga" bukan hal yang sama dengan `TotalUtang` di cache fundamental. Menghitung sendiri akan menghasilkan tebakan yang kadang benar, dan sebuah tebakan yang salah pada kolom ini menyesatkan orang dalam keputusan keagamaan — biaya yang tidak sebanding dengan kenyamanannya. Jadi yang tidak diketahui dibiarkan kosong.

| Nilai | Arti |
|---|---|
| `Ya` | Tercantum di DES |
| `Tidak` | Tidak tercantum — DES memuat seluruh efek syariah, jadi tidak tercantum berarti non-syariah |
| kosong | `data/syariah.txt` belum diisi. **Belum diketahui**, bukan "bukan syariah" |

Contoh kenapa menghitung sendiri tidak cukup: **ASII tidak masuk DES**, padahal `TotalUtang/TotalAset` Astra cuma 23,2% — jauh di bawah ambang 45%. Anak-anak usahanya justru masuk (ASGR, AALI, AUTO). Pendekatan rasio akan melabeli induknya syariah, dan salah.

### Memperbarui daftarnya

DES ditetapkan **dua kali setahun**, berlaku 1 Juni dan 1 Desember, plus penetapan insidentil untuk emiten yang baru IPO. Jadi ini pekerjaan dua kali setahun, bukan tiap malam — dan `data/syariah.txt` di-commit ke repo supaya run malam tidak pernah bergantung padanya.

PDF-nya diunduh langsung dari OJK — **kanal `syariah`, bukan `pasar-modal`**:

<https://ojk.go.id/id/kanal/syariah/data-dan-statistik/daftar-efek-syariah/>

Salah kanal menjawab "Request Rejected" dari WAF, dan itu gampang disalahartikan sebagai "OJK memblokir akses otomatis". Yang benar-benar terkunci cuma IDX: endpoint syariahnya menjawab 503 dari Varnish, dan arsip `GetIndexConstituent` berhenti di 2018.

```bash
python scripts/perbarui_syariah.py --dari DES.pdf     --berlaku 2026-12-01 --sumber "OJK KEP-xx/D.04/2026"
```

Kode dibaca dari **bentuk baris tabelnya** (`1 BANK PT Bank Aladin Syariah Tbk`), bukan disapu dari seluruh teks. Bedanya nyata: sapuan atas KEP-21/D.04/2026 menghasilkan 699 kandidat, dan yang lolos pencocokan ke daftar emiten IDX pun masih 625 — tiga lebih banyak daripada 622 yang sebenarnya. Kelebihannya bukan sampah yang gampang dikenali, melainkan kata di dalam **nama** perusahaan yang kebetulan juga kode sah: "PT Adhi Karya" menyumbang `ADHI`, "PT Duta Intidaya" menyumbang `DUTA`. Membaca baris tabel memberi tepat 622, cocok dengan jumlah yang diumumkan OJK.

Terima `.pdf` (butuh `pdfplumber`), `.xlsx` (butuh `openpyxl`), `.csv`, dan `.txt`. Berkas yang isinya cuma daftar kode polos ditangani jalur cadangan yang lebih longgar, dan skripnya berisik soal itu.

Dua pengaman: hasil di bawah 300 kode ditolak (`--min-kode`) karena itu tandanya berkasnya salah atau tata letaknya tidak terbaca, dan screener memperingatkan bila daftarnya sudah lewat 8 bulan — artinya setidaknya satu penetapan terlewat, dan daftar basi lebih berbahaya daripada kolom kosong. Pakai `--uji-coba` untuk melihat hasilnya tanpa menulis apa pun; kalau daftar lama sudah ada, skripnya juga menyebut emiten mana yang masuk dan keluar DES.

## Selalu Data Penutupan

Kalau screener dijalankan saat bursa masih buka (IDX 09:00–15:50 WIB), **bar hari ini dibuang** dan seluruh tabel dihitung dari penutupan terakhir. Waktunya ditandai lewat baris `Sesi bursa masih berjalan …` di stderr.

Ini bukan kehati-hatian berlebihan. Selama sesi berjalan Yahoo tetap mengirim bar untuk hari ini, tapi isinya baru sebagian hari — dan yang paling merusak adalah volumenya: volume satu jam pertama dibagi rata-rata 20 hari **penuh** membuat `VolSpike` seluruh pasar anjlok ke sekitar seperlima nilai wajarnya. Akibatnya semua filter berbasis volume berhenti meloloskan apa pun, padahal tabelnya tetap terlihat normal. Perbandingan nyata pada 10 Agustus 2026:

| Run | Median VolSpike | Saham dengan VolSpike ≥ 1,2 |
|---|---|---|
| 18:57 WIB, setelah bursa tutup | 0,73 | 88 dari 402 |
| 10:01 WIB, bursa masih buka (tanpa perbaikan) | 0,21 | 16 dari 402 |
| 10:09 WIB, bursa masih buka (dengan perbaikan) | 0,84 | 12 dari 45 (LQ45) |

Ambangnya `JAM_DATA_FINAL` = 16:15 WIB, diberi jeda 25 menit dari penutupan karena Yahoo perlu beberapa menit memperbarui bar terakhirnya. Hari libur bursa tidak perlu didaftar: tanggal dibaca dari bar-nya sendiri, jadi kalau hari ini bursa tutup, bar terakhir bertanggal kemarin dan tidak ada yang dipotong.

Dulu ada satu sisa ketidakkonsistenan di sini: `PER` dan `PBV` datang jadi dari Yahoo yang menghitungnya dari harga berjalan, sementara semua kolom lain sudah dipotong ke penutupan. Sejak kedua rasio itu dihitung sendiri dari EPS dan nilai buku di cache fundamental (lihat [Cache Fundamental](#cache-fundamental)), satu-satunya variabel harian tinggal harga — jadi seluruh tabel kini mengacu ke titik waktu yang sama tanpa kecuali.

### Tanggal data dan run yang dilewati

Tiap baris `hasil/semua.csv` membawa kolom `TglHarga`: tanggal bar harga terakhir yang dipakai emiten itu. `scripts/status_data.py` meringkasnya ke `hasil/meta.json`:

| Kunci | Arti |
|---|---|
| `diperbarui` | Waktu run (UTC) — dipakai uji winrate untuk menentukan sesi beli |
| `tanggalData` | Tanggal penutupan yang dipakai mayoritas emiten (modus `TglHarga`) |
| `emiten` / `emitenTertinggal` | Jumlah emiten, dan yang bar terakhirnya lebih lama dari `tanggalData` |

Header dashboard kini menyebut tanggal itu ("Data penutupan 29 Desember 2026 · diperbarui …") beserta jumlah emiten yang tertinggal, dan titiknya berubah kuning bila datanya lebih dari 4 hari kalender lalu atau lebih dari 10% emiten tertinggal.

Run yang menarik data tapi tanggalnya tidak lebih baru — atau tidak lebih lengkap — daripada yang terakhir di-commit **tidak meng-commit apa pun**: daftar turunan, uji winrate, dan commit dilewati, supaya pick lama tidak tercatat ulang sebagai pick baru (run 4, 16, 21, dan 28 Des 2026 dulu melakukan itu). Untuk memproses ulang data yang sama dengan sengaja (mis. sesudah mengubah filter), pakai **Run workflow** dengan centang *paksa*.

## Daftar Ticker

Screening tidak terbatas LQ45. Secara default `screener.py` membaca **semua** file di bawah ini sekaligus:

| File | Grup | Isi |
|---|---|---|
| `tickers/lq45.txt` | `LQ45` | Konstituen indeks LQ45 |
| `tickers/prajogo.txt` | `Prajogo` | Grup Barito / Prajogo Pangestu — BRPT, TPIA, BREN, CUAN, PTRO, CDIA |
| `tickers/bakrie.txt` | `Bakrie` | Grup Bakrie — BNBR, BUMI, BRMS, ENRG, ELTY, DEWA, VKTR, UNSP |
| `tickers/salim.txt` | `Salim` | Grup Salim — INDF, ICBP, SIMP, LSIP, IMAS, IMJS, DNET, MCAS, plus PANI & CBDK (Agung Sedayu–Salim) |
| `tickers/hapsoro.txt` | `Hapsoro` | Terafiliasi Happy Hapsoro — RAJA, RATU, BUVA |
| `tickers/logam.txt` | `Logam` | Logam di luar LQ45 — HRTA (emas), TINS (timah) |
| `tickers/idx.txt` | *(kosong)* | **Universe pasar** — seluruh emiten IDX dengan kapitalisasi di atas 1 triliun (maks. 400 nama terbesar), dihasilkan otomatis oleh `scripts/perbarui_universe.py`. Jangan disunting tangan. |

### Universe otomatis

Daftar kurasi di atas ada supaya kolom `Grup` bermakna, **bukan** untuk membatasi screening. Pembatas sebenarnya adalah `tickers/idx.txt`: daftar itu disusun ulang tiap run malam langsung dari screener Yahoo Finance (`region=id`, urut kapitalisasi terbesar), jadi emiten yang fundamentalnya bagus tetap ikut tersaring walau tidak pernah dimasukkan ke daftar mana pun secara manual — termasuk emiten yang baru IPO atau baru naik kelas.

```bash
python scripts/perbarui_universe.py                    # default: mcap > 1 T, maks 400 nama
python scripts/perbarui_universe.py --min-mcap 0.5 --maks 600   # jaring lebih lebar
```

Ambangnya ada demi runtime: tiap ticker berarti beberapa request ke Yahoo, dan emiten paling kecil praktis tidak bisa ditransaksikan (screener menandainya `TIPIS`). Turunkan `--min-mcap` kalau memang mau menjaring lebih dalam. Kalau pembaruan universe gagal (Yahoo rewel), `tickers/idx.txt` versi commit terakhir tetap dipakai dan screening jalan terus.

Saham dari universe yang tidak ada di daftar kurasi mana pun berlabel `Grup` kosong — itu normal, bukan data hilang.

Duplikat antar-daftar otomatis digabung: saham yang ada di dua daftar hanya diambil datanya sekali dan kolom `Grup`-nya ditulis gabungan, misal INDF → `LQ45/Salim`.

**Format file:** satu ticker per baris, suffix `.JK` opsional, komentar diawali `#` (boleh di belakang ticker). Baris `# grup: Nama` menentukan label grup; kalau tidak ada, dipakai nama file.

**Bikin daftar sendiri:** buat file baru di `tickers/`, lalu jalankan `python screener.py --tickers tickers/punyaku.txt`. Untuk memasukkannya ke run otomatis tiap malam, tambahkan path-nya ke `DAFTAR_DEFAULT` di `screener.py`.

⚠️ Daftar grup konglomerasi disusun dari struktur kepemilikan publik dan **bisa berubah** kalau ada akuisisi/divestasi — cek ulang di keterbukaan informasi IDX sebelum dipakai untuk keputusan beli. Emiten di luar LQ45 juga banyak yang likuiditasnya tipis; pakai `--min-nilai` untuk menyaring yang benar-benar bisa ditransaksikan.

## Otomasi Screening Malam (GitHub Actions)

Workflow [`.github/workflows/screening-malam.yml`](.github/workflows/screening-malam.yml) menjalankan screening otomatis **setiap hari bursa (Senin–Jumat)**, dijadwalkan empat kali: 16:45, 18:17, 20:17, dan 22:17 WIB — pas untuk pola swing trade: data penutupan dikumpulkan malam ini, keputusan dieksekusi besok pagi.

Empat jadwal karena cron GitHub bukan jam yang tepat: dengan satu jadwal 18:17 WIB, run Desember 2026 baru jalan antara 23:46 dan 05:23 WIB, dan beberapa kali baru keesokan harinya saat bursa sudah buka. Job `cek` di awal workflow (`scripts/status_data.py perlu`, tanpa pip install) menghentikan run terjadwal dalam hitungan detik bila penutupan sesi terakhir sudah diproses, jadi biasanya hanya satu run per malam yang benar-benar bekerja. Di hari libur bursa yang jatuh pada hari kerja, keempat run tetap menarik data lalu berhenti tanpa commit karena datanya tidak berubah — kalender libur BEI tidak dibaca. Push dan run manual selalu jalan.

Setiap malam workflow:

1. Menyusun ulang universe pasar (`tickers/idx.txt`) lewat `scripts/perbarui_universe.py`, supaya emiten baru atau yang naik kelas ikut ter-screening tanpa disebut manual. Kalau langkah ini gagal, universe versi commit terakhir dipakai dan run tetap lanjut.
2. Mengambil data seluruh daftar default (universe IDX + daftar kurasi) dari Yahoo Finance **satu kali**, disimpan ke `hasil/semua.csv` (tabel lengkap tanpa filter), sekaligus kondisi IHSG terhadap MA50/MA200 ke `hasil/pasar.json` dan [breadth pasar](#breadth-pasar) ke `hasil/breadth.csv`.
3. Memfilter ulang dari CSV itu (tanpa fetch ulang, pakai `--dari-csv`) menjadi tiga daftar siap pakai:
   - `hasil/swing.csv` — masih uptrend dan belum overbought, **dengan konfirmasi volume** (RSI ≤ 65, harga di atas MA200, volume terakhir ≥ 1,2× rata-rata 20 hari, nilai transaksi ≥ 5 miliar Rp). Ambang RSI sengaja tidak dipatok 50: `--max-rsi` dan `--min-volspike` saling menggerus, karena volume yang masuk hari ini justru yang mengangkat RSI. Menuntut "harga lagi lemah" sekaligus "volume lagi ramai" menghasilkan tabel kosong hampir tiap malam — bukan sinyal yang lebih tajam, cuma daftar yang tidak pernah terisi.
   - `hasil/value.csv` — value stock profil **medium risk** (PER ≤ 15, PBV ≤ 3,5, ROE ≥ 15%). PBV dipatok 3,5 (bukan 2) supaya blue chip berkualitas yang memang selalu dihargai premium — BBCA, SIDO — tidak otomatis tersaring keluar.
   - `hasil/tren.csv` — lolos seluruh 8 syarat [Trend Template](#trend-template--relative-strength-rs) (termasuk RS ≥ 70) dan nilai transaksi ≥ 5 miliar Rp.
   - `hasil/tumbuh.csv` — **lapkeu terakhir bagus**: laba kuartalan naik ≥ 20% YoY, ROE ≥ 10%, PER ≤ 25, dan nilai transaksi ≥ 1 miliar Rp. Murni saringan fundamental, tanpa syarat teknikal.
4. Menjalankan `analisa_smc.py` atas `hasil/swing.csv` menjadi `hasil/swing_smc.csv` — zona entri, stop, target, dan risk/reward untuk tiap kandidat. Sengaja hanya atas `swing.csv`: `value.csv` dan `tumbuh.csv` adalah saringan fundamental tanpa syarat teknikal, jadi isinya banyak yang strukturnya sedang jelek dan hasilnya cuma deretan "HINDARI". Langkah ini `continue-on-error` karena menarik data intraday — jalur Yahoo yang berbeda dari harga harian — dan kalau jalur itu rewel, tabel fundamental yang sudah jadi tidak boleh ikut hangus.
5. Meng-commit hasilnya ke repo (termasuk `tickers/idx.txt` yang dipakai malam itu), jadi tiap pagi tinggal buka file-file di folder `hasil/`. Riwayat screening malam-malam sebelumnya tersimpan otomatis di git history.
6. Men-deploy **dashboard web** ke GitHub Pages (lihat di bawah).

**Mengubah kriteria:** edit langkah-langkah screening di file workflow — argumennya sama persis dengan CLI `screener.py`. Mau menambah profil screening ketiga? Duplikat saja salah satu langkah `--dari-csv` dengan filter dan nama output berbeda.

**Menjalankan manual:** buka tab **Actions → Screening Malam → Run workflow** di GitHub, lalu pilih branch-nya.

**Menjalankan dari branch selain branch default:** bisa — screening jalan dan CSV-nya di-commit ke branch itu. Yang dilewati hanya langkah deploy dashboard, karena environment `github-pages` memang dibatasi ke branch default. Job `deploy` di workflow dipisah dari job `screening` justru supaya batasan itu tidak menggagalkan seluruh run (kalau digabung, run dari branch fitur gagal dalam hitungan detik tanpa log sama sekali).

### Yang Perlu Sesekali Dilirik

Sistem ini dirancang jalan sendiri — tidak ada langkah harian yang menuntut kehadiranmu. Tapi ada dua kegagalan yang **tidak berisik**, jadi layak dicek sesekali:

- **Fundamental kuartalan cuma jalan 4× setahun.** Kalau satu run gagal, cache bisa berbulan-bulan basi tanpa tanda apa pun di dashboard. Sehabis 5 Mei / 5 Agustus / 5 November, lihat kolom `Periode` di `hasil/semua.csv`: kalau masih menunjuk kuartal lama, run-nya bermasalah — jalankan manual lewat Actions.
- **Langkah `Perbarui universe` memakai `continue-on-error`.** Kalau Yahoo sedang rewel, workflow diam-diam jatuh ke `tickers/idx.txt` versi commit terakhir dan screening tetap lanjut. Itu memang perilaku yang diinginkan (lebih baik universe agak lama daripada run gagal total), tapi konsekuensinya emiten baru bisa tidak ikut ter-screening tanpa peringatan. Kalau `tickers/idx.txt` tidak berubah berminggu-minggu, cek log langkah itu di run terakhir.

Selain dua hal ini, tidak ada perawatan rutin yang perlu dilakukan.

### Dashboard Web

Hasil screening bisa dilihat lewat dashboard di:

**<https://2013tib-droid.github.io/Screening-Saham/>**

Fitur dashboard:

- Tab: **Swing**, **Value**, **Tumbuh**, **Tren** (Trend Template 8/8), **Semua** (tabel lengkap seluruh saham yang dipantau), **SMC**, dan **Broker**, plus ringkasan jumlah saham yang lolos tiap filter.
- Tab **SMC** menampilkan rencana entri kandidat swing: tren D1 dan tren sesi, zona premium/discount, dasar zona (order block atau FVG), batas entri, stop, target, risk/reward, dan [ukuran posisi](#ukuran-posisi-beli-berapa-lot) (lot, nilai, porsi modal, risiko rupiah). Kolom **Sinyal** berwarna dan diurut menurut kesiapan (SIAP → HINDARI), bukan abjad. Angka pada kartunya menghitung yang punya rencana utuh, bukan jumlah baris.
- Kolom **Grup** dan dropdown **filter grup** — bisa lihat khusus saham grup Prajogo, Bakrie, Salim, Hapsoro, atau LQ45 saja.
- Kolom **Keputusan** di tab Swing: satu jawaban untuk "boleh buka posisi baru atau tidak". IHSG di bawah MA50 → **TAHAN** apa pun lainnya; di atas MA50 mengikuti sinyal SMC (SIAP / PANTAU / TUNGGU / HINDARI); **CEK** bila kondisi pasar basi atau rencana SMC belum ada. Dihitung di peramban dari `pasar.json` dan `swing_smc.csv`, jadi Status BUY tidak lagi tampil sendirian seolah ajakan beli saat aturan pasar menahan posisi baru.
- Kolom **Status** berwarna (BUY / BOW / HOLD / WSE / JUAL / TIPIS) plus dropdown filter status; klik judul kolomnya untuk mengurutkan dari paling positif ke paling negatif. Status hanya membaca teknikal, bukan keputusan.
- Kolom **Skor** berwarna (hijau ≥ 70, kuning 40–69, merah < 40) — kesimpulan fundamental 1–100; klik judulnya untuk mengurutkan dari fundamental terkuat.
- Klik judul kolom untuk mengurutkan (misalnya urutkan per RSI atau dividen), kotak pencarian untuk mencari ticker/nama.
- Bilah **kondisi pasar** di bawah judul: IHSG di atas / di bawah MA50, sejak kapan, dan MA200 sebagai konteks — lihat [Kondisi Pasar](#kondisi-pasar-ihsg-vs-ma50) — plus satu baris [breadth](#breadth-pasar): persentase saham likuid di atas MA50/MA200 dan jumlah tertinggi/terendah 52 minggu baru, dan satu baris [distribution day & follow-through day](#distribution-day--follow-through-day).
- Kolom **RS** dan **TT** — kekuatan relatif 1–99 dan jumlah syarat Trend Template 0–8; RS ≥ 80 dan TT = 8 ditandai biru.
- Halaman **Uji Winrate** (tautan di kanan atas): hasil daftar swing kalau benar-benar dibeli — winrate dan rata-rata laba per hari ke-N sesudah masuk, **dibandingkan IHSG dan saham acak** yang dibeli di sesi yang sama, ditambah tabel tiap posisi dengan modal, lot, laba/rugi rupiahnya, dan selisihnya terhadap saham acak. Aturan simulasinya di bagian [Uji Winrate Daftar Swing](#uji-winrate-daftar-swing-uji_winratepy).
- Nyaman dibuka di HP, mendukung mode gelap, dan menampilkan waktu pembaruan terakhir (WIB).

Dashboard di-deploy otomatis di akhir setiap run workflow — sumbernya dua file statis, [`dashboard/index.html`](dashboard/index.html) dan [`dashboard/winrate.html`](dashboard/winrate.html), datanya dibaca langsung dari folder `hasil/`. GitHub Pages diaktifkan otomatis pada run pertama; kalau gagal di langkah "Aktifkan & konfigurasi GitHub Pages", aktifkan manual sekali lewat **Settings → Pages → Source: GitHub Actions**, lalu jalankan ulang workflow-nya.

Catatan penting:

- Jadwal cron hanya aktif di **branch default** repo — pastikan workflow ini sudah ter-merge ke branch utama. Workflow juga otomatis jalan sekali setiap ada push ke branch utama, jadi begitu di-merge, hasil pertama dan dashboard langsung tersedia tanpa menunggu malam.
- GitHub menonaktifkan cron otomatis jika repo tidak ada aktivitas selama 60 hari; karena workflow ini meng-commit hasil tiap malam, repo tetap "aktif" dengan sendirinya.
- Yahoo Finance sesekali membatasi request dari server GitHub. Kalau run gagal, coba **Run workflow** ulang, atau jalankan screening di komputer sendiri.

## Net Beli Asing (stock.arjum.com)

Yahoo Finance tidak punya data transaksi investor asing, jadi kolom ini diambil dari API [stock.arjum.com](https://stock.arjum.com) (endpoint `/api/history/{kode}`, satu request per emiten) oleh `arjum.py`:

| Kolom | Arti |
|---|---|
| `NetAsing1H(M)` | Net beli asing hari bursa terakhir, miliar rupiah |
| `NetAsing5H(M)` | Jumlah net beli asing 5 hari bursa terakhir |
| `NetAsing20H(M)` | Jumlah net beli asing 20 hari bursa terakhir |
| `TglAsing` | Tanggal bar terakhir yang dipakai |

Positif = asing net beli, negatif = net jual. Angka lembar (`n_foreign`) dikali harga rata-rata hari itu supaya bisa dibandingkan antar-emiten. Dashboard menampilkan kolom 5H dan 20H.

Butuh API key di environment variable `ARJUM_API_KEY` — untuk run malam, simpan sebagai secret repo (**Settings → Secrets and variables → Actions**). Tanpa key, atau kalau API sedang bermasalah, kolomnya kosong dan screening tetap jalan seperti biasa. Begitu API membalas 429 (kuota habis) atau 401/403 (key ditolak), sisa emiten dilewati.

**Kuota paket gratis 1.000 request per hari** (reset 00:00 WIB — dashboard stock.arjum.com menulis "req/hr", tapi yang berlaku harian). Net asing memakai ~400 per run, jadi di run malam ia diambil sebagai langkah terpisah (`python arjum.py`) **sesudah** broker summary, diurut dari emiten paling likuid. Tiap push/merge ke branch utama juga memicu screening dan ikut memakai kuota hari itu.

Workflow **Uji API Arjum** (`.github/workflows/uji-arjum.yml`) mengecek ke-13 endpoint API itu dan melaporkan bentuk response-nya — dipakai untuk memastikan key masih berlaku.

## Broker Summary Kandidat Swing (`broker.py`)

Untuk tiap emiten di `hasil/swing.csv`, `broker.py` menarik broker summary 5 hari bursa terakhir dari stock.arjum.com (`/api/broker-summary/{kode}` dengan `all_data=true` — tanpa itu API hanya mengirim 20 broker net **beli** teratas, jadi sisi penjual tidak terlihat) dan menyimpannya ke `hasil/swing_broker.csv`. Dashboard menampilkannya di tab **Broker**.

| Kolom | Arti |
|---|---|
| `TopBeli` / `TopJual` | Tiga broker net beli / net jual terbesar beserta nilainya (miliar rupiah) |
| `NetBeliTop3(M)` / `NetJualTop3(M)` | Jumlah net ketiga broker itu |
| `Dominasi%` | Net beli top-3 ÷ (net beli top-3 + net jual top-3). 50% = seimbang |
| `Bandar` | **Akumulasi** bila Dominasi ≥ 60%, **Distribusi** bila ≤ 40%, selain itu **Netral** |
| `AvgBeliTop3` / `JarakAvg%` | Harga rata-rata beli (kotor) top-3 pembeli, dan jarak harga terakhir ke sana |
| `Mulai` / `Akhir` | Periode yang benar-benar dipakai API |
| `Catatan` | Alasan bila datanya kosong (API gagal, kuota habis, key tidak diset) |

Jendelanya berakhir di tanggal `TglAsing` swing.csv (hari yang sama dengan kolom harga) dan mundur 5 hari kerja; libur bursa tidak dicek, jadi di minggu yang ada liburnya jendelanya sedikit lebih pendek. Hanya kandidat swing yang diambil — satu request per emiten — dan langkahnya jalan sebelum net asing, jadi broker summary yang pertama kebagian kuota harian.

Ini pembacaan aliran dana, bukan bukti ada "bandar": satu kode broker menampung ribuan nasabah ritel maupun institusi.

```bash
python broker.py                          # dari hasil/swing.csv
python broker.py --ticker BBCA TLKM       # ad-hoc
python broker.py --hari 10                # jendela 10 hari bursa
```

## Uji Akses IDX (net buy asing)

Yahoo Finance **tidak** menyediakan data net buy asing, padahal itu salah satu sinyal yang sering dipakai. Sumber gratisnya ada di IDX ([Ringkasan Saham](https://www.idx.co.id/id/data-pasar/ringkasan-perdagangan/ringkasan-saham), berisi Foreign Buy/Sell per emiten per hari), tapi idx.co.id memakai Cloudflare yang rutin memblokir request non-browser — jadi kelayakannya harus diuji dulu di tempat workflow benar-benar jalan.

Workflow **Uji Akses IDX** (`.github/workflows/uji-idx.yml`) melakukan itu: tab **Actions → Uji Akses IDX → Run workflow**. Dia hanya menembak beberapa endpoint IDX lalu melapor — tidak menyentuh data screening dan tidak commit apa pun. Hasilnya muncul di ringkasan job sebagai salah satu dari tiga kesimpulan:

- **BISA** — endpoint tembus dan kolom asing ketemu; lanjut ke integrasi.
- **SEBAGIAN** — IDX tembus tapi kolom asing tidak ada di endpoint itu; perlu cari berkas lain.
- **DIBLOKIR** — Cloudflare menolak; integrasi langsung tidak layak, perlu sumber alternatif.

Skripnya (`scripts/uji_idx.py`) hanya memakai stdlib, jadi bisa dijalankan lokal juga: `python scripts/uji_idx.py`.

## Tes Offline

Workflow **Tes Offline** (`.github/workflows/tes.yml`) menjalankan seluruh tes di `scripts/` pada setiap push dan pull request, di branch mana pun: `uji_status_data.py`, `uji_pasar.py`, `uji_tren.py`, `uji_winrate.py`, `uji_ulang_tren.py`, `uji_fundamental.py`, `node scripts/uji_dashboard.js`, dan `uji_swing70.py` (dua yang terakhir membaca `hasil/` malam sebelumnya). Semuanya memakai data buatan atau berkas di `hasil/`, tanpa jaringan dan tanpa secret, sekitar 25 detik. Screening Malam menjalankan tes Python berdata buatan yang sama sebelum menarik data, jadi kode yang rusak berhenti di situ dan hasil kemarin tetap utuh.

## Disclaimer

Bukan rekomendasi investasi. Data Yahoo Finance bisa tertunda ±15 menit dan sesekali tidak lengkap untuk emiten kecil. File `data/sample_data.csv` berisi **angka contoh buatan** untuk demo offline, bukan data pasar sungguhan. Selalu verifikasi sebelum mengambil keputusan investasi.
