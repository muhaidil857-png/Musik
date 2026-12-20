# Muzelyx 5.4 — AMOLED redesign and lyric companions

Muzelyx adalah pemutar musik Android berbasis Kotlin, Jetpack Compose, dan AndroidX Media3. Versi 5.3 melanjutkan perombakan antarmuka dengan Auralis (Shreyanshh071/Auralis) sebagai referensi fitur dan pengalaman pengguna.

## Arah desain

- **AMOLED selalu aktif:** latar aplikasi, status bar, navigation bar, beranda, Studio, dan permukaan utama memakai hitam murni (#000000). Tidak ada mode terang atau latar dinamis berwarna.
- **Navigasi ringkas:** Beranda, Jelajahi, Koleksi, dan Studio.
- **Beranda disederhanakan:** pencarian cepat, akses Favorit/Riwayat/Koleksi/Jelajahi, lanjutkan mendengarkan, favorit, dan rekomendasi.
- **Permukaan sekunder** memakai hitam sangat gelap agar tetap hemat piksel pada panel AMOLED dan elemen tetap terbaca.
- Mini-player dan Dynamic Island tetap dipertahankan.

## Fitur yang sudah tersedia di basis Muzelyx

- Pemutaran musik dari sumber yang sudah terintegrasi dan file audio lokal.
- Pemutaran latar belakang, notifikasi media, antrean, riwayat, favorit, playlist, dan unduhan.
- Pencarian katalog dan halaman artis/album.
- Lirik LRCLIB dengan fallback teks biasa Lyrics.ovh; lirik tersinkronisasi per baris.
- Equalizer, Dynamic Island, dan pengaturan overlay.
- Chord Studio, Playlist Studio (impor M3U ke playlist lokal, pemutaran playlist, dan ekspor M3U), LRC Editor (impor, edit, simpan offline per lagu, dan ekspor sidecar LRC), Lyrics Notebook, dan Listening Stats lokal (peringkat lagu teratas dan riwayat terbaru).

## Sasaran kesetaraan fitur dengan Auralis

Daftar berikut merupakan sasaran pengembangan, bukan klaim bahwa semuanya sudah selesai. Fitur akan diintegrasikan bertahap, diuji, dan ditandai tersedia setelah benar-benar berfungsi.

1. Lirik sinkron per kata/suku kata, banyak penyedia, terjemahan, romanisasi, cache offline, serta pemilihan sumber lirik.
2. Pemutar layar penuh yang lebih lengkap: tab lirik/antrian, animasi cover, artwork resolusi tinggi, Canvas jika sumber mendukung, serta gestur seek.
3. Sinkronisasi playlist lintas layanan dan pencocokan metadata tingkat lanjut; impor M3U lokal dasar sudah tersedia di Studio.
4. Statistik mendengarkan, top lagu/artis, riwayat waktu dengar, recap/Wrapped lokal.
5. Download playlist, cache offline yang terukur, kualitas audio, sleep timer, gapless playback, crossfade, dan pemulihan antrean.
6. Sound Studio: equalizer lanjutan, preset, normalisasi volume, efek audio, dan kontrol pemrosesan yang kompatibel dengan perangkat.
7. Listen Together dan kontrol lintas perangkat hanya jika backend, autentikasi, keamanan, serta sinkronisasi real-time tersedia.
8. Pengaturan sederhana: tampilan, kualitas audio, lirik, penyimpanan, privasi, dan backup/restore.

Halaman Listening Stats menampilkan peringkat lagu yang sudah diputar dan riwayat terbaru dari data lokal yang telah tersedia. Halaman ini tidak mengklaim menghitung durasi dengar atau persentase lagu yang selesai.

## Batasan integrasi

- Fitur yang membutuhkan akun, server, API key, layanan cloud, atau layanan eksternal tidak akan ditampilkan sebagai fitur aktif sebelum konfigurasi dan backend tersedia.
- Ketersediaan YouTube Music dan sumber pihak ketiga dapat berubah karena kebijakan penyedia dan perubahan teknis.
- Tidak ada kredensial rahasia yang ditanam ke APK. Fitur cloud memerlukan konfigurasi aman.
- Pengembangan memprioritaskan kompatibilitas Android, konsumsi baterai, dan stabilitas sebelum efek visual berat.

## Lisensi dan atribusi

Auralis (Shreyanshh071/Auralis) menggunakan **GPL-3.0**. Versi ini menggunakan repository tersebut sebagai referensi fitur dan tidak menyalin kode atau asetnya. Basis kode warisan Muzelyx dan NewPipeExtractor memiliki komponen GPL; atribusi dan lisensi dependensi dipertahankan. Modul independen yang sebelumnya ditandai MIT tetap terpisah, tetapi aplikasi gabungan tidak diklaim MIT.

Referensi: https://github.com/Shreyanshh071/Auralis

## Build APK

GitHub Actions menjalankan workflow **Build APK** untuk branch `release/**`.

1. Buka tab Actions pada repository.
2. Pilih workflow **Build APK**.
3. Tunggu status berhasil.
4. Unduh artifact **Muzelyx-apk** dari run terbaru.

Repository pengembangan tetap private. Build CI belum berarti aplikasi telah diuji pada perangkat fisik.


## Catatan Playlist Studio 5.2

- File M3U diimpor dengan pencocokan `#EXTINF`/nama file terhadap lagu yang sudah terindeks oleh MediaStore Android.
- Hanya lagu lokal yang cocok yang dimasukkan ke playlist Koleksi; tombol Putar mengirim daftar tersebut ke antrean pemutar yang sudah ada.
- Entri URL streaming, path yang tidak ditemukan, dan format yang tidak cocok dilewati dengan ringkasan jumlah entri.
- Ekspor membentuk M3U dari metadata playlist dan URI MediaStore. Aplikasi lain mungkin memerlukan izin media yang sesuai.
- Build CI membuktikan kompilasi dan integritas APK, bukan pengujian runtime pada perangkat fisik.

## Catatan LRC Editor 5.3

- Editor bekerja pada lagu yang sedang diputar dan menerima file sidecar .lrc atau teks LRC yang ditempelkan langsung.
- Baris bertimestamp valid disimpan ke cache lirik lokal dengan prioritas atas hasil provider untuk kombinasi judul, artis, dan durasi yang sama.
- Lirik manual tersedia offline melalui pemuat lirik yang sudah ada; pengguna dapat mengekspor teks sebagai file .lrc.
- Format timestamp yang didukung adalah [mm:ss], [mm:ss.xx], atau [mm:ss.xxx]. Baris tanpa timestamp tidak dapat disinkronkan.
- Editor tidak membuat timestamp otomatis dan tidak mengklaim sinkronisasi per kata.


## Catatan Lyrics Companion 5.4

- Pengguna dapat memasukkan terjemahan dan romanisasi secara manual, satu baris untuk setiap baris lirik sumber.
- Data pendamping disimpan secara lokal bersama cache lirik dan ditampilkan di bawah teks asli pada layar lirik.
- Tidak ada terjemahan atau romanisasi otomatis, tidak ada klaim hasil mesin, dan tidak ada API eksternal tambahan.
- Baris kosong dapat digunakan untuk menjaga keselarasan dengan lirik sumber.
