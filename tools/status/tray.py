"""Small-panel artwork. Paths use a shared 24-unit grid without fonts or masks."""
LEVELS = ("muted", "low", "medium", "high", "high-warning", "high-danger")


def stroke(d, colour="currentColor", width=2.3):
    return f'<path d="{d}" stroke="{colour}" stroke-width="{width}" fill="none"/>'


def fill(d, colour="currentColor"):
    return f'<path d="{d}" fill="{colour}"/>'


def dot(x, y, r, colour="currentColor"):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{colour}"/>'


def box(x, y, w, h, r=2.4, solid=False):
    style = 'fill="currentColor"' if solid else 'stroke="currentColor" stroke-width="2.3" fill="none"'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" {style}/>'


def audio(mic, level, night):
    alert = ("#ff8b89" if night else "#bc2735") if level in ("muted", "high-danger") else (
        ("#ffcf39" if night else "#965600") if level == "high-warning" else "currentColor")
    if mic:
        body = box(5.5, 2, 7, 11.6, 3.5, True) + stroke("M2.5 11Q2.7 17 9 17Q14.5 17 15 13M9 17v4M5.5 21h7")
        if level == "muted":
            return body + stroke("M16.5 4l5 5m0-5-5 5", alert, 2.5)
        return body + "".join(stroke(f"M18.8 {15.5-i*5.7}h2.5", alert, 2.7)
                             for i in range(min(LEVELS.index(level), 3)))
    # Rounded tip and foot prevent the wedge from breaking into single pixels.
    body = fill("M3.3 7.5h2.6l4.4-3.8Q12 2.3 12 4.8v14.4q0 2.5-1.7 1.1l-4.4-3.8H3.3Q1.5 16.5 1.5 15V9Q1.5 7.5 3.3 7.5Z")
    if level == "muted":
        return body + stroke("M15.7 8.8l6 6.4m0-6.4-6 6.4", alert, 2.5)
    for i, d in enumerate(("M14.8 10q1.5 2 0 4", "M17.4 7.6q3 4.4 0 8.8", "M20 5q4.4 7 0 14")):
        if i < LEVELS.index(level):
            body += stroke(d, alert, 2.15)
    return body


