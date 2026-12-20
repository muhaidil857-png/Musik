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
