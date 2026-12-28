"""Small currentColor icons used by Plasma's Audio Volume and Notifications widgets."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "icons"
LEVELS = ("muted", "low", "medium", "high", "high-warning", "high-danger")


def stroke(d, color="currentColor", width=1.8):
    return f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="none"/>'


def audio(mic, level, night):
    alert = ("#ff8181" if night else "#c82e39") if level in ("muted", "high-danger") else (
        ("#ffc957" if night else "#a55b00") if level == "high-warning" else "currentColor")
    if mic:
        body = ('<rect x="5.6" y="2.6" width="6.8" height="11" rx="3.3" fill="currentColor"/>'
                + stroke("M2.8 10.5v.8a6.2 6.2 0 0 0 12.4 0v-.8M9 17.6v3.7M5.5 21.3h7"))
        if level == "muted":
            return body + stroke("M16.5 4l5 5m0-5-5 5", alert, 2)
        return body + "".join(stroke(f"M18.6 {15-i*5}h2.7", alert, 2.5)
                              for i in range(min(LEVELS.index(level), 3)))
    body = '<path d="M2 8.3h3.8l5.8-4.9v17.2l-5.8-4.9H2Z" fill="currentColor" stroke="currentColor" stroke-width=".7"/>'
    if level == "muted":
        return body + stroke("M15 9l6 6m0-6-6 6", alert, 2)
    for i, d in enumerate(("M14.4 10q1.6 2 0 4", "M16.9 7.3q4 4.7 0 9.4", "M19.3 4.7q6.1 7.3 0 14.6")):
        if i < LEVELS.index(level):
            body += stroke(d, alert, 1.65)
    return body


def network_and_launcher():
    # Keep launcher and network indicators usable over both panel backgrounds.
    mark = '<path fill="currentColor" d="M3 5h8l2 2h8v5H3zM3 14h8l2 2h8v4H3z"/>'
    for name in ("start-here-kde", "start-here", "distributor-logo-beryllium"):
        yield name, mark
        yield name + "-symbolic", mark
    arcs = ("M8 15q4-3 8 0", "M5 11.5q7-5.7 14 0", "M2 8q10-8.5 20 0")
    for idx, level in enumerate(("00", "25", "50", "75", "100")):
        body = '<circle cx="12" cy="18.7" r="1.7" fill="currentColor"/>'
        if idx == 0:
            body = '<g opacity=".28">' + body + '</g>'
        for n, arc in enumerate(arcs):
            opacity = "1" if idx > n+1 else ".28"
            body += f'<g opacity="{opacity}">' + stroke(arc, width=2) + '</g>'
        for suffix in ("", "-symbolic"):
            yield "network-wireless-" + level + suffix, body
            yield "network-wireless-" + level + "-connected" + suffix, body
    for name, body in (("bluetooth-active", stroke("M5 6l13 12-6 4V2l6 4-13 12")),
                       ("network-wireless-disconnected", stroke("M4 3l16 18M3 8l2-1M10 5q6-1 11 3M5 12q2-2 4-2M8 16q3-3 7-1M12 19h.1"))):
        yield name, body
        yield name + "-symbolic", body


def artwork(night):
    yield from network_and_launcher()
    for mic, group in ((False, "audio-volume"), (True, "microphone-sensitivity")):
        for level in LEVELS:
            base = f"{group}-{level}"
            shape = audio(mic, level, night)
            for suffix in ("", "-symbolic"):
                yield base + suffix, shape
                yield base + suffix + "-rtl", f'<g transform="translate(24,0) scale(-1,1)">{shape}</g>'

    bell = stroke("M4 17.5H20L18 14V9a6 6 0 0 0-12 0v5Z M10 20.25q2 2 4 0M12 2v1")
    dot = '<circle cx="18.2" cy="6.2" r="4.25" fill="#ffce38" stroke="#42434a" stroke-width="1.25"/>'
    disabled = stroke("M6 9v5l-2 3.5h11M18 13V9a6 6 0 0 0-9.5-4.9M10 20.25q2 2 4 0M3 3l18 18")
    mic = ('<rect x="8.5" y="2.3" width="7" height="11.5" rx="3.5" fill="currentColor"/>'
           + stroke("M5.5 10.7a6.5 6.5 0 0 0 13 0M12 17.5v4M8 21.5h8"))
    headset = stroke("M3 14v-2a9 9 0 0 1 18 0v2M3 13h4v7H4q-1 0-1-2ZM21 13h-4v7h3q1 0 1-2Z")
    for name, body in (("notification-inactive",bell), ("notification-active",bell+dot),
                       ("notifications-disabled",disabled), ("audio-input-microphone",mic),
                       ("audio-headphones",headset),
                       ("audio-headset",headset+stroke("M19 20l-5 1h-2"))):
        for suffix in ("", "-symbolic"):
            yield name + suffix, body


def files():
    for night, theme in enumerate(("Beryllium", "BerylliumDark")):
        ink = "#e7ecf2" if night else "#202630"
        for name, shapes in artwork(night):
            path = ROOT / theme / "status/symbolic" / (name + ".svg")
            yield path, f'''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24">
  <defs><style id="current-color-scheme" type="text/css">.ColorScheme-Text {{color:{ink};}}</style></defs>
  <g class="ColorScheme-Text" stroke-linecap="round" stroke-linejoin="round">{shapes}</g>
</svg>
'''


if __name__ == "__main__":
    for path, svg in files():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(svg, encoding="utf-8")
