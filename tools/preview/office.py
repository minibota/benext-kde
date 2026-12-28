"""Read the actual LibreOffice 24 px assets without installing the extension."""
import io
from pathlib import Path
import sys
import zipfile

src = Path(__file__).resolve().parents[2] / "office"
with zipfile.ZipFile(src / "BerylliumIcons.oxt") as ext:
    for mode in ("Light", "Dark"):
        folder = Path(sys.argv[1]) / ("office-" + mode)
        folder.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(ext.read(f"iconsets/images_beryllium_{mode.lower()}.zip"))) as icons:
            for name in icons.namelist():
                if name.startswith("cmd/lc_") and name.endswith(".png"):
                    (folder / Path(name).name).write_bytes(icons.read(name))
