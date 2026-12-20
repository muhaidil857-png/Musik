#!/usr/bin/env python3
"""Apply small, reviewable source patches to the unpacked Android project."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()

# Improve sleep timer controls: live countdown and additional duration presets.
view_model = root / "app/src/main/java/com/simplemusic/app/MusicViewModel.kt"
vm_source = view_model.read_text(encoding="utf-8")
state_anchor = """    var sleepEndsAt by mutableLongStateOf(0L)
        private set
"""
remaining_state = """    var sleepRemainingMs by mutableLongStateOf(0L)
        private set
"""
if remaining_state not in vm_source:
    if state_anchor not in vm_source:
        raise SystemExit("Patch anchor not found: sleep timer state")
    vm_source = vm_source.replace(state_anchor, state_anchor + remaining_state, 1)

old_method = """    fun setSleep(minutes: Int) {
        sleepJob?.cancel()
        if (minutes <= 0) {
            sleepEndsAt = 0L
            return
        }
        sleepEndsAt = System.currentTimeMillis() + minutes * 60_000L
        sleepJob = viewModelScope.launch {
            delay(minutes * 60_000L)
            controller?.pause()
            sleepEndsAt = 0L
        }
    }
"""
new_method = """    fun setSleep(minutes: Int) {
        sleepJob?.cancel()
        if (minutes <= 0) {
            sleepEndsAt = 0L
            sleepRemainingMs = 0L
            return
        }
        val durationMs = minutes * 60_000L
        sleepEndsAt = System.currentTimeMillis() + durationMs
        sleepRemainingMs = durationMs
        sleepJob = viewModelScope.launch {
            while (sleepRemainingMs > 0L) {
                delay(1_000L)
                sleepRemainingMs = (sleepEndsAt - System.currentTimeMillis()).coerceAtLeast(0L)
            }
            controller?.pause()
            sleepEndsAt = 0L
            sleepRemainingMs = 0L
        }
    }
"""
if old_method in vm_source:
    vm_source = vm_source.replace(old_method, new_method, 1)
elif new_method not in vm_source:
    raise SystemExit("Patch anchor not found: sleep timer method")
view_model.write_text(vm_source, encoding="utf-8")

player_ui = root / "app/src/main/java/com/simplemusic/app/PlayerUi.kt"
ui = player_ui.read_text(encoding="utf-8")
old_ui = """                            val remain = ((vm.sleepEndsAt - System.currentTimeMillis()) / 60_000L + 1).coerceAtLeast(1)
                            if (vm.sleepEndsAt > 0) {
                                DropdownMenuItem(text = { Text("Timer aktif: $remain menit lagi") }, onClick = { sleepMenu = false })
                            }
                            listOf(0 to "Matikan timer", 15 to "15 menit", 30 to "30 menit", 60 to "60 menit")
"""
new_ui = """                            val remainSeconds = (vm.sleepRemainingMs / 1_000L).coerceAtLeast(0L)
                            val remainLabel = "%02d:%02d".format(remainSeconds / 60L, remainSeconds % 60L)
                            if (vm.sleepEndsAt > 0) {
                                DropdownMenuItem(text = { Text("Timer aktif: $remainLabel lagi") }, onClick = { sleepMenu = false })
                            }
                            listOf(0 to "Matikan timer", 5 to "5 menit", 10 to "10 menit", 15 to "15 menit", 30 to "30 menit", 45 to "45 menit", 60 to "60 menit", 90 to "90 menit", 120 to "2 jam")
