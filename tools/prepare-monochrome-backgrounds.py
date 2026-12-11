#!/usr/bin/env python3
"""Stage deterministic 192-tile variants of Cinder Relay's existing artwork.

Requires Pillow and NumPy. Does not overwrite project assets. Input and output
directories must differ. Simplifies wrist scenery, then reuses existing,
unflipped 8x8 patterns; labels and curated foreground regions remain pixel-exact.
Inspect staged comparisons
before copying the results into assets/backgrounds.
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

LIMIT = 192


def indexed(rgb):
    green = rgb[:, :, 1]
    return np.where(
        green < 65, 3, np.where(green < 130, 2, np.where(green < 205, 1, 0))
    ).astype(np.int16)


def keep_tile(name, x, y, tile):
    if name.startswith("wrist_"):
        # Exact wrist/hand, repeated ground/fade and sun.
        return y >= 56 or (104 <= x < 136 and y < 32)
    if y < 24 or y >= 128:
        return True  # Scene headers and footer instructions.
    if name.startswith("map_"):
        # Labels, routes, nodes and pointer. Simplify gray contours only.
        return bool(np.any(tile == 3))
    if 88 <= x < 144 and 24 <= y < 72:
        return True  # Sun and relay-tower silhouettes.
    if name in {"bramble", "moth", "jack"} and 24 <= x < 136 and 32 <= y < 112:
        return True
    if name == "hearth" and x >= 120 and 80 <= y < 96:
        return True  # B MAP prompt embedded in the scene.
    return False


def optimize(path, output, limit=LIMIT, simplify_wrist=True):
    image = Image.open(path).convert("RGB")
    original_rgb = np.array(image)
    rgb = original_rgb.copy()
    source_indices = indexed(original_rgb)
    original_count = len(
        {
            source_indices[y : y + 8, x : x + 8].tobytes()
            for y in range(0, image.height, 8)
            for x in range(0, image.width, 8)
        }
    )
    if simplify_wrist and path.stem.startswith("wrist_"):
        # Replace randomly varied dirt with a shared ground tile. Retain the
        # original fade using one repeated native dither tile per 8-pixel row.
        # Keep camera geometry and the terminal face unchanged.
        tiles = [
            original_rgb[y : y + 8, x : x + 8]
            for y in range(56, 112, 8)
            for x in range(0, image.width, 8)
        ]
        ground = min(tiles, key=lambda t: int(np.sum(indexed(t) != 2)))
        for y in range(56, 112, 8):
            for x in range(0, image.width, 8):
                rgb[y : y + 8, x : x + 8] = ground
        for y in range(112, 144, 8):
            row = [original_rgb[y : y + 8, x : x + 8] for x in range(0, image.width, 8)]
            target = np.mean(source_indices[y : y + 8, :])
            tile = min(row, key=lambda t: abs(float(indexed(t).mean()) - target))
            for x in range(0, image.width, 8):
                rgb[y : y + 8, x : x + 8] = tile
        # Remove isolated gray cloud streaks, retaining the circular sun and
        # all structures. This saves patterns without producing broken lines.
        for y in range(0, 32):
            for x in range(image.width):
                if 104 <= x < 136:
                    continue
                neighborhood = source_indices[
                    max(0, y - 1) : y + 2, max(0, x - 1) : x + 2
                ]
                if source_indices[y, x] == 1 and np.all(neighborhood <= 1):
                    rgb[y, x] = (255, 255, 255)
    pixels = indexed(rgb)
    h, w = pixels.shape
    assert w % 8 == h % 8 == 0
    unique, coords, lookup, originals, protected = [], [], {}, [], set()
    for y in range(0, h, 8):
        for x in range(0, w, 8):
            tile = pixels[y : y + 8, x : x + 8]
            key = tile.tobytes()
            if key not in lookup:
                lookup[key] = len(unique)
                unique.append(tile.copy())
                originals.append(rgb[y : y + 8, x : x + 8].copy())
            i = lookup[key]
            coords.append((x, y, i))
            if keep_tile(path.stem, x, y, tile):
                protected.add(i)
    n = len(unique)
    if len(protected) > limit:
        raise ValueError(f"{path.name}: protected tiles exceed budget")
    representative = np.arange(n)
    if n > limit:
        flat = np.array(unique).reshape(n, 64).astype(np.float64)
        # Penalize silhouette and high-contrast changes more than gray texture.
        diff = flat[:, None, :] - flat[None, :, :]
        distance = np.sum(diff * diff, axis=2)
        distance += 5 * np.sum(
            (flat[:, None, :] == 3) != (flat[None, :, :] == 3), axis=2
        )
        frequency = np.bincount([i for _, _, i in coords], minlength=n)
        costs = distance * frequency[:, None]
        alive = np.ones(n, dtype=bool)
        fixed = np.zeros(n, dtype=bool)
        fixed[list(protected)] = True
        for _ in range(n - limit):
            delta = costs - np.diag(costs)[:, None]
            delta[~alive | fixed, :] = np.inf
            delta[:, ~alive] = np.inf
            np.fill_diagonal(delta, np.inf)
            source, target = np.unravel_index(np.argmin(delta), delta.shape)
            assert np.isfinite(delta[source, target])
            costs[target] += costs[source]
            alive[source] = False
            representative[representative == source] = target
    result = rgb.copy()
    for x, y, i in coords:
        result[y : y + 8, x : x + 8] = originals[representative[i]]
        if i in protected:
            assert np.array_equal(
                result[y : y + 8, x : x + 8], rgb[y : y + 8, x : x + 8]
            )
    final_pixels = indexed(result)
    final_tiles = {final_pixels[y : y + 8, x : x + 8].tobytes() for x, y, _ in coords}
    assert len(final_tiles) <= limit
    changed = np.any(result != original_rgb, axis=2)
    dest = output / path.name
    if changed.any():
        Image.fromarray(result).save(dest)
    else:
        dest.write_bytes(path.read_bytes())
    return {
        "filename": path.name,
        "width": w,
        "height": h,
        "beforeTiles": original_count,
        "afterTiles": len(final_tiles),
        "protectedUniqueTiles": len(protected),
        "changedPixels": int(changed.sum()),
        "changedPixelPercent": round(100 * float(changed.mean()), 3),
        "sourceSha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "outputSha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--limit", type=int, choices=range(1, 193), default=LIMIT)
    parser.add_argument("--preserve-wrist-scenery", action="store_true")
    args = parser.parse_args()
    assert args.source.resolve() != args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    paths = sorted(args.source.glob("*.png"))
    report = [
        optimize(path, args.output, args.limit, not args.preserve_wrist_scenery)
        for path in paths
    ]
    (args.output / "tile-report.json").write_text(json.dumps(report, indent=2) + "\n")
    # Native-scale comparisons, six pairs per sheet. Enlarging is nearest-neighbor.
    changed = [r for r in report if r["changedPixels"]]
    for start in range(0, len(changed), 6):
        group = changed[start : start + 6]
        sheet = Image.new("RGB", (3 * 336, 2 * 280), "#d9d5c9")
        draw = ImageDraw.Draw(sheet)
        for j, row in enumerate(group):
            x, y = (j % 3) * 336, (j // 3) * 280
            draw.text((x + 4, y + 2), row["filename"], fill="black")
            draw.text((x + 4, y + 16), f"Before {row['beforeTiles']}", fill="black")
            draw.text((x + 172, y + 16), f"After {row['afterTiles']}", fill="black")
            sheet.paste(Image.open(args.source / row["filename"]), (x + 4, y + 32))
            sheet.paste(Image.open(args.output / row["filename"]), (x + 172, y + 32))
        sheet.save(args.output / f"comparison-{start // 6 + 1}.png")
    print(
        json.dumps(
            {
                "images": len(report),
                "changed": len(changed),
                "maximumTiles": max(r["afterTiles"] for r in report),
                "changes": [
                    {
                        k: r[k]
                        for k in [
                            "filename",
                            "beforeTiles",
                            "afterTiles",
                            "changedPixels",
                            "changedPixelPercent",
                        ]
                    }
                    for r in changed
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
