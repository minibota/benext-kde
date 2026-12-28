"""Battery, power and brightness symbols on a 24-unit Plasma status grid.

Plasma's WorkspaceComponents.BatteryIcon composes the icon name from percent,
charging state and power profile. Keep the meter, bolt and profile independent.
"""

# The surrounding group sets currentColor and rounded stroke ends and joins.
INK = "currentColor"
PROFILES = {"": "", "powersave": "Ahorro", "balanced": "Equilibrado", "performance": "Rendimiento"}
# Traditional status aliases follow Breeze's mappings to the eleven numeric levels.
LEGACY = {0: "empty", 10: "caution", 40: "low", 70: "good", 100: "full"}


def line(d, width=2.3, color=INK):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"/>'


def solid(d, color=INK):
    return f'<path d="{d}" fill="{color}" fill-rule="evenodd"/>'


def rect(x, y, w, h, r, color=INK):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>'


def warning(night):
    return "#ff8585" if night else "#bc2735"


def cell(level, badge, color):
    w = 10.6 if badge else 12.6
    x = 1.9 if badge else 5.7
    cx = x + w / 2
    body = rect(f"{cx - 2.8:g}", 1, 5.6, 2.5, 1.1, color)
    body += (f'<rect x="{x}" y="5.6" width="{w}" height="16" rx="2.3" '
             f'fill="none" stroke="{color}" stroke-width="2.2"/>')
    if level:
        # Keep a generous gap on all four sides even at full charge.
        h = 0.11 * level
        body += rect(f"{x+2.5:g}", f"{19.1-h:g}", f"{w-5:g}", f"{h:g}", ".75", color)
    return body


def meter(level, charging, profile, night):
    """The bolt and the profile each get a dedicated area outside the fill."""
    badge = bool(charging or profile)
    color = INK
    if not charging and level <= 10:
        color = warning(night)
    elif not charging and level == 20:
        color = "#ffd262" if night else "#9a5700"
    body = cell(level, badge, color)
    if charging:
        bolt = "#ffd262" if night else "#995100"
        if profile:
            body += solid("M18.5 1H23L19.6 5.6H23L16 12L17.7 7.6H14.5Z", bolt)
        else:
            body += solid("M18.5 4H23L19.7 10H23L16 20L17.8 13H14.5Z", bolt)
    if profile:
        shape = {
            "powersave": solid("M.4 8.3Q-1 1.8 8.6.4Q9 9 2.4 9L6.4 3.2Z"),
            "balanced": line("M1 3H7.6M1 7H7.6", 2.25),
            "performance": line("M1 4L4.4 1.3L7.8 4M1 8.3L4.4 5.6L7.8 8.3", 2.15),
        }[profile]
        body += f'<g transform="translate(14.5 {13 if charging else 7})">{shape}</g>'
    return body


def battery_artwork(night):
    for charging in (False, True):
        suffix = "-charging" if charging else ""
        for profile, label in PROFILES.items():
            tail = "-profile-" + profile if profile else ""
            for level in range(0, 101, 10):
                identifiers = [f"battery-{level:03d}{suffix}{tail}"]
                if not profile:
                    identifiers.append(f"battery-level-{level}{suffix}")
                    if level in LEGACY:
                        identifiers.append(f"battery-{LEGACY[level]}{suffix}")
                    if level == 100 and charging:
                        identifiers.extend(("battery-full-charged", "battery-level-100-charged"))
                text = "Cargando" if charging else "Batería"
                if profile:
                    text += " · " + label.lower()
                yield identifiers, f"{text} · {level} %", meter(level, charging, profile, night)


def peripheral_artwork():
    # A small secondary battery beside the outline keeps these distinguishable
    # from ordinary device icons, including when the same device is in the tray.
    pill = rect(16.6, 6.7, 4.5, 2.2, 1) + line("M15.7 11H22V19H15.7Z", 2.1)
    ear = line("M2 14V11A5.2 5.2 0 0 1 12.4 11V14") + rect(1, 12, 4, 6, 1.5) + rect(9.4, 12, 4, 6, 1.5)
    shapes = (
        ("input-mouse-battery", "Ratón",
         line("M2.5 10A4.8 4.8 0 0 1 12.1 10V14A4.8 4.8 0 0 1 2.5 14ZM7.3 5.3V10")),
        ("input-keyboard-battery", "Teclado",
         line("M2.1 7H12.4V17H2.1Z", 2.1) + line("M5.2 10.4H5.3M9 10.4H9.1M5.2 13.8H9.1", 2)),
        ("phone-battery", "Teléfono",
         line("M5 4H10Q12 4 12 6V18Q12 20 10 20H5Q3 20 3 18V6Q3 4 5 4ZM7 16H8")),
        ("input-gaming-battery", "Mando",
         line("M2 15L3 9Q3 7 5 7H10Q12 7 12 9L13 15Q13 19 9 15H6Q2 19 2 15Z", 2.1)
         + line("M5.2 11H5.3M9.5 11H9.6", 2)),
        ("preferences-system-bluetooth-battery", "Bluetooth",
         line("M2.5 7L12 16L7 20V4L12 8L2.5 17")),
        ("audio-headphones-battery", "Auriculares", ear),
        ("audio-headset-battery", "Auriculares con micrófono", ear + line("M11.5 17Q11.5 21 6 21", 2.1)),
    )
    for name, label, icon in shapes:
        yield [name], "Batería · " + label, icon + pill


