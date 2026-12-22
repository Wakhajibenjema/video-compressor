WAKHAJI VIDEO COMPRESSOR v2

Panduan Instalasi dan Penggunaan di Android (Termux)

Wakhaji Video Compressor adalah script Python untuk mengompres video menggunakan FFmpeg dengan codec H.265 / HEVC.

Fitur:

- Kompres video dengan beberapa pilihan kualitas.
- Full Video Compression.
- Clip / potong video berdasarkan waktu.
- Batch processing untuk beberapa video sekaligus.
- Pilihan nama output.
- Estimasi ukuran hasil kompresi.
- Progress encoding dan estimasi sisa waktu.
- Menggunakan hardware encoder Android MediaCodec jika tersedia.

1. Persiapan

Pastikan sudah menginstal aplikasi Termux.

Buka Termux, kemudian jalankan:

pkg update && pkg upgrade -y

Instal kebutuhan:

pkg install python ffmpeg -y

Berikan izin akses penyimpanan:

termux-setup-storage

Pilih Izinkan ketika Android meminta izin akses file.

2. Memeriksa Instalasi

Periksa Python:

python --version

Periksa FFmpeg:

ffmpeg -version

Periksa FFprobe:

ffprobe -version

Periksa encoder HEVC MediaCodec:

ffmpeg -hide_banner -encoders | grep hevc_mediacodec

Jika muncul "hevc_mediacodec", encoder tersedia.

3. Menyiapkan Folder

Buat folder khusus untuk menyimpan script dan video.

mkdir -p ~/storage/shared/encode

Struktur folder:

Internal Storage/
└── encode/
    ├── compress.py
    ├── video1.mp4
    ├── video2.mp4
    └── video3.mkv

Salin file "compress.py" dan video yang ingin dikompres ke folder tersebut.

4. Menjalankan Script

Masuk ke folder encode:

cd ~/storage/shared/encode

Jalankan:

python compress.py

Script akan menampilkan daftar video yang tersedia.

5. Pilihan Penggunaan

A. Memilih Video

Tersedia pilihan:

- Memilih satu video.
- Memilih beberapa video.
- Memproses semua video.

B. Memilih Mode

1. Full Video

Mengompres seluruh durasi video.

2. Clip / Potong Video

Mengambil bagian video berdasarkan waktu mulai dan selesai.

Contoh:

Mulai   : 00:10:00
Selesai : 00:15:00

Hasilnya adalah video berdurasi 5 menit.

C. Memilih Kualitas

Kualitas| Bitrate
HIGH| 3000 kbps
MEDIUM HIGH| 2500 kbps
MEDIUM| 2000 kbps
LOW| 1500 kbps

D. Nama Output

Tersedia dua pilihan:

- Nama otomatis.
- Custom suffix sesuai keinginan.

Contoh nama hasil:

FILM_Wakhaji_HEVC_1500k.mp4

6. Lokasi Hasil Kompresi

Semua hasil kompresi otomatis tersimpan di folder yang sama dengan video sumber.

Contoh:

Internal Storage/
└── encode/
    ├── compress.py
    ├── FILM.mp4
    └── FILM_HEVC_1500k.mp4

File asli tidak dihapus dan tidak ditimpa.

7. Menjalankan Encoding di Latar Belakang

Agar proses encoding tidak mudah terhenti ketika layar HP mati, jalankan:

termux-wake-lock

Pastikan Termux mendapatkan izin berjalan di latar belakang melalui pengaturan Android.

Untuk melepaskan wakelock setelah selesai:

termux-wake-unlock

Sebaiknya HP tetap terhubung ke charger dan memiliki ventilasi yang baik selama proses encoding.

8. Membatalkan Encoding

Jika ingin menghentikan proses:

Tekan:

CTRL + C

File hasil yang belum selesai akan dibersihkan oleh script.

9. Tips Penggunaan

- Pastikan ruang penyimpanan mencukupi.
- Jangan menutup paksa aplikasi Termux.
- Hindari menjalankan banyak aplikasi berat saat encoding.
- Encoding video berdurasi panjang membutuhkan waktu dan daya baterai.
- Hasil kompresi bergantung pada bitrate, resolusi, kompleksitas gambar, dan karakteristik video sumber.

---

WAKHAJI VIDEO COMPRESSOR v2

Powered by FFmpeg + Python