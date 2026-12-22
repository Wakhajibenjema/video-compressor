# Wakhaji Video Compressor v2

**Hardware-accelerated HEVC (H.265) video compression for Android using FFmpeg and MediaCodec.**

Wakhaji Video Compressor adalah script Python yang membantu mengompres video langsung dari perangkat Android melalui Termux. Script ini menggunakan hardware encoder HEVC MediaCodec agar proses encoding dapat berjalan lebih cepat pada perangkat yang mendukungnya.

## Fitur

- Kompresi video ke format HEVC (H.265).
- Menggunakan hardware encoder `hevc_mediacodec`.
- Pilihan kualitas: HIGH, MEDIUM HIGH, MEDIUM, dan LOW.
- Mendukung satu video, beberapa video, atau seluruh video dalam folder.
- Mode **Full Video** dan **Clip Video**.
- Pengaturan suffix untuk nama file hasil.
- Menampilkan progress, kecepatan encoding, dan estimasi waktu.
- File video asli tetap dipertahankan dan tidak ditimpa.

---

## 1. Persiapan

Pastikan perangkat Android sudah memiliki Termux.

Jalankan perintah berikut di Termux:

```bash
pkg update && pkg upgrade -y
pkg install python ffmpeg -y
termux-setup-storage
```

Saat Android meminta izin akses penyimpanan, pilih **Izinkan / Allow**.

Periksa instalasi FFmpeg:

```bash
ffmpeg -version
```

### Periksa dukungan hardware encoder

Jalankan:

```bash
ffmpeg -encoders | grep hevc_mediacodec
```

Jika encoder `hevc_mediacodec` muncul, berarti FFmpeg pada perangkat tersebut mengenali encoder HEVC MediaCodec.

> **Catatan:** Tidak semua perangkat Android menyediakan hardware encoder yang dibutuhkan. Kompatibilitas bergantung pada chipset, versi Android, dan build FFmpeg.

---

## 2. Penting: Aktifkan Wake Lock

Sebelum menjalankan proses encoding, aktifkan Wake Lock:

```bash
termux-wake-lock
```

Wake Lock membantu menjaga CPU tetap aktif ketika layar perangkat mati. Ini dapat mengurangi kemungkinan proses encoding terhenti karena perangkat masuk ke kondisi tidur.

Disarankan juga untuk:

- Mengizinkan Termux berjalan di latar belakang.
- Mengatur baterai Android agar tidak membatasi aktivitas Termux.
- Menghubungkan perangkat ke charger saat memproses banyak video.

**Setelah seluruh proses selesai atau dibatalkan, lepaskan Wake Lock:**

```bash
termux-wake-unlock
```

Jangan lupa menjalankan perintah tersebut agar perangkat tidak terus dipertahankan dalam kondisi aktif.

---

## 3. Siapkan Folder Kerja

Buat folder khusus untuk script dan video:

```bash
mkdir -p ~/storage/shared/encode
```

Simpan `compress.py` dan video yang ingin dikompres di dalam folder tersebut.

Contoh struktur folder:

```text
Internal Storage/
└── encode/
    ├── compress.py
    ├── video1.mp4
    ├── video2.mp4
    └── video3.mkv
```

File hasil kompresi nantinya juga akan disimpan di folder `encode`.

---

## 4. Jalankan Script

Masuk ke folder kerja:

```bash
cd ~/storage/shared/encode
```

Jalankan script:

```bash
python compress.py
```

Script akan menampilkan daftar video yang ditemukan di folder.

---

## 5. Pilih Video

Tersedia tiga cara memilih video:

| Pilihan | Fungsi |
|---|---|
| Nomor video | Memilih satu video |
| `M` | Memilih beberapa video |
| `A` | Memilih semua video |

Jika memilih beberapa video atau semua video, proses encoding akan dilakukan **satu per satu secara berurutan**, bukan bersamaan.

---

## 6. Pilih Mode Kompresi

### Full Video

Mengompres seluruh durasi video.

### Clip Video

Mengompres hanya bagian video yang dipilih berdasarkan waktu mulai dan waktu selesai.

Format waktu yang didukung:

```text
HH:MM:SS
MM:SS
```

Contoh:

```text
Waktu mulai : 00:10:00
Waktu selesai: 00:15:00
```

Artinya, script akan mengambil bagian video dari menit ke-10 sampai menit ke-15, lalu langsung mengompresnya ke HEVC.

