"""Generate two resolution tiers for file types and peripheral devices."""
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).parent
Icon = run_path(str(HERE / "apps.py"))["Icon"]
DEVICES = run_path(str(HERE / "devices.py"))["DEVICES"]
MIMETYPES = run_path(str(HERE / "mime.py"))["MIMETYPES"]


def files():
    for theme in ("Beryllium", "BerylliumDark"):
        for context, entries in (("devices", DEVICES), ("mimetypes", MIMETYPES)):
            for tier in ("compact", "scalable"):
                dest = Path(theme) / context / tier
                for aliases, draw in entries.items():
                    icon = Icon(theme == "BerylliumDark", tier == "compact")
                    draw(icon)
                    svg = icon.render()
                    for name in aliases.split():
                        yield dest / (name + ".svg"), svg
