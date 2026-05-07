#!/usr/bin/env python3
"""
cluster_persebaranipk_asalsekolah.py

Skrip ini digunakan untuk menganalisis hubungan antara klaster IPK dan
karakteristik asal sekolah mahasiswa. Tahapan analisis yang dilakukan:
  1. Mengelompokkan kolom 'ipk' pada file Excel menjadi empat klaster:
     - rendah
     - cukup
     - tinggi
     - sangat tinggi
  2. Menggabungkan hasil klasterisasi dengan data asal sekolah berdasarkan
     kolom 'nim'.
  3. Menampilkan distribusi klaster IPK berdasarkan:
     - jenis_sekolah
     - pengelolaan_sekolah (Negeri / Swasta)

Grafik yang dihasilkan:
  - Bar chart dengan rentang IPK setiap cluster
  - Scatter plot sebaran IPK per data point
  - Boxplot per cluster
  - Histogram overlay per cluster
  - Silhouette plot
  - Scatter 1D IPK per cluster
  - Bar chart stacked: jenis_sekolah vs cluster IPK (jumlah dan persen terhadap total data)
  - Bar chart stacked: pengelolaan_sekolah vs cluster IPK (jumlah dan persen terhadap total data)

Usage:
    python cluster_persebaran.py \
        --input 20242_datasetIPK.xlsx \
        --school-data DataLulusSNBP_dataset.xlsx \
        [--random-state 42]
"""
import argparse
import sys
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_samples, silhouette_score
import matplotlib.pyplot as plt


def map_labels(centers):
    """
    Mengubah indeks klaster K-Means menjadi label kategori IPK.

    Pusat klaster diurutkan dari IPK terendah hingga tertinggi agar label
    'rendah', 'cukup', 'tinggi', dan 'sangat tinggi' memiliki interpretasi
    yang konsisten dalam pelaporan penelitian.
    """
    order = sorted(range(len(centers)), key=lambda i: centers[i])
    label_names = ['rendah', 'cukup', 'tinggi', 'sangat tinggi']
    return {orig_idx: label_names[pos] for pos, orig_idx in enumerate(order)}


def do_clustering(df, n_clusters=4, random_state=42):
    """
    Menjalankan K-Means pada kolom 'ipk' dan menambahkan hasil klasterisasi.

    Kolom 'cluster_id' menyimpan indeks numerik dari model, sedangkan
    'cluster' menyimpan label kategorikal yang digunakan dalam tabel silang
    dan visualisasi.
    """
    X = df[['ipk']].values
    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state)
    df['cluster_id'] = kmeans.fit_predict(X)
    centers = kmeans.cluster_centers_.flatten().tolist()
    label_map = map_labels(centers)
    df['cluster'] = df['cluster_id'].map(label_map)
    return df


def plot_school_relation(df, school_col='jenis_sekolah'):
    """
    Membuat stacked bar untuk melihat hubungan jenis sekolah dan klaster IPK.

    Setiap segmen bar menampilkan jumlah mahasiswa dan persentasenya terhadap
    seluruh data sehingga perbandingan dapat dibaca dari sisi frekuensi dan
    kontribusi proporsional.
    """
    ct = pd.crosstab(df[school_col], df['cluster'])
    print(f"\nDistribusi {school_col} vs cluster IPK:")
    print(ct)
    total_all = len(df)
    ax = ct.plot(kind='bar', stacked=True, colormap='tab20', figsize=(10, 6))
    plt.title(f'{school_col} vs Cluster IPK')
    plt.xlabel(school_col)
    plt.ylabel('Jumlah Mahasiswa')

    # Tambahkan jumlah dan persentase total pada setiap segmen bar.
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            percent = height / total_all * 100
            ax.text(
                p.get_x() + p.get_width()/2,
                p.get_y() + height/2,
                f"{int(height)}\n({percent:.1f}%)",
                ha='center', va='center', fontsize=9, color='white'
            )
    plt.legend(title='Cluster', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.show()


def plot_management_relation(df, mgmt_col='pengelolaan_sekolah'):
    """
    Membuat stacked bar untuk melihat hubungan pengelolaan sekolah dan klaster IPK.

    Visualisasi ini membandingkan distribusi mahasiswa dari sekolah Negeri dan
    Swasta pada setiap klaster IPK.
    """
    ct = pd.crosstab(df[mgmt_col], df['cluster'])
    print(f"\nDistribusi {mgmt_col} vs cluster IPK:")
    print(ct)
    total_all = len(df)
    ax = ct.plot(kind='bar', stacked=True, colormap='Paired', figsize=(10, 6))
    plt.title(f'{mgmt_col} vs Cluster IPK')
    plt.xlabel(mgmt_col)
    plt.ylabel('Jumlah Mahasiswa')

    # Tambahkan jumlah dan persentase total pada setiap segmen bar.
    for p in ax.patches:
        height = p.get_height()
        if height > 0:
            percent = height / total_all * 100
            ax.text(
                p.get_x() + p.get_width()/2,
                p.get_y() + height/2,
                f"{int(height)}\n({percent:.1f}%)",
                ha='center', va='center', fontsize=9, color='white'
            )
    plt.legend(title='Cluster', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.show()


def main():
    parser = argparse.ArgumentParser(description="Clusterisasi dan visualisasi IPK dengan K-Means")
    parser.add_argument('--input', '-i', required=True, help="Path file Excel IPK (nim, ipk)")
    parser.add_argument('--school-data', '-s', required=True,
                        help="Path Excel sekolah (nim, jenis_sekolah, pengelolaan_sekolah)")
    parser.add_argument('--random-state', '-r', type=int, default=42, help="Seed acak")
    args = parser.parse_args()

    try:
        df = pd.read_excel(args.input)
    except Exception as e:
        print(f"Error membaca file IPK '{args.input}': {e}", file=sys.stderr)
        sys.exit(1)
    try:
        df_school = pd.read_excel(args.school_data)
    except Exception as e:
        print(f"Error membaca file sekolah '{args.school_data}': {e}", file=sys.stderr)
        sys.exit(1)

    for col in ['nim', 'ipk']:
        if col not in df.columns:
            print(f"Kolom '{col}' tidak ditemukan di file IPK!", file=sys.stderr)
            sys.exit(1)
    for col in ['nim', 'jenis_sekolah', 'pengelolaan_sekolah']:
        if col not in df_school.columns:
            print(f"Kolom '{col}' tidak ditemukan di file sekolah!", file=sys.stderr)
            sys.exit(1)

    df = do_clustering(df, random_state=args.random_state)
    df = pd.merge(df, df_school[['nim', 'jenis_sekolah', 'pengelolaan_sekolah']], on='nim', how='left')

    # Sajikan hubungan kategorikal antara asal sekolah dan hasil klasterisasi IPK.
    plot_school_relation(df, school_col='jenis_sekolah')
    plot_management_relation(df, mgmt_col='pengelolaan_sekolah')

if __name__ == '__main__':
    main()
