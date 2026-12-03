#!/usr/bin/env python3
"""Rebuild assets/manifest.json from the files in assets/bots/ and assets/audio/.

Usage (from the repo root):  python tools/update_manifest.py

- Keeps any custom "name" you already gave an entry.
- Adds new files, drops entries whose file is gone.
- Only picks up images (.png .jpg .jpeg .webp .gif) and audio (.mp3 .ogg .m4a .wav).
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
MANIFEST = ASSETS / "manifest.json"
KINDS = {
    "bots": (ASSETS / "bots", {".png", ".jpg", ".jpeg", ".webp", ".gif"}),
    "audio": (ASSETS / "audio", {".mp3", ".ogg", ".m4a", ".wav"}),
}


def pretty(stem: str) -> str:
    return " ".join(w.capitalize() for w in stem.replace("-", " ").replace("_", " ").split()) or stem


def main() -> None:
    old = {}
    if MANIFEST.exists():
        try:
            old = json.loads(MANIFEST.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print("warning: existing manifest.json was not valid JSON; rebuilding from scratch")
    out = {}
    for kind, (folder, exts) in KINDS.items():
        names = {}
        for e in old.get(kind, []) or []:
            if isinstance(e, dict) and e.get("file") and e.get("name"):
                names[e["file"]] = e["name"]
        entries = []
        if folder.is_dir():
            for f in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
                if f.is_file() and f.suffix.lower() in exts and not f.name.startswith("."):
                    entries.append({"id": f.name, "name": names.get(f.name, pretty(f.stem)), "file": f.name})
        out[kind] = entries
        print(f"{kind}: {len(entries)} file(s)")
    MANIFEST.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {MANIFEST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
