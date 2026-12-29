#!/usr/bin/env python3
"""Install the mod into one Zen profile:  python3 install.py "<profile dir>" """
import json, shutil, sys, time
from pathlib import Path

MOD_ID = "b7e1c2a4-5d3f-4e8a-9c61-2f0a7d4b9e15"
SRC = Path(__file__).resolve().parent / "mod"

def install(profile):
    registry = profile / "zen-themes.json"
    if not (profile / "prefs.js").exists() and not registry.exists():
        sys.exit(f"Not a Zen profile: {profile}")
    mods = json.loads(registry.read_text()) if registry.exists() else {}
    if registry.exists():
        backup = registry.with_name(f"zen-themes.json.bak-{time.strftime('%Y%m%d-%H%M%S')}")
        shutil.copy2(registry, backup)
        print(f"Backup: {backup}")
    dest = profile / "chrome" / "zen-themes" / MOD_ID
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC / "chrome.css", dest / "chrome.css")
    shutil.copy2(SRC / "readme.md", dest / "readme.md")
    mods[MOD_ID] = {
        "id": MOD_ID,
        "name": "Essentials close dash",
        "description": "Dash closes an open Essential; no delete button",
        "author": "local",
        "version": "1.0.0",
        "enabled": True,
    }
    tmp = registry.with_suffix(".tmp")
    tmp.write_text(json.dumps(mods))
    tmp.replace(registry)
    print("Installed. In Zen: Settings > Zen Mods, switch the mod off and on.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    install(Path(sys.argv[1]).expanduser())
