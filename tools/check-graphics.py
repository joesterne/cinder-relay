#!/usr/bin/env python3
"""Check Cinder Relay's mixed-mode background and menu budgets (requires Pillow).

Run from any directory. This checks source assets; use the official GB Studio
compiler and a DMG emulator as well to verify sprite allocation and rendering.
"""

import json
import math
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def walk(value):
    if isinstance(value, dict):
        if value.get("command") == "EVENT_MENU":
            yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def main():
    errors, backgrounds, menus = [], [], []
    settings = json.loads((ROOT / "project/settings.gbsres").read_text())
    if settings["colorMode"] not in {"mono", "mixed"}:
        errors.append("Project no longer targets original Game Boy hardware")
    for path in sorted((ROOT / "assets/backgrounds").glob("*.png")):
        im = Image.open(path).convert("RGB")
        w, h = im.size
        if (
            w % 8
            or h % 8
            or w < 160
            or h < 144
            or w > 2040
            or h > 2040
            or w * h > 1048320
        ):
            errors.append(f"{path.name}: invalid background dimensions {w}x{h}")
            continue
        # Same four green-channel thresholds as GB Studio 4.3.2's manual import.
        data = [
            3 if g < 65 else 2 if g < 130 else 1 if g < 205 else 0
            for _, g, _ in im.get_flattened_data()
        ]
        tiles = {
            bytes(data[(y + j) * w + x + i] for j in range(8) for i in range(8))
            for y in range(0, h, 8)
            for x in range(0, w, 8)
        }
        backgrounds.append({"file": path.name, "tiles": len(tiles)})
        if len(tiles) > 192:
            errors.append(f"{path.name}: {len(tiles)} background tiles exceeds 192")

    # Menus reset to default font 0. Magenta/green margins trim glyph advance;
    # each option starts on a tile boundary, so round each label separately.
    font = Image.open(ROOT / "assets/fonts/bench-mono.png").convert("RGB")
    widths = {}
    for code in range(32, 256):
        x, y = (code - 32) % 16 * 8, (code - 32) // 16 * 8
        cols = [
            i
            for i in range(8)
            if any(
                not (g > 249 or (r > 249 and b > 249))
                for r, g, b in (font.getpixel((x + i, y + j)) for j in range(8))
            )
        ]
        widths[chr(code)] = max(cols) - min(cols) + 1 if cols else 0
    for path in sorted((ROOT / "project").rglob("*.gbsres")):
        for event in walk(json.loads(path.read_text())):
            args = event["args"]
            labels = [
                args.get(f"option{i}") or f"Item {i}"
                for i in range(1, int(args["items"]) + 1)
            ]
            if any(c not in widths or c in "$!%" for label in labels for c in label):
                errors.append(
                    f"{path.parent.name}: menu needs manual token/font review"
                )
                continue
            pixel_widths = [sum(widths[c] for c in label) for label in labels]
            count = sum(math.ceil(width / 8) for width in pixel_widths)
            row = {"scene": path.parent.name, "event": event["id"], "tiles": count}
            menus.append(row)
            if count > 52:
                errors.append(f"{path.parent.name}: menu uses {count} of 52 text tiles")
            columns = args.get("layout", "dialogue") == "menu" or len(labels) > 4
            max_width = 64 if columns else 136
            if any(width > max_width for width in pixel_widths):
                errors.append(f"{path.parent.name}: menu label exceeds its column")
    result = {
        "backgrounds": backgrounds,
        "menus": menus,
        "errors": errors,
        "backgroundCount": len(backgrounds),
        "menuCount": len(menus),
        "maxBackgroundTiles": max(r["tiles"] for r in backgrounds),
        "maxMenuTiles": max(r["tiles"] for r in menus),
    }
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
