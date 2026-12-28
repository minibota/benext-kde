"""Generate Plasma panel symbols, including a separate, heavier small-size tier."""
from pathlib import Path
import re
from runpy import run_path

ROOT = Path(__file__).resolve().parents[2] / "icons"
FAMILIES = {key: run_path(str(Path(__file__).with_name(key + ".py")))
            for key in ("tray", "network", "power")}


def artwork(night):
    for entry in FAMILIES.values():
        yield from entry["artwork"](night)


def compact_shape(shapes):
    # At 16 px a 2.3 unit stroke has only 1.53 pixels of ink. Give the primary
    # outlines a little more weight. Preserve the spacing in tiny badges and text.
    def weight(match):
        w = float(match[1])
        if 2.19 <= w <= 2.6:
            return f'stroke-width="{min(w + .35, 2.85):g}"'
        return match[0]
    return re.sub(r'stroke-width="([0-9.]+)"', weight, shapes)


def svg(shapes, night, compact):
    ink = "#e7ecf2" if night else "#202630"
    size = 16 if compact else 22
    if compact:
        shapes = compact_shape(shapes)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24">
  <defs><style id="current-color-scheme" type="text/css">.ColorScheme-Text {{color:{ink};}}</style></defs>
  <g class="ColorScheme-Text" stroke-linecap="round" stroke-linejoin="round">{shapes}</g>
</svg>
'''


def files():
    for night, theme in enumerate(("Beryllium", "BerylliumDark")):
        seen = set()
        for name, shapes in artwork(night):
            if name in seen:
                raise ValueError(f"Duplicate status icon {name}")
            seen.add(name)
            for size in ("compact", "symbolic"):
                path = ROOT / theme / "status" / size / (name + ".svg")
                yield path, svg(shapes, night, size == "compact")


if __name__ == "__main__":
    for path, content in files():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
