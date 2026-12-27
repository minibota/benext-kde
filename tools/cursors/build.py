#!/usr/bin/env python3
"""Regenerate the KDE SVG and Xcursor families with rsvg-convert and xcursorgen."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from shapes import shapes

ROOT = Path(__file__).resolve().parents[2] / "cursors/BerylliumCursors"
SIZES = (16, 20, 24, 28, 32, 36, 40, 48, 64, 72, 96)


def svg(body, w=24, h=24):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'stroke-linejoin="round" stroke-linecap="round">\n{body}\n</svg>\n')


def generate(name, hot, body, tmp):
    directory = ROOT / "cursors_scalable" / name
    directory.mkdir(parents=True, exist_ok=True)
    metadata = []
    for i, frame in enumerate(body if isinstance(body, list) else [body]):
        filename = f"{name}-{i:02}.svg"
        item = dict(filename=filename, hotspot_x=hot[0], hotspot_y=hot[1], nominal_size=24)
        if isinstance(body, list):
            item["delay"] = 90
        metadata.append(item)
        (directory / filename).write_text(svg(frame))
    (directory / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")

    config = []
    for size in SIZES:
        x, y = ((v * size + 12) // 24 for v in hot)
        for i, frame in enumerate(metadata):
            png = f"{size}-{i}.png"
            subprocess.run(["rsvg-convert", "-w", str(size), "-o", png, directory / frame["filename"]],
                           cwd=tmp, check=True)
            config.append(f'{size} {x} {y} {png} {frame.get("delay", 0)}\n')
    (tmp / "cursor.cfg").write_text("".join(config))
    subprocess.run(["xcursorgen", "cursor.cfg", ROOT / "cursors" / name], cwd=tmp, check=True)


def preview(output):
    rows = list(shapes())
    height = ((len(rows) + 8) // 9) * 92 + 20
    parts = []
    for side, (bg, fg) in enumerate([("#ECEEF2", "#202630"), ("#191F28", "#E7ECF2")]):
        parts.append(f'<rect y="{height*side}" width="990" height="{height}" fill="{bg}"/>')
        for i, (name, _, body) in enumerate(rows):
            x = i % 9 * 110 + 55
            y = height * side + i // 9 * 92 + 17
            frame = body[side * 2] if isinstance(body, list) else body
            parts.append(f'<g transform="translate({x-24} {y}) scale(2)">{frame}</g>')
            parts.append(f'<text x="{x}" y="{y+67}" fill="{fg}" text-anchor="middle" '
                         f'font-size="12" font-family="sans-serif">{name}</text>')
    subprocess.run(["rsvg-convert", "-o", output], input=svg("\n".join(parts), 990, height*2),
                   text=True, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", type=Path, help="Also render a PNG sheet on both backgrounds")
    args = parser.parse_args()
    if args.preview:
        preview(args.preview)
    (ROOT / "cursors").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        for record in shapes():
            generate(*record, Path(work))