def designs(night):
    """IDs ending in * need both normal and -symbolic files."""
    red = "#ff8986" if night else "#bb2938"
    blue = "#7ec2ff" if night else "#135fa9"
    gold = "#ffcf39" if night else "#995600"
    green = "#67e6ab" if night else "#00764e"
    badge = dot(18.5, 5.7, 4.6, "#19232e") + dot(18.5, 5.7, 3.45, "#ffcf39")
    bell = stroke("M4 16.8Q3.5 16.8 4 16L6 13V9a6 6 0 0 1 12 0v4l2 3q.5.8-.5.8ZM9.7 20.2q2.3 2 4.6 0")
    ringing = stroke("M13 3.1Q6 2 6 9v4l-2 3q-.5.8.5.8H20L18 13v-1M9.7 20.2q2.3 2 4.6 0")
    yield "notification-active* notification-new*", "Avisos pendientes", ringing + badge
    yield "notification-inactive* notification-empty*", "Sin avisos", bell
    yield "notifications-disabled* notification-disabled* notification-disabled-new*", "No molestar", stroke(
        "M6 9.5V13l-2 3q-.5.8.5.8h9M18 12V9A6 6 0 0 0 9.5 3.5M9.7 20.2q2.3 2 4.6 0M3.5 3.5l17 17", width=2.5)

    for mic, group in ((False, "audio-volume"), (True, "microphone-sensitivity")):
        for level in LEVELS:
            name = group + "-" + level
            body = audio(mic, level, night)
            yield name + "*", "", body
            yield f"{name}-rtl {name}-symbolic-rtl", "", f'<g transform="translate(24,0) scale(-1,1)">{body}</g>'

    headset = stroke("M3 14v-2a9 9 0 0 1 18 0v2") + box(2, 11.5, 5.7, 8, 2, True) + box(16.3, 11.5, 5.7, 8, 2, True)
    yield "audio-headphones* headphones-symbolic", "Auriculares", headset
    yield "audio-headset* headset-symbolic", "Auriculares con micrófono", headset + stroke("M19 18q-1 3-5 3h-2.5")
    yield "audio-speakers-symbolic audio-speaker-symbolic", "Altavoces", box(5, 2.5, 14, 19, 3) + dot(12, 14.5, 3.7) + dot(12, 7.2, 1.5)
    yield "audio-card-symbolic", "Interfaz de sonido", box(2.5, 5, 19, 14, 3) + stroke("M7 11v2M12 9v6M17 11v2")
    mic = box(8.5, 2, 7, 12, 3.5, True) + stroke("M5 10.5a7 7 0 0 0 14 0M12 18v3M9 21h6")
    yield "audio-input-microphone* audio-ready* microphone-symbolic", "Micrófono disponible", mic
    yield "audio-on* microphone-active-symbolic", "Micrófono en uso", mic + dot(20, 4, 2.7, red)
    yield "audio-off* microphone-disabled-symbolic", "Micrófono desactivado", stroke(
        "M5 11q0 6 7 6M12 17v4m-3 0h6M19 10.5l-.5 2M3 3l18 18") + fill("M9 4Q15-2 15.5 6V10ZM8 12V9L13 14Q8 15 8 12")
    camera = box(2.5, 6, 13, 12, 3) + fill("M18 9.5l3-2q1.5-.9 1.5 1v7q0 2-1.5 1l-3-2Z")
    yield "camera-ready* camera-video-symbolic", "Cámara disponible", camera
    yield "camera-on* camera-active-symbolic", "Cámara en uso", camera + dot(9, 12, 3.2, red)
    yield "camera-off* camera-disabled-symbolic", "Cámara desactivada", stroke(
        "M10 6h3q2.5 0 2.5 2.5V11M3 8v7q0 3 3 3h7M3 3l18 18") + fill("M18 9.5l3-2q1.5-.9 1.5 1v7q0 2-1.5 1l-3-2Z")
    yield "camera-web-symbolic", "Cámara web", stroke("M12 18v3M7 21h10M4.6 10a7.4 7.4 0 1 1 14.8 0a7.4 7.4 0 1 1-14.8 0") + dot(12, 10, 3.3)
    sharing = box(2.5, 3.5, 19, 14, 3) + stroke("M12 18v3M8 21h8")
    yield "video-display-symbolic display-symbolic", "Pantalla", sharing
    yield "screen-recording* media-recording* screen-recorder-symbolic", "Grabación de pantalla", sharing + dot(12, 10.5, 3.7, red)
    yield "screen-sharing* screen-share-symbolic video-display-sharing-symbolic", "Pantalla compartida", sharing + stroke("M12 14V7l-3 3M12 7l3 3", blue)
    yield "video-display-wireless-symbolic cast-symbolic", "Proyectar pantalla", stroke(
        "M3 8V6q0-2 2-2h14q2 0 2 2v12q0 2-2 2h-4M3 12q8 0 8 8M3 16q4 0 4 4") + dot(3, 20, 1.4)

    yield "klipper* edit-paste-clipboard-symbolic clipboard-symbolic", "Portapapeles", stroke(
        "M7 5H6Q4 5 4 7V19Q4 21 6 21H18Q20 21 20 19V7Q20 5 18 5H17M8.5 11.5h7M8.5 16h4") + box(7.5, 2, 9, 5.4, 2, True)
    yield "device-notifier* drive-removable-media-symbolic", "Discos y dispositivos", stroke(
        "M9 4H5Q3 4 3 6V18Q3 20 5 20H19Q21 20 21 18V10M10 14L21 3M14 3H21V10")
    yield "drive-removable-media-usb-symbolic drive-removable-media-usb-pendrive-symbolic", "Memoria USB", (
        box(6, 8, 12, 13, 2.5) + stroke("M8 8V3h8v5M10.5 16h3"))
    yield "drive-harddisk-symbolic drive-harddisk-system-symbolic drive-harddisk-usb-symbolic drive-harddisk-solidstate-symbolic", "Disco", (
        box(2.5, 12, 19, 8, 2.5) + stroke("M3 13.5L6 5q.5-1 2-1h8q1.5 0 2 1l3 8.5") + dot(17, 16, 1.4))
    yield "media-flash-sd-mmc-symbolic media-flash-symbolic", "Tarjeta de memoria", stroke("M5 20V9l6-6h7v17ZM12 7v3M15 7v3")
    yield "media-optical-symbolic drive-optical-symbolic", "Disco óptico", stroke("M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M7 15l1-1M16 10l1-1") + dot(12, 12, 2.4)
    yield "printer-symbolic cupsprinter-symbolic printer-printing* print-manager-symbolic", "Impresora", stroke(
        "M6 8V3h12v5M6 17H4q-2 0-2-2v-5q0-2 2-2h16q2 0 2 2v5q0 2-2 2h-2M6 14h12v7H6Z")
    handset = box(6, 2.5, 12, 19, 3) + stroke("M11 17.5h2")
    yield "smartphone-symbolic phone-symbolic", "Teléfono", handset
    yield "kdeconnect-tray* kdeconnect-indicator-symbolic kdeconnect-symbolic", "KDE Connect", (
        stroke("M9 17H5Q3 17 3 15V6Q3 4 5 4H17Q19 4 19 6M6 20h3") + box(12.5, 9, 9, 12.5, 2))
    yield "smartphoneconnected* smartphonetrusted*", "Teléfono conectado", handset + stroke("M9 10l2 2 4-5", green)
    yield "smartphonedisconnected*", "Teléfono desconectado", stroke("M6 10v9q0 2 2 2h6M18 14V5q0-2-2-2h-6M3 3l18 18")
    yield "media-playback-playing*", "En reproducción", fill("M6 5Q6 2 9 4L20 11Q22 12 20 13L9 20Q6 22 6 19Z")
    yield "media-playback-paused*", "En pausa", box(5, 4, 5.3, 16, 1.8, True) + box(13.7, 4, 5.3, 16, 1.8, True)
    yield "media-playback-stopped*", "Detenido", box(4.5, 4.5, 15, 15, 3, True)

    keys = box(2, 5, 20, 14, 2.5) + stroke("M8 15h8")
    yield "input-keyboard-symbolic keyboard-layout* keyboard-symbolic", "Distribución del teclado", keys + "".join(dot(x, 10, 1.3) for x in (6, 10, 14, 18))
    yield "input-keyboard-virtual-on* input-keyboard-virtual-show-symbolic", "Teclado virtual", keys + stroke("M9.5 11l2.5-2 2.5 2")
    yield "input-keyboard-virtual-off* input-keyboard-virtual-hide-symbolic", "Teclado virtual oculto", stroke(
        "M10 5h9q3 0 3 3v7M2 9v7q0 3 3 3h9M3 3l18 18")
    yield "input-caps-on*", "Bloqueo de mayúsculas", stroke("M7 15v-5H3l9-8 9 8h-4v5ZM7 20h10")
    yield "input-num-on*", "Bloqueo numérico", stroke("M10 4 7 20M17 4l-3 16M5 9h15M4 15h15")
    yield "input-touchpad-on* input-touchpad-symbolic", "Panel táctil", box(2.5, 4.5, 19, 15, 3) + stroke("M3 14h18M12 14v5")
    yield "input-touchpad-off*", "Panel táctil desactivado", stroke("M3 9v8q0 2.5 3 2.5h8M10 4.5h8.5q3 0 3 3V15M3 14h6M3 3l18 18")
    yield "input-mouse-symbolic", "Ratón", box(5, 2.5, 14, 19, 6.7) + stroke("M12 6v3")
    moon = stroke("M18 16A9.8 9.8 0 0 1 8 4a9 9 0 1 0 12 12Z")
    yield "redshift-status-on-symbolic night-light-on* night-light-symbolic", "Luz nocturna", moon + dot(16.5, 7.3, 2.6, gold)
    yield "redshift-status-off* night-light-off*", "Luz nocturna desactivada", stroke("M4 8a9 9 0 0 0 12 12M9 4q0 9 11 11M3 3l18 18")
    yield "redshift-status-day* night-light-day*", "Horario diurno", dot(12, 12, 4.5) + stroke(
        "M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1 1M18 18l1 1M5 19l1-1M18 6l1-1")
    shield = stroke("M12 2.5L20 6v5q0 6-8 10.5Q4 17 4 11V6Z")
    yield "firewall-applet* firewall-applet-shields_up*", "Cortafuegos", shield
    yield "firewall-applet-panic* firewall-applet-error*", "Alerta del cortafuegos", shield + stroke("M12 8v4", red) + dot(12, 15.7, 1.35, red)
    yield "software-updates-security* update-high*", "Actualización de seguridad", shield + stroke("M8.8 11.8l2.3 2.3 4.6-5", green)
    download = stroke("M4 15v3q0 2 2 2h12q2 0 2-2v-3M12 3v11l-4-4M12 14l4-4")
    yield "software-updates-updates* software-updates-additional* kpackagekit-updates* update-low* system-software-update-symbolic", "Actualizaciones disponibles", download
    yield "software-updates-important* software-updates-release* update-medium*", "Actualización importante", download + dot(19.5, 5, 3, gold)
    yield "software-updates-inactive* update-none*", "Sistema al día", stroke("M4 15v3q0 2 2 2h12q2 0 2-2v-3M6 9l4 4 8-9")
    yield "state-sync* emblem-synchronizing-symbolic", "Sincronización", stroke(
        "M4 9a8.6 8.6 0 0 1 15-2l1 2m0-5v5h-5M20 15a8.6 8.6 0 0 1-15 2l-1-2m0 5v-5h5")
    vault = box(3, 4, 18, 16, 3) + stroke("M6.5 10v4M16.5 12h1")
    yield "plasmavault-symbolic plasmavault", "Caja fuerte", vault + dot(12, 12, 2.5)
    yield "plasmavault_error* plasmavault-error-symbolic", "Caja fuerte bloqueada", vault + stroke("M12 8v4", red) + dot(12, 15.6, 1.3, red)
    yield "wallet-closed*", "Cartera cerrada", box(3, 5, 18, 15, 3) + stroke("M20 10h-4a2.5 2.5 0 0 0 0 5h4")
    yield "wallet-open*", "Cartera abierta", stroke("M3 10V7l14-4v6M3 9h18v11H3Z") + dot(16, 14.5, 1.7)
    mark = fill("M3 6Q3 5 4 5H10L12.5 7H20Q21 7 21 8V11Q21 12 20 12H4Q3 12 3 11ZM3 15Q3 14 4 14H10L12.5 16H20Q21 16 21 17V19Q21 20 20 20H4Q3 20 3 19Z")
    yield "start-here-kde* start-here* distributor-logo-beryllium*", "Menú de aplicaciones", mark


def artwork(night):
    for group, _, body in designs(night):
        for name in group.split():
            yield name.rstrip("*"), body
            if name.endswith("*"):
                yield name[:-1] + "-symbolic", body


LABELS = {group.split()[0].rstrip("*"): label for group, label, _ in designs(False) if label}
