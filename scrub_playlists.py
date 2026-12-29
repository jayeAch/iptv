#!/usr/bin/env python3
"""
Last pass before commit: applies the name exclude list to every
playlists/*.m3u, including old copies restored from git.
"""
from pathlib import Path

from filter_m3u import (_EXCLUDE_TERMS, entry_name, norm_quotes,
                        parse_playlist, render)

for path in sorted(Path("playlists").glob("*.m3u")):
    items, _, _ = parse_playlist(path.read_text(encoding="utf-8-sig"))
    kept = []
    for item in items:
        if item[0] == "entry":
            name = entry_name(item[1])
            if any(t in norm_quotes(name) for t in _EXCLUDE_TERMS):
                print(f"scrubbed {name.strip()!r} from {path}")
                continue
        kept.append(item)
    if len(kept) != len(items):
        path.write_text(render(kept), encoding="utf-8")
