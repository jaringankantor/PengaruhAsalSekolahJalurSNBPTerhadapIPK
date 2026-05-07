#!/usr/bin/env python3
"""
cluster_persebaran.py

Skrip ini digunakan untuk klasterisasi dan visualisasi persebaran IPK.
Tahapan analisis yang dilakukan:
  1. Mengelompokkan kolom 'ipk' pada file Excel menjadi empat klaster:
     - rendah
     - cukup
     - tinggi
     - sangat tinggi
  2. Menampilkan distribusi IPK per klaster melalui grafik yang umum
     digunakan dalam evaluasi hasil K-Means:
     - Bar chart dengan rentang IPK pada setiap cluster
     - Scatter plot sebaran IPK per data point
     - Boxplot per cluster untuk menunjukkan distribusi
     - Histogram overlay per cluster
     - Silhouette plot untuk evaluasi kualitas klaster
     - Scatter 1D IPK dengan meta-klaster 'Baik' vs 'Cukup'

Usage:
    python cluster_persebaran.py \
        --input 20242_datasetIPK.xlsx \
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

    Karena K-Means memberi indeks klaster secara numerik tanpa urutan
    substantif, pusat klaster diurutkan dari nilai IPK terendah hingga
    tertinggi sebelum diberi label:
      pusat terkecil  -> 'rendah'
      pusat berikutnya -> 'cukup'
      pusat berikutnya -> 'tinggi'
      pusat terbesar  -> 'sangat tinggi'
    """
    order = sorted(range(len(centers)), key=lambda i: centers[i])
    label_names = ['rendah', 'cukup', 'tinggi', 'sangat tinggi']
    return {orig_idx: label_names[pos] for pos, orig_idx in enumerate(order)}


def do_clustering(df, n_clusters=4, random_state=42):
    """
    Menjalankan K-Means pada satu fitur, yaitu kolom 'ipk'.

    random_state digunakan untuk memastikan hasil analisis dapat
    direplikasi pada dataset dan parameter yang sama.
    """
    X = df[['ipk']].values
    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state)
    df['cluster_id'] = kmeans.fit_predict(X)
    centers = kmeans.cluster_centers_.flatten().tolist()
    label_map = map_labels(centers)
    df['cluster'] = df['cluster_id'].map(label_map)
    return df


def plot_distribution(df):
    """
    Membuat ringkasan statistik dan visualisasi distribusi IPK per klaster.

    Grafik yang dihasilkan membantu peneliti memeriksa ukuran klaster,
    rentang nilai, pola persebaran, outlier, dan kualitas pemisahan klaster.
    """
    labels_order = ['rendah', 'cukup', 'tinggi', 'sangat tinggi']

    # Ringkas nilai minimum, maksimum, dan jumlah data pada setiap klaster.
    stats = df.groupby('cluster')['ipk'].agg(['min', 'max', 'count']).reindex(labels_order)
    print("Statistik IPK per cluster:")
    print(stats.to_string(formatters={
        'min': '{:.2f}'.format,
        'max': '{:.2f}'.format,
        'count': '{:d}'.format
    }))

    # Tampilkan jumlah data per klaster beserta rentang IPK masing-masing.
    counts = stats['count']
    mins = stats['min']
    maxs = stats['max']

    plt.figure(figsize=(8, 5))
    bars = plt.bar(labels_order, counts)
    plt.title('Distribusi Jumlah Data per Cluster')
    plt.xlabel('Cluster')
    plt.ylabel('Jumlah Data')
    for idx, bar in enumerate(bars):
        h = bar.get_height()
        label_text = f"{int(h)}\n[{mins.iloc[idx]:.2f}–{maxs.iloc[idx]:.2f}]"
        plt.text(bar.get_x() + bar.get_width()/2, h, label_text,
                 ha='center', va='bottom')
    plt.tight_layout()
    plt.show()

    # Perlihatkan posisi setiap data terhadap indeks baris dataset asal.
    plt.figure(figsize=(8, 5))
    for idx, label in enumerate(labels_order):
        sub = df[df['cluster'] == label]
        plt.scatter(sub.index, sub['ipk'], label=f"{label} [{stats.loc[label,'min']:.2f}–{stats.loc[label,'max']:.2f}]",
                    s=40, alpha=0.7, edgecolors='w', linewidths=0.5)
    plt.title('Sebaran Nilai IPK per Cluster')
    plt.xlabel('Index Baris di Dataset')
    plt.ylabel('IPK')
    plt.legend(title='Cluster [Range]')
    plt.tight_layout()
    plt.show()

    # Gunakan boxplot untuk memeriksa median, kuartil, dan nilai ekstrem.
    plt.figure(figsize=(8, 5))
    df.boxplot(column='ipk', by='cluster', grid=False, positions=range(len(labels_order)), showfliers=True)
    plt.title('Boxplot Distribusi IPK per Cluster')
    plt.suptitle('')
    plt.xlabel('Cluster')
    plt.ylabel('IPK')
    plt.xticks(ticks=range(1, len(labels_order)+1), labels=labels_order)
    plt.tight_layout()
    plt.show()

    # Bandingkan bentuk distribusi IPK antar klaster pada skala yang sama.
    plt.figure(figsize=(8, 5))
    for label in labels_order:
        sub = df[df['cluster'] == label]
        plt.hist(sub['ipk'], bins=10, alpha=0.5, label=label)
    plt.title('Histogram Overlay IPK per Cluster')
    plt.xlabel('IPK')
    plt.ylabel('Frekuensi')
    plt.legend(title='Cluster')
    plt.tight_layout()
    plt.show()

    # Hitung silhouette coefficient sebagai indikator kualitas pemisahan klaster.
    X = df[['ipk']].values
    y = df['cluster_id'].values
    silhouette_avg = silhouette_score(X, y)
    sample_silhouette_values = silhouette_samples(X, y)

    plt.figure(figsize=(8, 5))
    y_lower = 10
    for i in range(len(labels_order)):
        ith_values = sample_silhouette_values[y == i]
        ith_values.sort()
        size = ith_values.shape[0]
        y_upper = y_lower + size
        plt.fill_betweenx(np.arange(y_lower, y_upper), 0, ith_values)
        plt.text(-0.05, y_lower + 0.5 * size, labels_order[i])
        y_lower = y_upper + 10
    plt.title('Silhouette Plot untuk Cluster IPK')
    plt.xlabel('Silhouette coefficient')
    plt.ylabel('Cluster')
    plt.axvline(x=silhouette_avg, color='red', linestyle='--', label=f'Avg: {silhouette_avg:.2f}')
    plt.legend()
    plt.tight_layout()
    plt.show()


