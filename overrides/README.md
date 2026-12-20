# Muzelyx 4.0 — Major Update

Pemutar musik Android berbasis Kotlin dan Jetpack Compose dengan antarmuka gelap yang terinspirasi alur penggunaan aplikasi streaming modern.

## Fitur yang sudah ada

- Beranda bergaya Spotify dengan akses cepat ke Favorit, Riwayat, Koleksi, dan Jelajahi.
- Pemutaran latar belakang, antrean, playlist, favorit, riwayat, dan file musik lokal.
- Mini-player dan Dynamic Island mengambang.
- Pencarian lirik multi-sumber: LRCLIB diprioritaskan, Lyrics.ovh menjadi fallback teks biasa.
- Equalizer, unduhan, serta pengelolaan koleksi.
- Pemulihan URL streaming dan retry sumber setelah kegagalan pemutaran.
- Dynamic Island 3.2: seek bar interaktif saat diperluas, progres pemutaran, animasi pergantian lirik, dan pengurangan permintaan lirik berulang.
- Ikon launcher monokrom dengan latar hitam.
- Studio 4.0: chord transposer, editor playlist M3U, dan catatan musik lokal.

## Studio 4.0

- **Chord Studio:** transpose progresi chord hingga ±11 semitone.
- **Playlist Studio:** editor teks M3U dan deteksi entri URL.
- **Lyrics Notebook:** catatan musik disimpan lokal di perangkat.

Modul Studio ditulis mandiri dan dilisensikan MIT melalui `LICENSE-MIT`. Kode warisan aplikasi tetap GPL-3.0-or-later dan NewPipeExtractor tetap GPL-3.0-or-later. Karena itu, aplikasi gabungan ini belum diklaim berlisensi MIT secara keseluruhan.

## Tahap fitur berikutnya

Acuan fitur dari aplikasi musik lain dipakai untuk menyusun prioritas, bukan menyalin kode atau aset. Rencana pengembangan:
1. Lirik per kata dan terjemahan lirik.
2. Chord gitar di atas lirik, transpose, capo, dan diagram chord.
3. Ekspor lirik menjadi poster gambar atau video pendek.
4. Impor playlist melalui tautan Spotify/Apple Music serta format M3U/CSV, dengan pencocokan lagu ke sumber yang tersedia.
5. Statistik mendengarkan, recap, dan streak lokal.
6. Cadangan dan pemulihan pustaka/pengaturan.

Fitur yang memerlukan layanan eksternal akan dibuat opsional dan dijelaskan sumber data serta izin yang dibutuhkan. Tidak akan ada klaim bahwa katalog streaming pihak ketiga selalu tersedia atau bebas iklan.

## Build APK

GitHub Actions menjalankan workflow **Build APK** pada branch utama, `rebuild/**`, dan `feature/**`.

1. Buka tab **Actions**.
2. Pilih workflow **Build APK**.
3. Buka hasil build yang berhasil.
4. Unduh artifact **Muzelyx-apk**.

## Privasi dan lisensi

Repository dapat tetap **private** untuk pengembangan pribadi. Basis kode proyek menggunakan lisensi **GPL-3.0-or-later**. Dependensi dan komponen pihak ketiga tetap mengikuti lisensinya masing-masing; daftar atribusi ada di `THIRD_PARTY_NOTICES.txt`.

Situs resmi Auvalys yang diperiksa tidak mempublikasikan lisensi kode sumber terbuka. Karena itu tidak ada lisensi Auvalys yang dapat diadopsi. Implementasi fitur di proyek ini ditulis sendiri dan tetap mengikuti lisensi proyek serta dependensinya.

## Catatan sumber musik

Aplikasi menyediakan pemutaran dari sumber yang diintegrasikan proyek serta file audio lokal. Ketersediaan layanan online dapat berubah mengikuti kebijakan dan perubahan teknis penyedia. Tidak ada jaminan bahwa layanan pihak ketiga selalu tersedia atau bebas iklan.
