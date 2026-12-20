# Muzelyx development roadmap

This file is the durable project brief for continuing development even if the chat context is unavailable. Keep the repository private.

## Product direction
- Android-native Kotlin + Jetpack Compose music player.
- Always-on AMOLED black visual system; green accent is configurable only as an accent.
- Simple navigation: Home, Explore, Library, Studio.
- Preserve the existing player, playback service, media notification, queue, Dynamic Island, and local library behavior.
- Use Auralis (Shreyanshh071/Auralis) as a feature reference only unless GPL-3.0 source is deliberately adapted with all corresponding license obligations met.

## Implemented or already present
- [x] Existing local and supported online playback stack.
- [x] Background playback, media notification, queue, history, favorites, playlists, downloads.
- [x] Catalog search and artist/album details.
- [x] LRCLIB lyrics with Lyrics.ovh plain-text fallback; line-synced LRC.
- [x] Equalizer and Dynamic Island.
- [x] AMOLED theme, black system bars, simplified home/navigation.
- [x] Studio tools: chord transposer, M3U editor/library integration, local lyrics notebook.
- [x] M3U import to local Koleksi playlists by matching EXTINF metadata/filename against indexed MediaStore tracks; playlist playback uses the existing local playback queue.
- [x] Export local playlists to M3U using track metadata and MediaStore content URIs; cross-app access may require media permission.
- [x] Persistent offline lyric cache (180-day expiry, up to 500 entries, local-only storage).
- [x] Studio cache manager showing stored entry count/estimated size with confirmation-based clear.
- [x] Manual sidecar LRC editor: import, edit, save as the current track's offline lyric source, and export; timestamped line sync only.
- [x] Per-line manual translation and romanization editor with persistent offline storage and player display; no fabricated automatic translations.
- [x] Local listening statistics: top-track ranking and recent history; displayed counts are not listening-time measurements.
- [x] CI build and APK archive validation for Muzelyx 5.4 (versionCode 14); physical-device validation remains outstanding.

## Priority implementation plan
### P0 — Stability and core player
- [ ] Test local playback, supported online playback, pause/resume, seek, next/previous, queue reorder, queue persistence/recovery, notification controls, background playback, headset controls, and Dynamic Island on a physical Android device.
- [ ] Audit every screen, dialog, sheet, and system overlay for AMOLED-black backgrounds and legible contrast.
- [ ] Add graceful loading, empty, offline, and error states.
- [ ] Verify Android 8+ behavior and current target SDK behavior; test on real devices before calling a release stable.
- [ ] Add regression checks for lyric cache persistence, M3U import/export, manual LRC editing, translation/romanization alignment, and backup/restore.

### P1 — Lyrics
- [x] Persistent offline lyric cache with explicit cache management.
- [x] Manual LRC editing and sidecar import/export (line timestamps only).
- [x] Per-line manual translation and romanization, stored offline and shown under the source lyric.
- [ ] Improve metadata matching and provider selection without bypassing provider terms.
- [x] Add translation/romanization import and export that preserves blank-line alignment (plain-text sidecar files; manual alignment).
- [ ] Word-level karaoke only when a lawful provider actually supplies word timestamps; never fabricate timing from line-level LRC.
- [ ] Player lyrics/queue tabs and robust synchronization after seeking or track changes.

### P2 — Library and playback
- [x] Local M3U import/export and playlist playback through the existing queue.
- [ ] Advanced M3U path resolution, richer metadata matching, and explicit duplicate/permission reporting.
- [ ] Download manager with progress, cancellation, storage controls, and offline availability.
- [x] Sleep timer with end-of-track option, visible MM:SS remaining time, cancellation, optional 10-second fade-out, and playback-service-owned background behavior; physical-device validation remains outstanding.
- [ ] Gapless playback and crossfade only where supported by the active Media3 player, source format, and output route; avoid claiming bit-perfect or gapless behavior without tests.
- [x] Persist cleared queues and checkpoint the current queue position every five seconds while the app's playback polling is active; background-service-owned checkpointing and physical restart validation remain outstanding.
- [ ] Artwork cache controls.
- [ ] Cross-service playlist sync only through supported provider APIs and compliant authentication.

### P3 — Listening intelligence
- [x] Local top-track ranking and recent playback history.
- [ ] Accurate listening-session duration with clear rules for pauses, seeking, interruptions, and background playback.
- [ ] Top artists/albums, date-range statistics, and local recap/Wrapped with export/reset controls.
- [ ] Do not collect or upload listening data without clear consent.

### P4 — Sound Studio
- [ ] Device-compatible equalizer presets and custom presets.
- [ ] Loudness/normalization controls only where technically supported.
- [ ] Audio effects with safe defaults and clear device compatibility.
- [ ] Avoid processing that conflicts with Android audio effects or the active output route.

### P5 — Optional connected features
- [ ] Listen Together requires a maintained backend, real-time transport, user authentication, abuse controls, and privacy policy.
- [ ] Cross-device Connect requires secure pairing and a defined protocol.
- [ ] YouTube Music/Spotify playlist sync requires supported APIs, compliant authentication, and provider policy review.
- [ ] Discord Rich Presence is optional and depends on a supported Android integration path.
- [ ] Never embed private API keys, OAuth client secrets, or server credentials in the APK.

## Release gates
1. Keep active feature work isolated on `feature/**` branches; do not push experimental changes directly to `main`.
2. Build the exact latest commit in GitHub Actions and verify the raw APK byte size, SHA-256, and archive integrity.
3. Run the source/license audit and review every changed source file and dependency notice.
4. Merge only after required CI checks pass. A successful build proves compilation and archive integrity, not runtime behavior.
5. Do not publish a stable release until physical-device tests pass and the release notes describe the verified scope.
6. Never pad APK size with dummy assets. Size growth must come from useful code, resources, or properly licensed assets.

## Licensing constraints
- The inherited app and NewPipeExtractor include GPL-licensed components; preserve notices and comply with the applicable GPL terms.
- `LICENSE-MIT` applies only to the independently authored Studio module identified as MIT, not the combined application.
- Do not claim the complete app is MIT.
- Do not copy Auralis code/assets unless intentionally complying with GPL-3.0 and preserving required notices/source availability for distributed binaries.
