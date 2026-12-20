# Muzelyx release regression checklist

This checklist separates automated CI evidence from checks that require a real Android device. Do not mark device checks complete based only on a successful APK build.

## Automated CI checks
- [ ] Gradle debug APK build completes on the exact candidate commit.
- [ ] APK exists and is non-empty.
- [ ] APK ZIP integrity validation passes.
- [ ] SHA-256 is recorded in the workflow summary.
- [ ] Source and license audit passes.
- [ ] Changed files and dependency/license notices are reviewed.
- [ ] Artifact belongs to the same commit that passed the checks.

## Playback checks on a physical device
- [ ] Start, pause, resume, seek, next, previous, and queue reorder.
- [ ] Background playback and media notification controls.
- [ ] Lock-screen controls and headset/Bluetooth media buttons.
- [ ] Dynamic Island expand/collapse, progress, lyric refresh, and track changes.
- [ ] Behavior after app process recreation and device restart.
- [ ] Network loss/recovery for supported online sources.
- [ ] Local file playback with different formats and metadata.

## Library and Studio checks
- [ ] M3U import matches only indexed local tracks and reports skipped entries.
- [ ] M3U export can be reopened and preserves playlist order.
- [ ] Manual LRC import/edit/save/export preserves valid timestamps.
- [ ] Translation and romanization remain aligned after blank lines and app restart.
- [ ] Lyrics cache clear requires confirmation and updates displayed size/count.
- [ ] Listening statistics do not claim listening duration unless session tracking is implemented.

## Visual and compatibility checks
- [ ] AMOLED black remains consistent across screens, dialogs, sheets, and system bars.
- [ ] Text, focus, disabled controls, and error states remain legible.
- [ ] Test minimum supported Android version and a current Android version.
- [ ] Check small screens, large font settings, rotation, and accessibility touch targets.
- [ ] Observe battery use and playback stability during an extended session.

## Release decision
A green CI run is necessary but not sufficient. If any device check is not performed, leave it unchecked and state that limitation in the release notes.
