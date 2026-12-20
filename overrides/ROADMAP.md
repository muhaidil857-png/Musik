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
- [x] Muzelyx 5.3 debug APK CI build and archive validation; physical-device validation remains outstanding.

## Priority implementation plan
### P0 — Stability and core player
- [x] CI compilation for the current 5.0 branch passes.
- [ ] Test local playback, supported online playback, pause/resume, seek, next/previous, queue reorder, queue persistence, notification controls, background playback, headset controls, and Dynamic Island on a physical Android device.
- [ ] Audit every screen, dialog, sheet, and system overlay for AMOLED-black backgrounds and legible contrast.
- [ ] Add graceful loading, empty, offline, and error states.
- [ ] Verify Android 8+ behavior and current target SDK behavior; test on real devices before calling a release stable.

### P1 — Lyrics
- [x] Persistent offline lyric cache with explicit cache management.
- [ ] Better metadata matching and provider selection.
- [ ] Translation and romanization display where a lawful, reliable source exists.
- [ ] Word-level karaoke only when the provider actually supplies word timestamps; do not fabricate timing from line-level LRC.
- [x] Manual lyric editing and sidecar LRC import/export (Muzelyx 5.3; line timestamps only).
- [ ] Player lyrics/queue tabs and robust synchronization after seeking or track changes.

### P2 — Library and playback
- [ ] Advanced M3U path resolution, URL stream support, richer metadata matching, and explicit duplicate/permission reporting.
- [ ] Cross-service playlist sync using supported provider APIs.
- [ ] Download manager with progress, cancellation, storage controls, and offline availability.
- [ ] Sleep timer, gapless playback, crossfade, and queue recovery where supported by Media3 and the source.
- [ ] Artwork cache, animation preferences, and playback quality controls.

### P3 — Listening intelligence
- [ ] Privacy-first local listening history and session tracking.
- [ ] Top tracks, artists, albums, listening time, and date-range statistics.
- [ ] Local recap/Wrapped with export and reset controls.
- [ ] Do not collect or upload listening data without clear consent.

### P4 — Sound Studio
- [ ] Device-compatible equalizer presets and custom presets.
- [ ] Loudness/normalization controls only where technically supported.
- [ ] Audio effects with safe defaults and clear device compatibility.
- [ ] Avoid adding processing that conflicts with Android audio effects or the active output route.

### P5 — Optional connected features
- [ ] Listen Together requires a maintained backend, real-time transport, user authentication, abuse controls, and privacy policy.
- [ ] Cross-device Connect requires secure pairing and a defined protocol.
- [ ] YouTube Music/Spotify playlist sync requires supported APIs, compliant authentication, and provider policy review.
- [ ] Discord Rich Presence is optional and depends on a supported Android integration path.
- [ ] Never embed private API keys, OAuth client secrets, or server credentials in the APK.

## Release gates
1. Keep active feature work isolated on `feature/**` branches and merge only after exact-head CI and license checks pass.
2. Build the exact latest commit in GitHub Actions and verify the raw APK byte size, SHA-256, and archive integrity.
3. Review changed source and license notices; keep the repository private.
4. Do not merge to `main` or publish a stable release until CI is green and the release scope is accurately documented. Physical-device testing is required before claiming runtime stability.
5. Never pad APK size with dummy assets. Size growth must come from useful code, resources, or properly licensed assets.

## Licensing constraints
- The inherited app and NewPipeExtractor include GPL-licensed components; preserve notices and comply with the applicable GPL terms.
- `LICENSE-MIT` applies only to the independently authored Studio module identified as MIT, not the combined application.
- Do not claim the complete app is MIT.
- Do not copy Auralis code/assets unless intentionally complying with GPL-3.0 and preserving required notices/source availability for distributed binaries.
