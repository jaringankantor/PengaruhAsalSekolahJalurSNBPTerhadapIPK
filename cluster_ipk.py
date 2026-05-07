#!/usr/bin/env python3
"""
cluster_ipk.py

Skrip ini mengelompokkan nilai IPK dari file Excel ke dalam empat
klaster menggunakan algoritma K-Means:
- rendah
- cukup
- tinggi
- sangat tinggi

Label klaster ditentukan berdasarkan urutan pusat klaster dari nilai
IPK terendah hingga tertinggi. Pendekatan ini menjaga interpretasi
hasil tetap konsisten meskipun indeks klaster dari K-Means berubah
antar eksekusi.

Usage:
    python cluster_ipk.py \
        --input 20242_datasetIPK.xlsx \
        --output 20242_datasetIPK_clustered.xlsx
"""

import argparse
import pandas as pd
from sklearn.cluster import KMeans

def map_labels(centers):
    """
    Mengubah indeks klaster K-Means menjadi label kategori IPK.

    Pusat klaster diurutkan secara menaik agar label yang diberikan
    merepresentasikan posisi relatif nilai IPK:
      pusat terendah  -> 'rendah'
      pusat berikutnya -> 'cukup'
      pusat berikutnya -> 'tinggi'
      pusat tertinggi -> 'sangat tinggi'
    """
    # Urutkan indeks klaster berdasarkan nilai pusat klaster.
    order = sorted(range(len(centers)), key=lambda i: centers[i])
    label_names = ['rendah', 'cukup', 'tinggi', 'sangat tinggi']

    # Hubungkan indeks klaster asli dari K-Means dengan label penelitian.
    label_map = {orig_idx: label_names[pos] for pos, orig_idx in enumerate(order)}
    return label_map

def cluster_ipk(df, n_clusters=4, random_state=42):
    """
    Melakukan klasterisasi K-Means pada kolom 'ipk'.

    Fungsi mengembalikan DataFrame dengan dua kolom tambahan:
    'cluster_id' berisi indeks klaster dari K-Means, sedangkan 'cluster'
    berisi label kategorikal yang mudah digunakan dalam pelaporan hasil.
    """
    # K-Means membutuhkan matriks fitur berukuran (jumlah_data, jumlah_fitur).
    X = df[['ipk']].values

    # random_state ditetapkan agar hasil dapat direplikasi oleh peneliti lain.
    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state)
    df['cluster_id'] = kmeans.fit_predict(X)

    # Pusat klaster digunakan untuk memberi label ordinal yang bermakna.
    centers = kmeans.cluster_centers_.flatten().tolist()
    label_map = map_labels(centers)

    # Terjemahkan indeks klaster numerik menjadi label kategori IPK.
    df['cluster'] = df['cluster_id'].map(label_map)
    return df

def main():
    parser = argparse.ArgumentParser(description="Clusterisasi kolom IPK dengan K-Means")
    parser.add_argument('--input',  '-i', required=True,
                        help="Path ke file Excel input (.xlsx)")
    parser.add_argument('--output', '-o', default='clustered_output.xlsx',
                        help="Path ke file Excel output (.xlsx)")
    args = parser.parse_args()

    # Baca dataset utama dari file Excel.
    df = pd.read_excel(args.input)

    if 'ipk' not in df.columns:
        raise KeyError("Kolom 'ipk' tidak ditemukan di dalam file input!")

    # Jalankan klasterisasi IPK dan tambahkan hasilnya ke DataFrame.
    df_clustered = cluster_ipk(df)

    # Simpan dataset yang telah dilengkapi label klaster untuk analisis lanjutan.
    df_clustered.to_excel(args.output, index=False)
    print(f"Hasil clustering disimpan di '{args.output}'")

if __name__ == '__main__':
    main()
