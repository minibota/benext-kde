"""Tray glyphs for Plasma NM and BlueDevil on a round-capped 24 unit grid.

The panel normally requests the -symbolic variant. The connection list and
tooltip may ask for the short name. Plasma NM uses steps of 20 for both signal
indicators. Some other clients still use the older 25-point Wi-Fi scale.
"""

LEVELS = (0, 20, 40, 60, 80, 100)
RADIOS = ("gprs", "edge", "umts", "hsdpa", "hsupa", "hspa", "lte", "5g")
INK = "currentColor"


def line(d, width=2.4, color=INK):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"/>'


def dot(x, y, radius=1.8, color=INK):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}"/>'


def group(move, body):
    return f'<g transform="{move}">{body}</g>'


def dim(shape):
    return f'<g opacity=".32">{shape}</g>'


def lock(x, y):
    return group(f"translate({x} {y})",
                 line("M2 5V3.3a2.1 2.1 0 0 1 4.2 0V5", 2) +
                 '<rect y="4.3" width="8.2" height="6" rx="1.5" fill="currentColor"/>')


def wifi(step, badge=""):
    # The dot plus four rings gives five visually distinct nonzero levels.
    # A shorter right shoulder makes room for a badge without a background mask.
    if badge:
        rings = ("M6 15.1Q9.5 12.7 13 15.1", "M4 12Q8.3 8.6 13.2 10.6",
                 "M2 8.8Q9.5 3.1 17 8.8", "M1.9 4.8Q10.4 -.8 19 5.2")
        center = dot(9.5, 19.2, 1.9)
    else:
        rings = ("M8.8 16.9Q12 14.5 15.2 16.9", "M6.5 13.8Q12 9.6 17.5 13.8",
                 "M4.2 10.7Q12 4.6 19.8 10.7", "M2 7.5Q12 -.1 22 7.5")
        center = dot(12, 19.95, 1.9)
    marks = [center] + [line(path, 2.25) for path in rings]
    return "".join(mark if k < step else dim(mark) for k, mark in enumerate(marks)) + badge


def wifi_family(warning, error):
    old_names = {0: ("00", "none"), 1: ("25", "weak"), 2: ("50", "ok"),
                 4: ("75", "good"), 5: ("100", "excellent")}
    for step, value in enumerate(LEVELS):
        base = f"network-wireless-{value}"
        names = [base, base + "-connected", f"network-wireless-connected-{value}"]
        if step in old_names:
            old, signal = old_names[step]
            names.extend([f"network-wireless-signal-{signal}", "nm-signal-" + old])
            if old != str(value):
                names.extend(["network-wireless-" + old, f"network-wireless-{old}-connected",
                              "network-wireless-connected-" + old])
        if value == 100:
            names.extend(["network-wireless", "network-wireless-on"])
        yield " ".join(names), f"Wi-Fi · {value} %", wifi(step)
    for step, value in enumerate(LEVELS):
        base = f"network-wireless-{value}"
        yield base + "-locked", f"Wi-Fi con candado · {value} %", wifi(step, lock(14.8, 11.6))
        yield base + "-limited", f"Wi-Fi limitada · {value} %", wifi(step, warning)
    yield "network-wireless-available", "Wi-Fi disponible", wifi(5, line("M16 17h6m-3-3v6"))
    yield "network-wireless-acquiring", "Conectando a Wi-Fi", wifi(5, dot(19, 17, 3.2))
    yield "network-wireless-disconnected", "Wi-Fi desconectada", wifi(5, error)
    broken = line("M2 8Q3.8 6.6 5 6M10 4.2Q16 3 22 8M5 12Q7 10.5 9 10M16 10L19 12"
                  "M8 16Q10 14 12 14.6", 2.3) + dot(12, 19.8, 1.9)
    yield "network-wireless-off network-wireless-disabled", "Wi-Fi desactivada", broken + line("M4 3l16 18")
    hotspot = dot(12, 12, 2.3) + line("M7.8 7.8a6 6 0 0 0 0 8.4M16.2 7.8a6 6 0 0 1 0 8.4"
                                      "M5 5a10 10 0 0 0 0 14M19 5a10 10 0 0 1 0 14", 2.3)
    yield "network-wireless-hotspot hotspot", "Punto de acceso", hotspot