---

## 7. Pilih Kualitas Video

Tersedia empat profil bitrate:

| Profil | Target bitrate video |
|---|---:|
| HIGH | 3000 kbps |
| MEDIUM HIGH | 2500 kbps |
| MEDIUM | 2000 kbps |
| LOW | 1500 kbps |

Semakin tinggi bitrate, umumnya kualitas gambar semakin terjaga dan ukuran file semakin besar.

Semakin rendah bitrate, ukuran file cenderung lebih kecil, tetapi detail gambar dapat berkurang.

Hasil akhir dapat berbeda tergantung karakteristik video sumber. Bitrate merupakan target rata-rata, bukan jaminan ukuran file.

---

## 8. Atur Nama File Hasil

Script menyediakan pilihan suffix atau nama tambahan.

Contoh:

Nama file sumber:

```text
FILM.mp4
```

Suffix yang dimasukkan:

```text
Wakhaji
```

Contoh nama hasil:

```text
FILM_Wakhaji_HEVC_1500k.mp4
```

Pada mode Clip, nama hasil juga mencantumkan rentang waktu clip.

Jika nama file hasil sudah digunakan, script akan membuat nama alternatif agar file sebelumnya tidak tertimpa.

---

## 9. Proses Encoding

Saat encoding berlangsung, script menampilkan informasi seperti:

- Nama file yang sedang diproses.
- Progress encoding.
- Kecepatan encoding.
- Estimasi waktu selesai.
- Status proses setiap video.

Untuk pemrosesan banyak video, script akan melanjutkan ke video berikutnya setelah video sebelumnya selesai.

---

## 10. Lokasi Hasil

File hasil kompresi disimpan di folder yang sama dengan file sumber.

Contoh:

```text
encode/
├── compress.py
├── FILM.mp4
└── FILM_Wakhaji_HEVC_1500k.mp4
```

**File asli tidak dihapus dan tidak diubah.**

---

## 11. Menghentikan Proses

Untuk membatalkan encoding, tekan:

```text
CTRL + C
```

Script akan menghentikan proses dan berusaha membersihkan file hasil yang belum selesai dibuat.

Jika tidak ada proses encoding lain yang berjalan, lepaskan Wake Lock:

```bash
termux-wake-unlock
```

---

## 12. Hasil Pengujian

**Berhasil diuji pada Infinix XPad.**

Wakhaji Video Compressor v2 telah berhasil dijalankan pada perangkat **Infinix XPad**. Dalam pengujian, hardware encoder HEVC MediaCodec dapat digunakan, hasil video dapat diputar dengan normal, dan audio tetap sinkron dengan video.

Salah satu pengujian menggunakan video sumber berukuran sekitar **2,12 GB**. Dengan target bitrate 1500 kbps, hasil kompresi menjadi sekitar **396 MB**.

Hasil tersebut merupakan contoh pengujian, bukan jaminan ukuran atau rasio kompresi untuk semua video.

### Bagaimana dengan perangkat Android lainnya?

Silakan dicoba! Namun, script ini belum diuji pada semua tipe HP dan tablet Android.

Tidak semua perangkat menyediakan hardware encoder HEVC MediaCodec yang dibutuhkan. Periksa dukungan encoder dengan perintah berikut:

```bash
ffmpeg -encoders | grep hevc_mediacodec
```

Jika encoder tersedia, perangkat berpeluang menjalankan script dengan hardware encoding. Jika tidak tersedia, script mungkin tidak dapat berjalan dengan konfigurasi encoder ini.

Kompatibilitas dapat berbeda tergantung chipset, versi Android, dan build FFmpeg yang digunakan.

Pengguna perangkat lain dipersilakan mencoba dan membagikan hasil pengujiannya.

---

## 13. Catatan

- Script menggunakan `hevc_mediacodec` untuk hardware encoding.
- Kecepatan encoding bergantung pada kemampuan perangkat dan karakteristik video.
- Ukuran hasil kompresi dapat berbeda untuk setiap video.
- Jangan menutup paksa Termux saat encoding berlangsung.
- Pastikan ruang penyimpanan mencukupi sebelum memulai.
- Aktifkan Wake Lock sebelum encoding dan lepaskan setelah selesai.

---

**Wakhaji Video Compressor v2**

*Simple, practical, and hardware-accelerated video compression on Android.*