"""
if old_ui in ui:
    ui = ui.replace(old_ui, new_ui, 1)
elif new_ui not in ui:
    raise SystemExit("Patch anchor not found: sleep timer menu")
player_ui.write_text(ui, encoding="utf-8")
print("- add live mm:ss sleep timer countdown and expanded duration presets")

repo = root / "app/src/main/java/com/simplemusic/app/Repo.kt"
source = repo.read_text(encoding="utf-8")

replacements = [
    (
        "System.currentTimeMillis() - e.second < 2 * 3600_000L",
        "System.currentTimeMillis() - e.second < 15 * 60_000L",
        "shorten signed-stream URL cache lifetime to 15 minutes",
    ),
    (
        "    fun invalidate(id: String) {\n        cache.remove(id)\n        forcePipe.add(id)\n    }",
        "    fun invalidate(id: String) {\n        cache.remove(id)\n        // Re-resolve through the normal InnerTube + NewPipe race after a failed URL.\n        // Skipping InnerTube here can repeat the same stale-source failure.\n        forcePipe.remove(id)\n    }",
        "retry normal source resolution after invalidating a failed stream URL",
    ),
    (
        'sb.append("NadaKu diagnosa pemutaran\\n")',
        'sb.append("Muzelyx playback diagnostics\\n")',
        "update diagnostics branding",
    ),
]

for old, new, description in replacements:
    if old not in source:
        if new in source:
            continue
        raise SystemExit(f"Patch anchor not found: {description}")
    source = source.replace(old, new, 1)

repo.write_text(source, encoding="utf-8")
print("Applied playback reliability patches:")
for _, _, description in replacements:
    print("- " + description)

player_ui = root / "app/src/main/java/com/simplemusic/app/PlayerUi.kt"
ui = player_ui.read_text(encoding="utf-8")
old_ui = """    LazyColumn(Modifier.fillMaxSize(), state = state, contentPadding = PaddingValues(vertical = 40.dp)) {
        itemsIndexed(ly.lines) { i, l ->
            val on = i == active
            Text(
                l.text.ifBlank { "♪" },
                color = if (on || !ly.synced) Color.White else DIM.copy(alpha = 0.75f),
                fontSize = if (on) 24.sp else 19.sp,
                fontWeight = if (on) FontWeight.ExtraBold else FontWeight.Medium,
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable(enabled = ly.synced) { vm.seekTo(l.timeMs) }
                    .padding(vertical = 8.dp)
            )
        }
    }"""
new_ui = """    LazyColumn(Modifier.fillMaxSize(), state = state, contentPadding = PaddingValues(vertical = 40.dp)) {
        item {
            Text(
                "Lirik: ${ly.source}",
                color = DIM,
                fontSize = 12.sp,
                modifier = Modifier.fillMaxWidth().padding(bottom = 14.dp),
                textAlign = TextAlign.Center
            )
        }
        itemsIndexed(ly.lines) { i, l ->
            val on = i == active
            val emphasis by animateFloatAsState(
                targetValue = if (on) 1f else 0f,
                animationSpec = tween(durationMillis = 360),
                label = "lyricLineEmphasis"
            )
            Text(
                l.text.ifBlank { "♪" },
                color = if (on || !ly.synced) Color.White else DIM.copy(alpha = 0.75f),
                fontSize = (19f + 5f * emphasis).sp,
                fontWeight = if (on) FontWeight.ExtraBold else FontWeight.Medium,
                modifier = Modifier
                    .fillMaxWidth()
                    .alpha(0.58f + 0.42f * emphasis)
                    .clickable(enabled = ly.synced) { vm.seekTo(l.timeMs) }
                    .padding(vertical = 9.dp)
            )
        }
    }"""
if old_ui not in ui:
    if new_ui not in ui:
        raise SystemExit("Patch anchor not found: animated lyric line block")
else:
    ui = ui.replace(old_ui, new_ui, 1)
    player_ui.write_text(ui, encoding="utf-8")
    print("- animate active lyric line with smooth size and opacity transitions")

# Improve the system-level Dynamic Island without changing its permission model.
overlay = root / "app/src/main/java/com/simplemusic/app/IslandOverlay.kt"
ov = overlay.read_text(encoding="utf-8")

def overlay_replace(source, old, new, description):
    if old not in source:
        if new in source:
            return source
        raise SystemExit(f"Patch anchor not found in IslandOverlay.kt: {description}")
    return source.replace(old, new, 1)

ov = overlay_replace(
    ov,
    "import android.widget.ImageView",
    "import android.widget.ImageView\nimport android.widget.SeekBar",
    "add SeekBar import",
)
ov = overlay_replace(
    ov,
    "    private var playBtn: ImageButton? = null",
    "    private var playBtn: ImageButton? = null\n    private var progressBar: SeekBar? = null\n    private var lyricRequestedFor: String? = null",
    "add seek bar state",
)
ov = overlay_replace(
    ov,
    "        val ctlLp = LinearLayout.LayoutParams(",
    """        val seek = SeekBar(ctx).apply {
            max = 1000
            progressTintList = android.content.res.ColorStateList.valueOf(Color.WHITE)
            thumbTintList = android.content.res.ColorStateList.valueOf(Color.WHITE)
            progressBackgroundTintList = android.content.res.ColorStateList.valueOf(0x55FFFFFF)
            visibility = View.GONE
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(seekBar: SeekBar?, progress: Int, fromUser: Boolean) {
                    val duration = player.duration
                    if (fromUser && duration > 0L) {
                        val target = (duration * progress.toLong() / 1000L).coerceIn(0L, duration)
                        player.seekTo(target)
                    }
                }
                override fun onStartTrackingTouch(seekBar: SeekBar?) = Unit
                override fun onStopTrackingTouch(seekBar: SeekBar?) = Unit
            })
        }
        val seekLp = LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT,
            dp(28)
        )
        seekLp.topMargin = dp(2)
        card.addView(seek, seekLp)

        val ctlLp = LinearLayout.LayoutParams(""",
    "insert expanded overlay seek bar",
)
ov = overlay_replace(
    ov,
    "            playBtn = pb",
    "            playBtn = pb\n            progressBar = seek\n            lyricRequestedFor = null",
    "retain seek bar reference",
)
ov = overlay_replace(
    ov,
    "        controls?.visibility = if (v) View.VISIBLE else View.GONE",
    "        controls?.visibility = if (v) View.VISIBLE else View.GONE\n        progressBar?.visibility = if (v) View.VISIBLE else View.GONE",
    "show seek bar while expanded",
)
ov = overlay_replace(
    ov,
    """            LyricsTracker.ensure(
                item.mediaId,
                songTitle,
                item.mediaMetadata.artist?.toString() ?: "",
                dur
            )""",
    """            if (lyricRequestedFor != item.mediaId) {
                LyricsTracker.ensure(
                    item.mediaId,
                    songTitle,
                    item.mediaMetadata.artist?.toString() ?: "",
                    dur
                )
                lyricRequestedFor = item.mediaId
            }""",
    "avoid repeated lyric requests",
)
ov = overlay_replace(
    ov,
    "        val shownTitle = if (Prefs.islandText == 1 && !expanded && line != null) line else songTitle",
    """        val durationMs = player.duration
        if (durationMs > 0L) {
            progressBar?.progress = ((player.currentPosition.coerceAtLeast(0L) * 1000L / durationMs).toInt()).coerceIn(0, 1000)
        }
        val shownTitle = if (Prefs.islandText == 1 && !expanded && line != null) line else songTitle""",
    "sync expanded overlay seek bar",
)
ov = overlay_replace(
    ov,
    "        if (t != null && t.text.toString() != shownTitle) t.text = shownTitle",
    """        if (t != null && t.text.toString() != shownTitle) {
            t.animate().cancel()
            t.text = shownTitle
            t.alpha = 0.55f
            t.animate().alpha(1f).setDuration(180L).start()
        }""",
    "animate overlay title changes",
)
ov = overlay_replace(
    ov,
    "                if (ly.text.toString() != line) ly.text = line",
    """                if (ly.text.toString() != line) {
                    ly.animate().cancel()
                    ly.text = line
                    ly.alpha = 0f
                    ly.translationY = dp(3).toFloat()
                    ly.animate().alpha(1f).translationY(0f).setDuration(220L).start()
                }""",
    "animate overlay lyric changes",
)
overlay.write_text(ov, encoding="utf-8")
print("Applied Dynamic Island improvements:")
print("- expanded seek bar with synchronized progress")
print("- one lyric request per track")
print("- animated title and lyric transitions")

# Use the same line transition in the in-app island.
island_ui = root / "app/src/main/java/com/simplemusic/app/Island.kt"
island_source = island_ui.read_text(encoding="utf-8")
old_lyric = """                            Text(
                                lyric,
                                color = Color.White.copy(alpha = 0.92f),
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Medium,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )"""
new_lyric = """                            Crossfade(targetState = lyric, label = "expandedIslandLyric") { activeLine ->
                                Text(
                                    activeLine.orEmpty(),
                                    color = Color.White.copy(alpha = 0.92f),
                                    fontSize = 12.sp,
                                    fontWeight = FontWeight.Medium,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis
                                )
                            }"""
if old_lyric in island_source:
    island_source = island_source.replace(old_lyric, new_lyric, 1)
    island_ui.write_text(island_source, encoding="utf-8")
    print("- animate lyric changes in the in-app island")
elif new_lyric not in island_source:
    raise SystemExit("Patch anchor not found: expanded in-app island lyric")

# Initialize the persistent on-device lyrics cache before any playback UI requests lyrics.
view_model = root / "app/src/main/java/com/simplemusic/app/MusicViewModel.kt"
vm_source = view_model.read_text(encoding="utf-8")
old_init = """    init {
        val token = SessionToken(app, ComponentName(app, PlayerService::class.java))"""
new_init = """    init {
        LyricsRepo.initialize(app)
        val token = SessionToken(app, ComponentName(app, PlayerService::class.java))"""
if old_init not in vm_source:
    if new_init not in vm_source:
        raise SystemExit("Patch anchor not found: initialize LyricsRepo in MusicViewModel")
else:
    vm_source = vm_source.replace(old_init, new_init, 1)
    view_model.write_text(vm_source, encoding="utf-8")
    print("- initialize persistent offline lyrics cache with application context")

# Track accurate local play-start totals alongside the capped per-track ranking.
store_file = root / "app/src/main/java/com/simplemusic/app/Store.kt"
store_source = store_file.read_text(encoding="utf-8")
old_bump = """        sp.edit().putString("stats", a.toString()).apply()
    }

    // ---- antrian terakhir (dipulihkan saat aplikasi dibuka lagi) ----"""
new_bump = """        val total = sp.getLong("total_plays", stats().sumOf { it.second.toLong() }) + 1L
        sp.edit().putString("stats", a.toString()).putLong("total_plays", total).apply()
    }

    fun totalPlays(): Long = sp.getLong("total_plays", stats().sumOf { it.second.toLong() })

    // ---- antrian terakhir (dipulihkan saat aplikasi dibuka lagi) ----"""
if old_bump not in store_source:
    if new_bump not in store_source:
        raise SystemExit("Patch anchor not found: persist total play-start count")
else:
    store_source = store_source.replace(old_bump, new_bump, 1)

old_export = '        o.put("stats", JSONArray(sp.getString("stats", "[]") ?: "[]"))'
new_export = old_export + '\n        o.put("totalPlays", totalPlays())'
if old_export in store_source:
    store_source = store_source.replace(old_export, new_export, 1)
elif new_export not in store_source:
    raise SystemExit("Patch anchor not found: export total play count")

old_import = '            o.optJSONArray("stats")?.let { sp.edit().putString("stats", it.toString()).apply() }'
new_import = old_import + '\n            o.optLong("totalPlays", -1L).takeIf { it >= 0L }?.let { sp.edit().putLong("total_plays", it).apply() }'
if old_import in store_source:
    store_source = store_source.replace(old_import, new_import, 1)
elif new_import not in store_source:
    raise SystemExit("Patch anchor not found: import total play count")
store_file.write_text(store_source, encoding="utf-8")
print("- persist and back up total local track-start count")



# Install manual LRC save/export helpers into the inherited lyrics resolver.
lyrics_file = root / "app/src/main/java/com/simplemusic/app/Lyrics.kt"
lyrics_source = lyrics_file.read_text(encoding="utf-8")
lyrics_anchor = "    suspend fun fetch(title: String, artist: String, durationSec: Long): Lyrics? {"
lyrics_methods = """    fun saveManual(title: String, artist: String, durationSec: Long, lrcText: String): Boolean {
        val t = cleanTitle(title)
        val a = cleanArtist(artist)
        if (t.isBlank()) return false
        val parsed = parseLrc(lrcText, "Manual LRC") ?: return false
        val key = "${t.lowercase()}|${a.lowercase()}|${durationSec}"
        val manual = Lyrics(parsed.lines, true, "Manual LRC")
        cache[key] = manual
        writePersisted(key, manual)
        return true
    }

    fun toLrc(lyrics: Lyrics): String = lyrics.lines
        .filter { it.timeMs >= 0L }
        .joinToString("\\n") { line ->
            val centiseconds = (line.timeMs % 1000L) / 10L
            val totalSeconds = line.timeMs / 1000L
            val minutes = totalSeconds / 60L
            val seconds = totalSeconds % 60L
            "[%02d:%02d.%02d]%s".format(java.util.Locale.US, minutes, seconds, centiseconds, line.text)
        }

"""
if lyrics_anchor not in lyrics_source:
    if lyrics_methods.strip() not in lyrics_source:
        raise SystemExit("Patch anchor not found: add manual LRC methods")
else:
    lyrics_source = lyrics_source.replace(lyrics_anchor, lyrics_methods + lyrics_anchor, 1)
    lyrics_file.write_text(lyrics_source, encoding="utf-8")
    print("- add manual LRC save/export with persistent cache priority")

# Allow the Studio editor to refresh lyrics for the current track after saving a sidecar.
view_model = root / "app/src/main/java/com/simplemusic/app/MusicViewModel.kt"
vm_source = view_model.read_text(encoding="utf-8")
load_block = """    fun loadLyrics() {
        val s = current ?: return
        if (lyricsFor == s.id) return
        lyricsFor = s.id
        lyrics = null
        lyricsLoading = true
        val dur = if (durationMs > 0) durationMs / 1000 else s.duration
        viewModelScope.launch {
            val r = try {
                LyricsRepo.fetch(s.title, s.artist, dur)
            } catch (e: Exception) {
                null
            }
            if (lyricsFor == s.id) {
                lyrics = r
                lyricsLoading = false
            }
        }
    }
"""
reload_block = load_block + """
    fun reloadLyrics() {
        lyricsFor = null
        loadLyrics()
    }
"""
if load_block in vm_source:
    vm_source = vm_source.replace(load_block, reload_block, 1)
elif reload_block not in vm_source:
    raise SystemExit("Patch anchor not found: add reloadLyrics")
view_model.write_text(vm_source, encoding="utf-8")
print("- add current-track lyric reload after manual edit")


# Render user-provided translations and romanizations below each original lyric line.
player_ui = root / "app/src/main/java/com/simplemusic/app/PlayerUi.kt"
ui = player_ui.read_text(encoding="utf-8")
old_companion = """            Text(
                l.text.ifBlank { "♪" },
                color = if (on || !ly.synced) Color.White else DIM.copy(alpha = 0.75f),
                fontSize = (19f + 5f * emphasis).sp,
                fontWeight = if (on) FontWeight.ExtraBold else FontWeight.Medium,
                modifier = Modifier
                    .fillMaxWidth()
                    .alpha(0.58f + 0.42f * emphasis)
                    .clickable(enabled = ly.synced) { vm.seekTo(l.timeMs) }
                    .padding(vertical = 9.dp)
            )"""
new_companion = """            Column(Modifier.fillMaxWidth().padding(vertical = 9.dp)) {
                Text(
                    l.text.ifBlank { "♪" },
                    color = if (on || !ly.synced) Color.White else DIM.copy(alpha = 0.75f),
                    fontSize = (19f + 5f * emphasis).sp,
                    fontWeight = if (on) FontWeight.ExtraBold else FontWeight.Medium,
                    modifier = Modifier
                        .fillMaxWidth()
                        .alpha(0.58f + 0.42f * emphasis)
                        .clickable(enabled = ly.synced) { vm.seekTo(l.timeMs) }
                )
                val translated = ly.translations.getOrNull(i).orEmpty()
                if (translated.isNotBlank()) {
                    Text(
                        translated,
                        color = if (on) Color(0xFFB8E6C8) else DIM,
                        fontSize = 14.sp,
                        modifier = Modifier.fillMaxWidth().padding(top = 3.dp)
                    )
                }
                val romanized = ly.romanizations.getOrNull(i).orEmpty()
                if (romanized.isNotBlank()) {
                    Text(
                        romanized,
                        color = DIM.copy(alpha = 0.88f),
                        fontSize = 12.sp,
                        modifier = Modifier.fillMaxWidth().padding(top = 2.dp)
                    )
                }
            }"""
if old_companion in ui:
    ui = ui.replace(old_companion, new_companion, 1)
    player_ui.write_text(ui, encoding="utf-8")
    print("- show per-line translation and romanization under source lyrics")
elif new_companion not in ui:
    raise SystemExit("Patch anchor not found: lyric companion display")


# Sleep timer: stop after the currently playing track naturally ends.
vm_path = root / "app/src/main/java/com/simplemusic/app/MusicViewModel.kt"
vm = vm_path.read_text(encoding="utf-8")
state_anchor = """    var sleepRemainingMs by mutableLongStateOf(0L)
        private set
"""
state_add = state_anchor + """    var sleepAfterTrack by mutableStateOf(false)
        private set
"""
if "var sleepAfterTrack by mutableStateOf(false)" not in vm:
    if state_anchor not in vm:
        raise SystemExit("Patch anchor not found: sleep remaining state for end-of-track mode")
    vm = vm.replace(state_anchor, state_add, 1)

# Timed countdown and end-of-track mode are mutually exclusive.
vm = vm.replace(
    """    fun setSleep(minutes: Int) {
        sleepJob?.cancel()""",
    """    fun setSleep(minutes: Int) {
        sleepAfterTrack = false
        sleepJob?.cancel()""",
    1
) if "    fun setSleep(minutes: Int) {\n        sleepAfterTrack = false" not in vm else vm

set_sleep_anchor = """    // ---------- beranda & pencarian ----------"""
end_track_method = """    fun setSleepAfterTrack() {
        sleepJob?.cancel()
        sleepEndsAt = 0L
        sleepRemainingMs = 0L
        sleepAfterTrack = true
        message = "Akan berhenti setelah lagu ini selesai"
    }

"""
if "fun setSleepAfterTrack()" not in vm:
    if set_sleep_anchor not in vm:
        raise SystemExit("Patch anchor not found: insert end-of-track timer method")
    vm = vm.replace(set_sleep_anchor, end_track_method + set_sleep_anchor, 1)

transition_anchor = """        override fun onMediaItemTransition(mediaItem: MediaItem?, reason: Int) {
            val c = controller ?: return"""
transition_new = """        override fun onMediaItemTransition(mediaItem: MediaItem?, reason: Int) {
            if (sleepAfterTrack && reason == Player.MEDIA_ITEM_TRANSITION_REASON_AUTO) {
                sleepAfterTrack = false
                controller?.pause()
                sleepEndsAt = 0L
                sleepRemainingMs = 0L
                message = "Timer selesai — pemutaran dihentikan"
            }
            val c = controller ?: return"""
if transition_anchor in vm:
    vm = vm.replace(transition_anchor, transition_new, 1)
elif transition_new not in vm:
    raise SystemExit("Patch anchor not found: auto track transition listener")

ended_anchor = """        override fun onPlaybackStateChanged(playbackState: Int) {
            buffering = playbackState == Player.STATE_BUFFERING
        }"""
ended_new = """        override fun onPlaybackStateChanged(playbackState: Int) {
            buffering = playbackState == Player.STATE_BUFFERING
            if (playbackState == Player.STATE_ENDED && sleepAfterTrack) {
                sleepAfterTrack = false
                sleepEndsAt = 0L
                sleepRemainingMs = 0L
                message = "Timer selesai — lagu terakhir berakhir"
            }
        }"""
if ended_anchor in vm:
    vm = vm.replace(ended_anchor, ended_new, 1)
elif ended_new not in vm:
    raise SystemExit("Patch anchor not found: playback ended listener")

vm_path.write_text(vm, encoding="utf-8")
print("- add sleep timer mode that pauses after natural end of the current track")

# Expose end-of-track mode and its active state in the existing sleep timer menu.
ui_path = root / "app/src/main/java/com/simplemusic/app/PlayerUi.kt"
ui = ui_path.read_text(encoding="utf-8")
ui = ui.replace(
    'Icon(Icons.Filled.Timer, "Timer tidur", tint = if (vm.sleepEndsAt > 0) primary else DIM)',
    'Icon(Icons.Filled.Timer, "Timer tidur", tint = if (vm.sleepEndsAt > 0 || vm.sleepAfterTrack) primary else DIM)',
    1
)
menu_anchor = """                        DropdownMenu(expanded = sleepMenu, onDismissRequest = { sleepMenu = false }) {
                            val remainSeconds"""
menu_new = """                        DropdownMenu(expanded = sleepMenu, onDismissRequest = { sleepMenu = false }) {
                            DropdownMenuItem(
                                text = { Text(if (vm.sleepAfterTrack) "✓ Berhenti setelah lagu ini" else "Berhenti setelah lagu ini") },
                                onClick = {
                                    sleepMenu = false
                                    if (!vm.sleepAfterTrack) vm.setSleepAfterTrack() else vm.setSleep(0)
                                }
                            )
                            val remainSeconds"""
if menu_anchor in ui:
    ui = ui.replace(menu_anchor, menu_new, 1)
elif menu_new not in ui:
    raise SystemExit("Patch anchor not found: sleep timer menu insertion")
ui_path.write_text(ui, encoding="utf-8")
print("- expose end-of-track timer option in player menu")

# Keep the last queue accurate and checkpoint playback position while playing (validated in CI).
playback_vm_path = root / "app/src/main/java/com/simplemusic/app/MusicViewModel.kt"
playback_vm = playback_vm_path.read_text(encoding="utf-8")

old_save_queue = """    private fun saveQueueState() {
        val c = controller ?: return
        if (queue.isEmpty()) return
        store.saveQueue(queue, c.currentMediaItemIndex, c.currentPosition.coerceAtLeast(0L))
    }
"""
new_save_queue = """    private fun saveQueueState() {
        val c = controller ?: return
        // Persist an empty queue too, otherwise an older queue can reappear after restart.
        val index = if (queue.isEmpty()) 0 else c.currentMediaItemIndex.coerceIn(0, queue.lastIndex)
        val position = if (queue.isEmpty()) 0L else c.currentPosition.coerceAtLeast(0L)
        store.saveQueue(queue, index, position)
    }
"""
if old_save_queue in playback_vm:
    playback_vm = playback_vm.replace(old_save_queue, new_save_queue, 1)
elif new_save_queue not in playback_vm:
    raise SystemExit("Patch anchor not found: queue persistence method")

checkpoint_property = """    private val retried = HashSet<String>()
"""
checkpoint_property_new = """    private val retried = HashSet<String>()
    private var lastQueueCheckpointAt = 0L
"""
if checkpoint_property in playback_vm:
    playback_vm = playback_vm.replace(checkpoint_property, checkpoint_property_new, 1)
elif checkpoint_property_new not in playback_vm:
    raise SystemExit("Patch anchor not found: playback checkpoint state")

poll_anchor = """        maybeScrobble()
    }

    private var scrobbled: String? = null
"""
poll_new = """        maybeScrobble()
        if (c.isPlaying) {
            val now = android.os.SystemClock.elapsedRealtime()
            if (now - lastQueueCheckpointAt >= 5_000L) {
                saveQueueState()
                lastQueueCheckpointAt = now
            }
        }
    }

    private var scrobbled: String? = null
"""
if poll_anchor in playback_vm:
    playback_vm = playback_vm.replace(poll_anchor, poll_new, 1)
elif poll_new not in playback_vm:
    raise SystemExit("Patch anchor not found: periodic playback checkpoint")

playback_vm_path.write_text(playback_vm, encoding="utf-8")
print("- clear stale persisted queue when playback timeline becomes empty")
print("- checkpoint queue position every five seconds during active playback")


# Move queue persistence into the playback service so it continues while the UI is backgrounded.
service_path = root / "app/src/main/java/com/simplemusic/app/PlayerService.kt"
service_source = service_path.read_text(encoding="utf-8")

def service_replace(old, new, description):
    global service_source
    if old in service_source:
        service_source = service_source.replace(old, new, 1)
    elif new not in service_source:
        raise SystemExit("Patch anchor not found in PlayerService.kt: " + description)

service_replace(
    "import android.net.Uri",
    "import android.net.Uri\nimport android.os.Handler\nimport android.os.Looper",
    "queue checkpoint handler imports",
)
service_replace(
    "import androidx.media3.common.Player",
    "import androidx.media3.common.Player\nimport androidx.media3.common.Timeline",
    "timeline listener import",
)
service_replace(
    """    private var fx: AudioFx? = null
""",
    """    private var fx: AudioFx? = null

    private val queueStore by lazy { Store(applicationContext) }
    private val queueHandler = Handler(Looper.getMainLooper())
    private var queueHasBeenPopulated = false
    private val queueCheckpoint = object : Runnable {
        override fun run() {
            val player = session?.player ?: return
            if (player.isPlaying) {
                persistQueue(player)
                queueHandler.postDelayed(this, 5_000L)
            }
        }
    }

    private fun persistQueue(player: Player) {
        val count = player.mediaItemCount
        val songs = List(count) { index ->
            val item = player.getMediaItemAt(index)
            Song(
                item.mediaId,
                item.mediaMetadata.title?.toString() ?: "",
                item.mediaMetadata.artist?.toString() ?: "",
                item.mediaMetadata.artworkUri?.toString(),
                0L,
                item.mediaMetadata.extras?.getString("aid")
            )
        }
        val index = if (count == 0) 0 else player.currentMediaItemIndex.coerceIn(0, count - 1)
        val position = if (count == 0) 0L else player.currentPosition.coerceAtLeast(0L)
        queueStore.saveQueue(songs, index, position)
    }
""",
    "service-owned queue persistence helpers",
)
service_replace(
    """        player.addListener(object : Player.Listener {
            override fun onAudioSessionIdChanged(audioSessionId: Int) {""",
    """        queueHasBeenPopulated = player.mediaItemCount > 0
        player.addListener(object : Player.Listener {
            override fun onIsPlayingChanged(isPlaying: Boolean) {
                queueHandler.removeCallbacks(queueCheckpoint)
                if (isPlaying) {
                    persistQueue(player)
                    queueHandler.postDelayed(queueCheckpoint, 5_000L)
                } else {
                    persistQueue(player)
                }
            }

            override fun onTimelineChanged(timeline: Timeline, reason: Int) {
                if (player.mediaItemCount > 0) {
                    queueHasBeenPopulated = true
                    persistQueue(player)
                } else if (queueHasBeenPopulated) {
                    // Persist an explicit empty queue, but do not erase a saved queue
                    // during the initial empty state before the controller restores it.
                    persistQueue(player)
                    queueHasBeenPopulated = false
                }
            }

            override fun onPositionDiscontinuity(
                oldPosition: Player.PositionInfo,
                newPosition: Player.PositionInfo,
                reason: Int
            ) {
                if (player.mediaItemCount > 0) persistQueue(player)
            }

            override fun onAudioSessionIdChanged(audioSessionId: Int) {""",
    "attach service-owned persistence to player lifecycle events",
)
service_replace(
    """            override fun onMediaItemTransition(mediaItem: MediaItem?, reason: Int) {
                audioFx.applyLoudness(mediaItem?.mediaId)
            }

""",
    """            override fun onMediaItemTransition(mediaItem: MediaItem?, reason: Int) {
                if (player.mediaItemCount > 0) {
                    queueHasBeenPopulated = true
                    persistQueue(player)
                }
                audioFx.applyLoudness(mediaItem?.mediaId)
            }

""",
    "persist queue on media transition while preserving loudness updates",
)
service_replace(
    """    override fun onDestroy() {
        AppState.onChange = null""",
    """    override fun onDestroy() {
        queueHandler.removeCallbacks(queueCheckpoint)
        session?.player?.let { player ->
            if (queueHasBeenPopulated || player.mediaItemCount > 0) persistQueue(player)
        }
        AppState.onChange = null""",
    "flush service queue state before teardown",
)

service_path.write_text(service_source, encoding="utf-8")
print("- persist queue snapshots and playback position from the playback service")
print("- checkpoint every five seconds while the service-owned player is playing")
print("- persist queue changes, track transitions, seeks, pauses, and service teardown")
