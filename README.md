# Analisis Klaster IPK dan Asal Sekolah

Repositori ini berisi skrip Python untuk analisis klasterisasi IPK mahasiswa
menggunakan algoritma K-Means. Analisis dilengkapi dengan visualisasi
persebaran klaster dan eksplorasi hubungan antara klaster IPK dengan
karakteristik asal sekolah.

## Tujuan

Proyek ini digunakan untuk:

- Mengelompokkan nilai IPK mahasiswa ke dalam empat kategori: `rendah`,
  `cukup`, `tinggi`, dan `sangat tinggi`.
- Menampilkan distribusi dan kualitas pemisahan klaster IPK.
- Menghubungkan hasil klasterisasi IPK dengan `jenis_sekolah` dan
  `pengelolaan_sekolah`.
- Membuat contoh klasifikasi sekolah `Negeri` dan `Swasta` berdasarkan nama
  sekolah.

## Struktur File

| File | Keterangan |
| --- | --- |
| `cluster_ipk.py` | Melakukan klasterisasi IPK dan menyimpan hasil ke file Excel. |
| `cluster_persebaran.py` | Melakukan klasterisasi IPK dan menampilkan visualisasi distribusi klaster. |
| `cluster_persebaranipk_asalsekolah.py` | Menggabungkan data IPK dan data sekolah, lalu memvisualisasikan hubungan asal sekolah dengan klaster IPK. |
| `kategori_sekolah.py` | Membuat contoh klasifikasi pengelolaan sekolah berdasarkan pola nama sekolah. |
| `requirements.txt` | Daftar dependensi Python yang diperlukan. |
| `.gitignore` | Mengabaikan file lokal, virtual environment, cache, log, dan file Excel. |

## Kebutuhan Data

Skrip menggunakan file Excel sebagai input.

Data IPK minimal memiliki kolom:

- `nim`
- `ipk`

Data asal sekolah minimal memiliki kolom:

- `nim`
- `jenis_sekolah`
- `pengelolaan_sekolah`

Kolom `nim` digunakan sebagai kunci penggabungan antara data IPK dan data asal
sekolah.

## Instalasi

Gunakan Python 3.10 atau versi yang lebih baru.

```bash
python -m venv .venv
```

Aktifkan virtual environment.

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux atau macOS:

```bash
source .venv/bin/activate
```

Instal dependensi:

```bash
pip install -r requirements.txt
```

## Cara Menjalankan

### 1. Klasterisasi IPK dan Simpan Hasil

```bash
python cluster_ipk.py --input data_ipk.xlsx --output hasil_cluster_ipk.xlsx
```

Output berupa file Excel yang memuat kolom tambahan:

- `cluster_id`: indeks klaster dari K-Means.
- `cluster`: label kategori IPK berdasarkan urutan pusat klaster.

### 2. Visualisasi Persebaran Klaster IPK

```bash
python cluster_persebaran.py --input data_ipk.xlsx --random-state 42
```

Visualisasi yang ditampilkan meliputi:

- Distribusi jumlah data per klaster.
- Scatter plot IPK per baris data.
- Boxplot IPK per klaster.
- Histogram overlay IPK per klaster.
- Silhouette plot.
- Scatter 1D untuk meta-klaster `Baik` dan `Cukup`.

### 3. Analisis Klaster IPK Berdasarkan Asal Sekolah

```bash
python cluster_persebaranipk_asalsekolah.py --input data_ipk.xlsx --school-data data_sekolah.xlsx --random-state 42
```

Skrip ini menampilkan visualisasi stacked bar untuk:

- `jenis_sekolah` terhadap klaster IPK.
- `pengelolaan_sekolah` terhadap klaster IPK.

### 4. Contoh Klasifikasi Pengelolaan Sekolah

```bash
python kategori_sekolah.py
```

Skrip menghasilkan file `pengelolaan_contoh.xlsx` yang berisi nama sekolah dan
hasil klasifikasi `Negeri` atau `Swasta`.

## Metode Klasterisasi

Klasterisasi dilakukan menggunakan K-Means dengan satu fitur, yaitu `ipk`.
Pusat klaster diurutkan dari nilai terendah hingga tertinggi, kemudian diberi
label:

1. `rendah`
2. `cukup`
3. `tinggi`
4. `sangat tinggi`

Parameter `random_state` digunakan agar hasil klasterisasi dapat direplikasi
pada dataset dan konfigurasi yang sama.

## Catatan Replikasi

- Pastikan nama kolom pada file Excel sesuai dengan kebutuhan setiap skrip.
- File Excel tidak disimpan ke Git karena diabaikan melalui `.gitignore`.
- Validasi manual tetap diperlukan untuk klasifikasi sekolah, terutama jika
  terdapat variasi nama sekolah yang tidak mengikuti pola umum.
- Hasil visualisasi bergantung pada kualitas, kelengkapan, dan distribusi data
  input.