def controls(night):
    yield ["battery-missing"], "Sin batería", (
        cell(0, True, INK)
        + line("M15.8 9.5L21.5 15.2M21.5 9.5L15.8 15.2", 2.4, warning(night)))
    yield ["ac-adapter", "power-plug"], "Adaptador de corriente", (
        line("M8 3V8M16 3V8M4 8H20M6 8V11A6 6 0 0 0 18 11V8M12 17V21", 2.5))
    yield ["battery-ups"], "Sistema de alimentación ininterrumpida", (
        line("M5 4Q5 2 7 2H17Q19 2 19 4V20Q19 22 17 22H7Q5 22 5 20ZM9 6H15")
        + solid("M11 9H15L12.8 13H15.7L10 19L11 15H8.5Z"))
    yield ["battery-profile-powersave", "power-profile-power-saver"], "Ahorro de energía", (
        line("M3 21L14 10") + solid("M4 16C1 7 9 5 21 2C21 14 17 22 7 19L17.5 6Z"))
    yield ["battery-profile-performance", "power-profile-performance"], "Alto rendimiento", (
        line("M4 11L12 4L20 11M4 19L12 12L20 19", 3.1))
    yield ["speedometer", "battery-profile-balanced", "power-profile-balanced"], "Equilibrado", (
        line("M4.6 19A9.4 9.4 0 1 1 19.4 19M12 14L16 9", 2.5)
        + '<circle cx="12" cy="14" r="2.5" fill="currentColor"/>')
    crescent = solid("M12 2A10 10 0 1 0 22 14C14 17 7 9 12 2Z")
    yield ["system-suspend-uninhibited"], "Suspensión permitida", crescent
    yield ["system-suspend-inhibited"], "Suspensión bloqueada", (
        line("M4 4L20 20M6 9Q3 19 15 20.5M11 3L12 2Q10 10 21 13L20 15", 2.45))
    rays = line("M12 2V4M12 20V22M2 12H4M20 12H22M5 5L6.4 6.4M17.6 17.6L19 19"
                "M5 19L6.4 17.6M17.6 6.4L19 5", 2.3)
    yield ["brightness-high", "high-brightness"], "Brillo alto", (
        rays + '<circle cx="12" cy="12" r="5" fill="currentColor"/>')
    yield ["brightness-low", "low-brightness"], "Brillo bajo", (
        rays + '<circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2.2"/>')
    yield ["video-display-brightness", "display-brightness"], "Brillo de pantalla", (
        line("M4 4H20Q22 4 22 6V15Q22 17 20 17H4Q2 17 2 15V6Q2 4 4 4ZM12 17V21M8 21H16")
        + solid("M12 6.5A4 4 0 1 0 12 14.5A4 4 0 1 0 12 6.5ZM12 8V13A2.5 2.5 0 0 0 12 8Z"))
    keyboard = line("M4 10H20Q22 10 22 12V18Q22 20 20 20H4Q2 20 2 18V12Q2 10 4 10Z"
                    "M6 13.5H6.1M10 13.5H10.1M14 13.5H14.1M18 13.5H18.1M8 16.8H16", 2.1)
    yield ["input-keyboard-brightness", "keyboard-brightness"], "Brillo del teclado", (
        keyboard + line("M12 3V6M5 4L7 6M19 4L17 6"))
    colors = ("#ff8585", "#89db98", "#89c1ff") if night else ("#bc2735", "#16753a", "#125aac")
    yield ["input-keyboard-color"], "Color del teclado", keyboard + "".join(
        rect(x, 3.5, 5, 3.2, 1.2, color) for x, color in zip((3, 9.5, 16), colors))


def groups(night):
    yield from battery_artwork(night)
    yield from controls(night)
    yield from peripheral_artwork()


def artwork(night):
    for identifiers, _, shape in groups(night):
        for name in identifiers:
            yield name, shape
            yield name + "-symbolic", shape
        if identifiers[0] == "battery-100":
            yield "battery-symbolic", shape


LABELS = {ids[0]: label for ids, label, _ in groups(False)}
