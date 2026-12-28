"""Read-only comparison of Plasma desktop entries with the two bundled icon sets."""
import os
from pathlib import Path
import re
from urllib.parse import urlsplit

from .resources import SOURCE

EXPORTS = (Path("/var/lib/flatpak/exports/share"), Path("/var/lib/snapd/desktop"))
MAX_ENTRY = 256 * 1024
WEB_APPS = {
    "chatgpt.com": "chatgpt", "chat.openai.com": "chatgpt", "chat.google.com": "google-chat",
    "mail.google.com": "gmail", "meet.google.com": "google-meet", "drive.google.com": "google-drive",
    "web.whatsapp.com": "whatsapp", "youtube.com": "youtube", "www.youtube.com": "youtube",
}
# Display names and Toolbox/launcher IDs which differ from the preferred icon.
ALIASES = {
    "chatgpt": ("chat gpt", "chatgpt desktop", "com.openai.chatgpt", "chat.openai.com", "chatgpt.com"),
    "google-chat": ("google chat", "chat.google.com"),
    "microsoft-edge": ("microsoft edge", "com.microsoft.edge", "msedge"),
    "google-chrome": ("google chrome", "com.google.chrome"),
    "firefox": ("mozilla firefox", "org.mozilla.firefox"),
    "brave-browser": ("brave", "brave browser", "com.brave.browser"),
    "vivaldi": ("vivaldi browser", "com.vivaldi.vivaldi"),
    "opera": ("opera browser", "com.opera.opera"),
    "obsidian": ("md.obsidian.obsidian",),
    "jetbrains-idea": ("intellij idea", "idea", "idea64", "idea-ic", "idea-iu"),
    "jetbrains-toolbox": ("jetbrains toolbox", "toolbox-app"),
    "code": ("visual studio code",),
}


def _directories(data):
    configured = os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share"
    roots = [data, data / "flatpak/exports/share", *map(Path, configured.split(os.pathsep)), *EXPORTS]
    return [root / "applications" for root in dict.fromkeys(roots) if root.is_absolute()]


def _read(path):
    # Flatpak exports are often symlinks to ordinary desktop files. Skip special
    # files, limit input, and keep actions in later groups out of the main entry.
    if not path.is_file():
        return {}
    with path.open("rb") as stream:
        raw = stream.read(MAX_ENTRY + 1)
    if len(raw) > MAX_ENTRY:
        return {}
    result = {}
    active = False
    for line in raw.decode("utf-8-sig").split("\n"):
        line = line.strip()
        if line.startswith("["):
            if active:
                break
            active = line == "[Desktop Entry]"
        elif active and not line.startswith("#"):
            key, sep, value = line.partition("=")
            if sep:
                result[key.strip()] = value.strip()
    return result


def _launchers(data):
    seen = set()
    for root in _directories(data):
        for folder, _, names in os.walk(root, followlinks=False):
            for name in sorted(names):
                if not name.endswith(".desktop"):
                    continue
                path = Path(folder) / name
                key = "-".join(path.relative_to(root).parts)[:-8]
                if key in seen:
                    continue
                # A higher-priority hidden entry intentionally masks a system one.
                seen.add(key)
                try:
                    entry = _read(path)
                except (OSError, UnicodeError):
                    continue
                if entry.get("Type") != "Application":
                    continue
                if any(entry.get(k, "").lower() == "true" for k in ("Hidden", "NoDisplay")):
                    continue
                if "KDE" in entry.get("NotShowIn", "").split(";"):
                    continue
                if "OnlyShowIn" in entry and "KDE" not in entry["OnlyShowIn"].split(";"):
                    continue
                yield key, entry


def _normalize(text):
    return re.sub(r"[ ._-]+", "", text.casefold())


def _aliases(apps):
    lookup = {_normalize(name): name for name in sorted(apps, reverse=True)}
    for preferred, names in ALIASES.items():
        if preferred in apps:
            for name in (*names, preferred):
                lookup[_normalize(name)] = preferred
    for name in sorted(apps):
        if name.startswith("jetbrains-"):
            product = name.removeprefix("jetbrains-")
            if product in apps:
                lookup[_normalize(product)] = name
                lookup[_normalize("com.jetbrains." + product)] = name
    return lookup


def _suggest(key, entry, lookup):
    # Browser-installed web apps have generated IDs. Match an exact web host
    # (never a substring of the URL), display name or explicit launcher ID.
    for arg in re.findall(r'--app=["\']?(https?://[^\s"\']+)', entry.get("Exec", "")):
        try:
            product = WEB_APPS.get(urlsplit(arg).hostname)
            if product and _normalize(product) in lookup:
                return product
        except ValueError:
            pass
    icon = entry.get("Icon", "").rsplit("/", 1)[-1]
    icon = re.sub(r"\.(svgz?|png|xpm)$", "", icon, flags=re.I)
    candidates = [key, entry.get("X-Flatpak", ""), entry.get("Name", ""),
                  entry.get("Name[es]", ""), icon, entry.get("StartupWMClass", "")]
    for value in candidates:
        if not value or len(value) > 160:
            continue
        value = re.sub(r" 20[0-9]{2}[.][0-9.]+$", "", value)
        value = re.sub(r"[ -]+(?:community|ultimate|professional)(?: edition)?$", "", value, flags=re.I)
        # Toolbox can suffix stable product IDs with build/version numbers.
        value = re.sub(r"^(jetbrains-[a-z]+)-\d[\d.-]*$", r"\1", value, flags=re.I)
        match = lookup.get(_normalize(value))
        if match:
            return match
    return ""


def _display(text):
    # No paths, executable arguments, terminal escapes, bidirectional controls or URLs.
    return text if (0 < len(text) <= 90 and text.isprintable()
                    and not any(c in text for c in "/\\:@")) else ""


def report(data: Path) -> None:
    """Print a local coverage estimate. Never launch, rewrite or install anything."""
    themes = [SOURCE / "icons" / name for name in ("Beryllium", "BerylliumDark")]
    own = set.intersection(*({p.stem for p in theme.glob("*/*/*.svg")} for theme in themes))
    apps = set.intersection(*({p.stem for p in (theme / "apps/scalable").glob("*.svg")} for theme in themes))
    lookup = _aliases(apps)
    covered, pending = 0, []
    for key, entry in _launchers(data):
        icon = entry.get("Icon", "")
        if icon in own:
            covered += 1
            continue
        label = _display(entry.get("Name[es]", "")) or _display(entry.get("Name", "")) or _display(key)
        if "/" in icon or "\\" in icon:
            reason = "ruta de icono fija"
        elif not icon:
            reason = "sin icono declarado"
        else:
            # Keep actionable lookup names, without exposing profile paths or URLs.
            reason = "nombre no incluido"
            if re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9+._-]{0,89}", icon):
                reason += f" «{icon}»"
        hint = _suggest(key, entry, lookup)
        suggestion = f" → sugerencia «{hint}»" if hint else ""
        pending.append(f"  • {label or 'Aplicación sin nombre'} — {reason}{suggestion}")
    print(f"Beryllium Light y Dark · {covered + len(pending)} lanzadores visibles para KDE")
    print(f"Con nombre de icono incluido {covered} · Por revisar {len(pending)}")
    for line in sorted(pending, key=str.casefold):
        print(line)
    if any("→" in line for line in pending):
        print("Puedes asignar un icono sugerido en el editor de aplicaciones de KDE.")
    print("Estimación por nombre de icono. No se modificó ningún lanzador.")
