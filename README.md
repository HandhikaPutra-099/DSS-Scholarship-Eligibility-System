# SCPK Fuzzy Decision Studio — v2.6.1 · Logic audited

Versi ringan SCPK dengan satu server Python. Tidak memerlukan Node.js/npm, NumPy, Pandas, OpenPyXL, atau XlsxWriter.

## Yang berubah pada v2.6.1

- Mesin fuzzy diperiksa ulang dan diberi pengujian numerik kasus rendah, tengah, tinggi.
- Basis aturan beasiswa menggunakan tepat 27 aturan dari `testing.ipynb` yang disertakan pengguna. Dua aturan yang berbeda pada file aplikasi lama mengikuti notebook: GPA Tinggi + Absensi Banyak + Waktu Belajar Cukup/Banyak = Dipertimbangkan.
- Ada tombol **Terapkan model beasiswa** yang hanya aktif jika CSV berisi kolom GPA, Absences, StudyTimeWeekly dengan rentang sesuai model.
- Input mendukung fungsi keanggotaan segitiga (trimf) dan trapesium (trapmf).
- Basis aturan harus lengkap, unik, dan mencakup semua kombinasi kategori sebelum dihitung.
- Tsukamoto memakai tiga konsekuen monoton dan kebijakan batas yang konsisten: skor `< L` = rendah, `L ≤ skor ≤ U` = tengah, `> U` = tinggi.
- Sugeno menggunakan model orde-nol (konstanta). Konstanta harus berada di zona keputusan masing-masing. Pada preset beasiswa, nilai awal [20.16, 60.00, 88.59] adalah singleton wakil yang diambil dari centroid diskret fungsi output acuan pada grid 0–100; pengguna dapat mengubahnya, tetapi harus tetap berada di zona keputusan.
- Generator aturan umum disebut sebagai **saran awal equal-weight**, bukan hasil pembelajaran dari dataset dan bukan pengganti penilaian ahli.
- Desain utama v2.5.1 (logo, warna, sidebar, empat langkah, pagination, responsif) dipertahankan. Perubahan UI v2.6 dibatasi pada penjelasan metode, preset beasiswa, dan editor bentuk fungsi keanggotaan.

## Logika inferensi

### Fuzzy Mamdani

1. Hitung derajat keanggotaan setiap input.
2. AND menggunakan MIN.
3. Implikasi setiap rule memakai MIN (clipping output).
4. Agregasi rule memakai MAX.
5. Defuzzifikasi centroid secara numerik pada grid output 0–100 dengan resolusi 0,25.

Pada profil beasiswa, fungsi output mengikuti `testing.ipynb`: Ditolak = trapmf [0,0,30,50], Dipertimbangkan = trimf [40,60,80], Diterima = trapmf [70,85,100,100].

### Fuzzy Sugeno orde-nol

Setiap rule memiliki konsekuen konstanta `z_i`. Skor dihitung dengan:

`z* = Σ(α_i × z_i) / Σα_i`

Default umum untuk batas 45 dan 70 adalah [22,5; 57,5; 85]. Preset beasiswa memberi [20,16; 60; 88,59] sebagai konstanta singleton representatif. Nilai itu merupakan keputusan kalibrasi model, bukan konstanta yang otomatis ditentukan teori Sugeno.

### Fuzzy Tsukamoto

AND menggunakan MIN. Setiap rule menghasilkan nilai crisp `z_i` dari invers fungsi output monoton:

- Rendah (menurun): `z = L × (1 − α)`
- Tengah (menaik): `z = L + (U − L) × α`
- Tinggi (menaik): `z = U + (100 − U) × α`

Skor akhir: `z* = Σ(α_i × z_i) / Σα_i`.

Kebijakan klasifikasi: nilai `< L` masuk keputusan pertama; nilai `L` sampai `U` (termasuk kedua batasnya) masuk keputusan tengah; nilai `> U` masuk keputusan ketiga. Karena itu, skor Tsukamoto tepat 70 pada rule tengah tidak salah diklasifikasikan sebagai keputusan tinggi.

## Referensi implementasi yang diberikan pengguna

- [FuzZEK — Sugeno](https://github.com/zekkelar/FuzZEK): digunakan sebagai contoh konsekuen crisp/konstanta pada model Sugeno. Konfigurasi repository tersebut tidak disalin mentah-mentah.
- [SpotWiseFuzzyTsukamoto](https://github.com/mnbls/SpotWiseFuzzyTsukamoto): digunakan sebagai contoh prinsip AND MIN, konsekuen monoton, invers untuk z, dan rata-rata terbobot. Rule domain rekomendasi kafe tidak digunakan untuk beasiswa.
- Basis fungsi keanggotaan dan 27 rule preset beasiswa berasal dari `testing.ipynb` milik pengguna.

## Menjalankan

1. Ekstrak ZIP.
2. Buka folder di VS Code.
3. Jalankan `run_scpk.bat`.
4. Aplikasi terbuka pada `http://127.0.0.1:8765`.

Kebutuhan: Windows 10/11, Python 3.10+, koneksi internet saat instalasi pertama untuk FastAPI/Uvicorn. GSAP, Motion, Lenis dimuat dari CDN dan memiliki fallback CSS.

## Menjalankan tes

```powershell
.venv\Scripts\python.exe -m pip install pytest
.venv\Scripts\python.exe -m pytest backend\test_backend.py -q
```

## Catatan metodologis dan batasan

- Formula inferensi yang benar tidak otomatis membuat kebijakan beasiswa valid. Keanggotaan, aturan, batas keputusan, dan konstanta tetap perlu disepakati dengan pihak yang memahami kriteria beasiswa.
- Rule otomatis `equal_weight` hanya heuristik ordinal dengan bobot sama; jangan disebut sebagai rule yang dipelajari model dari dataset.
- Penghapusan variabel dengan membuat rata-rata ordinal tidak dipakai pada mode preset beasiswa. Jika variabel diubah, gunakan generator saran umum dan tinjau ulang semua rule.
- Bonus aktivitas tidak ditambahkan ke skor fuzzy. Jika bonus diaktifkan lagi, dokumentasikan sebagai komponen hybrid terpisah dan validasi dampaknya.
- Data disimpan sementara dalam memori selama server hidup. Ekspor hasil sebelum server ditutup.

## Laporan audit

Lihat [`AUDIT_LOGIKA.md`](AUDIT_LOGIKA.md) untuk rumus tiap metode, kecocokan 27 rule dengan `testing.ipynb`, konstanta Sugeno, kasus uji numerik, dan hasil pengujian pada CSV sumber 2.392 baris. Laporan tersebut juga menjelaskan batas klaim: keluaran model belum membuktikan akurasi keputusan beasiswa nyata.

Versi paket ini adalah **v2.6.1**. Fungsi invers Tsukamoto dipisahkan agar dapat diuji balik terhadap fungsi keanggotaan monoton, aturan umum memvalidasi urutan kategori, dan generator aturan menggunakan batas atas inklusif yang sama dengan klasifikasi skor.