def wired_family(warning, error):
    jack = line("M5 3H19Q21 3 21 5V15H16V19H8V15H3V5Q3 3 5 3ZM8 4V8M12 4V8M16 4V8M12 19V22", 2.3)
    # network-wired (without a suffix) is a full-colour device in devices.py.
    yield "network-wired-activated network-wired-symbolic nm-device-wired", "Cable conectado", jack
    mini = line("M2 15V5Q2 3 4 3H17Q19 3 19 5V9M2 15H5V19H11V15H12M6.4 4V8M10.5 4V8M14.6 4V8M8 19V22", 2.3)
    yield "network-wired-activated-locked network-wired-locked", "Cable con candado", mini + lock(14.8, 11.6)
    yield "network-wired-activated-limited network-wired-limited", "Cable con acceso limitado", mini + warning
    yield "network-wired-disconnected network-wired-unavailable", "Cable desconectado", mini + error
    yield "network-wired-available", "Cable disponible", mini + line("M16 17h6m-3-3v6")
    yield "network-modem", "Módem", (line("M3 11V4M21 11V4M4 12H20Q22 12 22 14V18Q22 20 20 20H4"
                                        "Q2 20 2 18V14Q2 12 4 12Z") + dot(6.6, 16, 1.5) + dot(11, 16, 1.5))


def bluetooth_family():
    rune = line("M5.5 6L18 17.5 12 22V2L18 6.5 5.5 18")
    yield "network-bluetooth bluetooth preferences-system-bluetooth-symbolic", "Bluetooth", rune
    names = ("network-bluetooth-activated bluetooth-active bluetooth-connected "
             "preferences-system-bluetooth-activated-symbolic")
    yield names, "Bluetooth conectado", rune + dot(4, 12, 1.65) + dot(20, 12, 1.65)
    disabled = line("M5.5 18L9 14.5M12 16V22L16.3 18.5M12 7V2L18 6.5 15.6 9M4 3L20 21")
    names = ("network-bluetooth-inactive bluetooth-inactive bluetooth-disabled bluetooth-off "
             "preferences-system-bluetooth-inactive-symbolic")
    yield names, "Bluetooth apagado", disabled
    side = line("M2 6.5L12 17.5 7 21.5V2.5L12 6.5 2 17.5", 2.25)
    yield "network-bluetooth-activated-locked", "Bluetooth con candado", side + lock(14.8, 11.6)
    yield "network-wireless-bluetooth", "Red por Bluetooth", side + line("M16 8Q20.3 12 16 16M19 5Q25 12 19 19", 2.25)


def controls(warning, error):
    shield = line("M12 2Q16 4.4 21 5V10Q21 18 12 22Q3 18 3 10V5Q8 4.4 12 2Z")
    yield "network-vpn vpn-active network-vpn-activated", "VPN", shield + line("M8.5 11.5l2.5 2.7 5-5.3")
    yield "network-vpn-disconnected network-vpn-disabled", "VPN desconectada", shield + line("M9.5 9l5 5M14.5 9l-5 5")
    plane = ('<path fill="currentColor" d="M10 9V4.5Q10 1.6 12 1.6T14 4.5V9L21.5 13'
             'Q22.2 13.4 22.2 14.5V16L14 13.8V17.7L17 20V22L12 20.7L7 22V20L10 17.7V13.8L1.8 16'
             'V14.5Q1.8 13.4 2.5 13Z"/>')
    yield "network-flightmode-on flightmode-on airplane-mode", "Modo avión", plane
    yield "network-flightmode-off flightmode-off airplane-mode-off", "Modo avión desactivado", dim(plane) + line("M3 3L21 21")
    globe = line("M20.9 9A9.5 9.5 0 1 0 11 21.5M12 2.5Q4.5 12 11 21M12 2.5Q15 6 15.3 9M3 12H12", 2.2)
    yield "network-offline network-unavailable nm-no-connection", "Sin red", globe + error
    yield "network-limited", "Conectividad limitada", globe + warning
    yield "network-connect", "Conectar", line("M14.6 5L18 1.9M19 9.4L22 6M12.5 3.5L20.5 11.5"
                                              "M14 5L9 10Q6.5 12.5 10 16T16 15L19 10M9 15L2.5 21.5", 2.3)
    yield "network-disconnect", "Desconectar", line("M2 22L5 19M19 5L22 2M8 10L5 13Q1 17 5 20T11 19L14 16Z"
                                                    "M10 8L13 5Q17 1 20 5T19 11L16 14Z", 2.25)


