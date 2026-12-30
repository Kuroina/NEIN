# NEIN · Panduan cepat

[English](README.md) · [Katalog skill](SKILLS.md) · [Panduan Studio](PLAYGROUND.md) · [Kontribusi](CONTRIBUTING.md)

NEIN menyusun urutan panduan kerja dari permintaan bahasa Indonesia, Inggris, atau campuran. Kamu bisa meninjau dan mengubah rencana sebelum menyerahkannya ke asisten. NEIN tidak menjalankan langkah tersebut secara otomatis.

## Pratinjau lokal 0.10.0

Dari folder sumber jalankan `python -I -B nein.py --playground --language id`, pilih **Lite** dan coba `diagnosing-bugs lalu cek lagi`. Tinjau saran tahap kedua sebelum mengonfirmasi. [Panduan Lite](LITE.md) menjelaskan batas konteks dan cara menguji. Tautan unduhan di bawah mengarah ke versi publik.

## Coba di laptop

1. Siapkan Python 3.10 atau lebih baru. Unduh [nein.pyz](https://github.com/Kuroina/NEIN/releases/latest/download/nein.pyz) dan [periksa checksum](RELEASING.md#verify-a-download).
2. Buka terminal di folder unduhan. Jika perintah `python` tidak tersedia, coba `py -3` di Windows atau `python3` di Linux dan macOS.
3. Jalankan dua perintah berikut.

```sh
python -I nein.pyz --doctor
python -I nein.pyz --playground --language id
```

Setelah browser terbuka, pilih **Alur kerja**. Jangan bagikan URL sesi. Tekan Ctrl+C di terminal untuk menutup Studio.

| Coba ketik | Yang perlu diperiksa |
| --- | --- |
| `benerin kode abis itu cek keamanan` | Pengembangan kode muncul sebelum pemeriksaan keamanan. |
| `Cari penyebab bug lalu verifikasi hasil perbaikannya` | Diagnosis dan verifikasi menjadi dua tahap. |
| `Zotero atau Pandoc?` | Pilih salah satu opsi untuk melanjutkan. |

Buka JSON untuk memeriksa `executed: false`. Jika ada tahap yang belum cocok, periksa saran atau ubah tahap itu. Rencana yang belum lengkap masih berupa draf.

## Pilih sesuai kebutuhan

- **Core** langsung tersedia dan berjalan offline tanpa model.
- **Semantic E5** memerlukan [runtime dan dua file model terpisah](SEMANTIC.md). Saran perlu dikonfirmasi. Jika laptop sibuk, Core bisa mengambil alih.
- **Integrasi** memerlukan [kode sumber dan dependensi tambahan](INTEGRATIONS.md). Beberapa alat mengakses jaringan saat dijalankan.

Jika menemukan rute yang keliru, kirim [contoh sintetis](https://github.com/Kuroina/NEIN/issues/new/choose) beserta hasil yang diharapkan. Hapus nama, data pribadi, alamat sesi dan isi dokumen asli. Ikuti [prosedur keamanan](SECURITY.md) untuk laporan sensitif.