def plot_binary_scatter(df, random_state=42):
    """
    Menampilkan scatter 1D IPK dengan dua meta-klaster: 'Baik' dan 'Cukup'.

    Meta-klaster 'Baik' menggabungkan kategori 'tinggi' dan 'sangat tinggi',
    sedangkan 'Cukup' menggabungkan kategori 'rendah' dan 'cukup'. Visualisasi
    ini digunakan untuk membaca perbedaan kelompok secara lebih sederhana.
    """
    # Bentuk meta-klaster gabungan untuk penyajian hasil yang lebih ringkas.
    df['meta_cluster'] = df['cluster'].apply(lambda x: 'Baik' if x in ['tinggi', 'sangat tinggi'] else 'Cukup')
    order = ['Cukup', 'Baik']
    colors = {'Cukup': '#ff0033', 'Baik': '#ffb700'}
    np.random.seed(random_state)
    plt.figure(figsize=(8, 5))
    for cluster in order:
        sub = df[df['meta_cluster'] == cluster]
        y_jitter = np.random.rand(len(sub))
        plt.scatter(sub['ipk'], y_jitter, marker='x', color=colors[cluster], label=cluster)
    plt.title('K-means Clustering IPK: "Baik" vs "Cukup"')
    plt.xlabel('IPK')
    plt.yticks([])
    plt.grid(axis='x', linestyle='--', alpha=0.5)
    plt.legend(title='Meta-klaster')
    plt.tight_layout()
    plt.show()


def main():
    parser = argparse.ArgumentParser(
        description="Clusterisasi dan visualisasi distribusi IPK dengan K-Means")
    parser.add_argument('--input', '-i', required=True,
                        help="Path ke file Excel input (.xlsx) yang memiliki kolom 'ipk'")
    parser.add_argument('--random-state', '-r', type=int, default=42,
                        help="Seed acak untuk KMeans dan jitter (default: 42)")
    args = parser.parse_args()

    try:
        df = pd.read_excel(args.input)
    except Exception as e:
        print(f"Error membaca file '{args.input}': {e}", file=sys.stderr)
        sys.exit(1)

    if 'ipk' not in df.columns:
        print("Kolom 'ipk' tidak ditemukan di file input!", file=sys.stderr)
        sys.exit(1)

    df = do_clustering(df, random_state=args.random_state)
    plot_distribution(df)
    plot_binary_scatter(df, random_state=args.random_state)

if __name__ == '__main__':
    main()
