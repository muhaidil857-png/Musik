#!/usr/bin/env python3
"""Apply small, reviewable source patches to the unpacked Android project."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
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


# Add a sleep-timer mode that pauses at the end of the currently playing track.
view_model = root / "app/src/main/java/com/simplemusic/app/MusicViewModel.kt"
vm_source = view_model.read_text(encoding="utf-8")
old_state = '    var sleepEndsAt by mutableLongStateOf(0L)\n        private set\n    private var sleepJob: Job? = null'
new_state = '    var sleepEndsAt by mutableLongStateOf(0L)\n        private set\n    var sleepUntilTrackEnds by mutableStateOf(false)\n        private set\n    private var sleepJob: Job? = null'
if old_state in vm_source:
    vm_source = vm_source.replace(old_state, new_state, 1)
elif new_state not in vm_source:
    raise SystemExit("Patch anchor not found: sleep timer state")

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
    }"""
new_method = old_method + """

    fun setSleepUntilTrackEnds() {
        sleepJob?.cancel()
        sleepEndsAt = 0L
        sleepUntilTrackEnds = true
        val trackId = controller?.currentMediaItem?.mediaId
        if (trackId == null) {
            sleepUntilTrackEnds = false
            return
        }
        sleepJob = viewModelScope.launch {
            try {
                while (true) {
                    val c = controller ?: break
                    if (c.currentMediaItem?.mediaId != trackId) break
                    val duration = c.duration
                    if (duration != C.TIME_UNSET && duration > 0L &&
                        c.currentPosition >= (duration - 350L).coerceAtLeast(0L)
                    ) {
                        c.pause()
                        message = "Timer tidur: lagu selesai"
                        break
                    }
                    delay(200L)
                }
            } finally {
                sleepUntilTrackEnds = false
                sleepEndsAt = 0L
            }
        }
    }"""
if old_method in vm_source:
    vm_source = vm_source.replace(old_method, new_method, 1)
elif new_method not in vm_source:
    raise SystemExit("Patch anchor not found: setSleep method")
view_model.write_text(vm_source, encoding="utf-8")

player_ui = root / "app/src/main/java/com/simplemusic/app/PlayerUi.kt"
ui = player_ui.read_text(encoding="utf-8")
old_icon = 'tint = if (vm.sleepEndsAt > 0) primary else DIM'
new_icon = 'tint = if (vm.sleepEndsAt > 0 || vm.sleepUntilTrackEnds) primary else DIM'
if old_icon in ui:
    ui = ui.replace(old_icon, new_icon, 1)
elif new_icon not in ui:
    raise SystemExit("Patch anchor not found: sleep timer icon state")

old_menu = """                            if (vm.sleepEndsAt > 0) {
                                DropdownMenuItem(text = { Text("Timer aktif: $remain menit lagi") }, onClick = { sleepMenu = false })
                            }
                            listOf(0 to "Matikan timer", 15 to "15 menit", 30 to "30 menit", 60 to "60 menit")
                                .forEach { (m, label) ->
                                    DropdownMenuItem(
                                        text = { Text(label) },
                                        onClick = { sleepMenu = false; vm.setSleep(m) }
                                    )
                                }"""
new_menu = """                            if (vm.sleepUntilTrackEnds) {
                                DropdownMenuItem(text = { Text("Aktif: berhenti setelah lagu ini") }, onClick = { sleepMenu = false })
                            } else if (vm.sleepEndsAt > 0) {
                                DropdownMenuItem(text = { Text("Timer aktif: $remain menit lagi") }, onClick = { sleepMenu = false })
                            }
                            DropdownMenuItem(
                                text = { Text(if (vm.sleepUntilTrackEnds) "✓ Sampai lagu selesai" else "Sampai lagu selesai") },
                                onClick = { sleepMenu = false; vm.setSleepUntilTrackEnds() }
                            )
                            listOf(0 to "Matikan timer", 15 to "15 menit", 30 to "30 menit", 60 to "60 menit")
                                .forEach { (m, label) ->
                                    DropdownMenuItem(
                                        text = { Text(label) },
                                        onClick = { sleepMenu = false; vm.setSleep(m) }
                                    )
                                }"""
if old_menu in ui:
    ui = ui.replace(old_menu, new_menu, 1)
elif new_menu not in ui:
    raise SystemExit("Patch anchor not found: sleep timer menu")
player_ui.write_text(ui, encoding="utf-8")
