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
        'sb.append("Auralis playback diagnostics\\n")',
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