# Radio technology is drawn as geometry rather than text, including the U/D
# distinction for HSUPA/HSDPA, so all renderers give the same result.
TECH = {
    "gprs": "M5 1Q0 -1 0 3.4T5 6V3.6H3.5",
    "edge": "M5 .5H.5V6.5H5M.5 3.5H4",
    "umts": "M0 .5H2.6C5 .5 5 3.5 2.5 3.5C5 3.5 5 6.5 2.6 6.5H0",
    "hsdpa": "M0 .5V6.5M4 .5V6.5M0 3.5H4M9 .5V6.5M7 4L9 6.5 11 4",
    "hsupa": "M0 .5V6.5M4 .5V6.5M0 3.5H4M9 .5V6.5M7 3L9 .5 11 3",
    "hspa": "M0 .5V6.5M4.5 .5V6.5M0 3.5H4.5",
    "lte": "M2.5 .5L0 4.5H4.8M4 2.8V6.5",
    "5g": "M4.2 .5H.4V3.5H2.7C5.1 3.5 5.1 6.5 2.7 6.5H0",
}


def mobile(step, radio="", locked=False):
    # The status emblems sit in the natural whitespace above the signal bars.
    if radio and locked:
        tops = (19, 17, 15, 13, 11)
    else:
        tops = (19, 15.5, 12.2, 8.5, 4.5)
    body = ""
    for k, top in enumerate(tops):
        bar = line(f"M{3 + k * 4.5:g} 20.2V{top}", 2.85)
        body += bar if k < step else dim(bar)
    if locked:
        body += lock(1.2, 1.6)
    if radio:
        dx = 11 if locked else 2
        badge = line(TECH[radio], 1.85)
        if radio in ("umts", "lte", "5g"):
            badge += group("translate(6.2 0)", line(TECH["gprs"], 1.85))
        body += group(f"translate({dx} 1.5)", badge)
    return body


def mobile_family():
    yield "network-mobile-on network-cellular-connected", "Datos móviles", line("M7 20V4L3 8M7 4L11 8M17 4V20L13 16M17 20L21 16")
    yield "network-mobile-off network-cellular-disabled", "Datos desactivados", dim(mobile(5)) + line("M3 3L21 21")
    yield "network-mobile-available", "Red móvil disponible", mobile(5) + line("M2 6H10M6 2V10")
    for radio in ("", *RADIOS):
        for locked in (False, True):
            for step, value in enumerate(LEVELS):
                base = f"network-mobile-{value}"
                if radio:
                    base += "-" + radio
                if locked:
                    base += "-locked"
                label = "Móvil" + (" " + radio.upper() if radio else "")
                if locked:
                    label += " con candado"
                if not radio and not locked:
                    quality = ("none", "weak", "ok", "good", "strong", "excellent")[step]
                    base += " network-cellular-signal-" + quality
                yield base, f"{label} · {value} %", mobile(step, radio, locked)


def drawings(night):
    amber, red = (("#ffc957", "#ff8181") if night else ("#9b5300", "#be2937"))
    warning = line("M19 12.6V17", 2.7, amber) + dot(19, 20.8, 1.6, amber)
    error = line("M15.9 14L21.9 20M21.9 14L15.9 20", 2.5, red)
    yield from wifi_family(warning, error)
    yield from wired_family(warning, error)
    yield from bluetooth_family()
    yield from controls(warning, error)
    yield from mobile_family()


LABELS = {names.split()[0]: label for names, label, _ in drawings(False)}


def artwork(night):
    for names, _, glyph in drawings(night):
        for name in names.split():
            yield name, glyph
            if not name.endswith("-symbolic"):
                yield name + "-symbolic", glyph
