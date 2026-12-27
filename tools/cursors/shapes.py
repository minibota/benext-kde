"""Original 24-unit vectors. Hotspots are in the same logical coordinates."""
INK = "#162130"
WHITE = "#FFFFFF"
GOLD = "#FFCD36"
BLUE = "#69C2FF"
RED = "#FF685F"


def path(d, fill=INK, stroke=WHITE, width=1.35):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def line(d, color, width):
    return path(d, "none", color, width)


def stroke(d, width=2):
    return line(d, WHITE, width + 2.4) + line(d, INK, width)


def ring(x, y, radius, fill=INK, outline=WHITE, width=1.3):
    return (f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" '
            f'stroke="{outline}" stroke-width="{width}"/>')


def rotate(shape, angle, cx=12, cy=12):
    return f'<g transform="rotate({angle} {cx} {cy})">{shape}</g>'


def arrow():
    body = path("M3 2 L19 13.7 12.6 14.3 16.4 21.1 12.2 23 8.6 15.8 3 20Z")
    return body + line("M10.9 15.3 13.6 20.25", GOLD, 1.65)


def badge(symbol, color=GOLD):
    return arrow() + ring(17, 17, 6) + line(symbol, color, 1.65)


def spinner(progress):
    x, y, r = (17, 17, 5) if progress else (12, 12, 8)
    base = (arrow() if progress else "") + ring(x, y, r + 1.2)
    inner = 2 if progress else 4.5
    base += ring(x, y, inner, "none", "#617189", 1.25)
    arc = (line("M17 13.6 A3.4 3.4 0 0 1 20.4 17", GOLD, 2.35) if progress else
           line("M12 5.6 A6.4 6.4 0 0 1 18.4 12", GOLD, 2.8)
           + line("M12 18.4 A6.4 6.4 0 0 1 5.6 12", BLUE, 2.8))
    return [base + rotate(arc, deg, x, y) for deg in range(0, 360, 45)]


def hand(kind):
    if kind == "pointer":
        body = ("M8.2 13.5 V3.8 C8.2 1.1 12 1.1 12 3.8 V10 "
                "Q12 6.4 15.2 8.2 L15.5 10.5 Q16 7.7 18.5 9.5 L19 12 "
                "Q20 9.8 22 11.6 L21.5 17 19.7 22 H9 L3 14.4 "
                "C1.3 12.1 3.8 10.3 5.4 11.6 Z")
    elif kind == "grab":
        body = ("M7 12 5 5.6 C4.3 3.1 7.4 2.2 8.3 4.6 L10 9.1 9.9 3.4 "
                "C9.9 0.9 13.3 0.9 13.3 3.4 L13.6 9 14.8 4 "
                "C15.5 1.5 18.8 2.6 18 5.4 L17 10.2 19.3 7 "
                "C20.8 5 23 6.5 22 8.6 L20 15.8 18 22 H8.3 L2 13 "
                "C0.7 10.7 3.1 9.2 4.8 10.4 Z")
    else:
        body = ("M6 12 V8 C6 5 9.2 5 9.7 6.5 V9 5.5 "
                "C9.8 3.3 13.2 3.3 13.4 5.5 V9 6.5 "
                "C14.3 4.5 17 5.1 17.4 7 V10 8 Q20 6 21 9 V15 "
                "L18 21 H8 L3.2 13 Q2 9.9 6 10 Z")
    x, y = (13, 19) if kind != "grabbing" else (12, 18)
    return path(body) + line(f"M{x-2} {y}h5", BLUE if kind == "grab" else GOLD, 1.65)


def zoom(plus):
    lens = stroke("M14.4 14.4 21 21", 3.25) + ring(9.4, 9.4, 7.7)
    return lens + line("M5.9 9.4h7" + ("M9.4 6v6.8" if plus else ""), GOLD, 2)


def shapes():
    """Yield canonical name, logical hotspot and SVG body or list of frames."""
    middle = (12, 12)
    tip = (3, 2)
    yield "default", tip, arrow()
    yield "right_ptr", (21, 2), f'<g transform="translate(24 0) scale(-1 1)">{arrow()}</g>'
    yield "center_ptr", (12, 2), path("M12 2 21 18 14 15 14 22H10V15L3 18Z") + line("M12 16V20", GOLD, 1.6)
    yield "pointer", (10, 2), hand("pointer")
    yield "grab", middle, hand("grab")
    yield "grabbing", middle, hand("grabbing")
    yield "wait", middle, spinner(False)
    yield "progress", tip, spinner(True)
    yield "copy", tip, badge("M14 17h6 M17 14v6")
    yield "alias", tip, badge("M14 20L20 14 M15 14H20V19", BLUE)
    yield "help", tip, badge("M15 15 C15 12.5 20.8 12.7 19 15.8 Q17 17 17 18 M17 20.5h.01")
    yield "context-menu", tip, badge("M14.5 14.5h5 M14.5 17h5 M14.5 19.5h5", BLUE)
    yield "no-drop", tip, badge("M14.4 14.4l5.2 5.2", RED)
    yield "not-allowed", middle, ring(12, 12, 10) + ring(12, 12, 6.6, "none", RED, 2.2) + line("M7 7 17 17", RED, 2.2)
    yield "zoom-in", (9, 9), zoom(True)
    yield "zoom-out", (9, 9), zoom(False)
    beam = stroke("M8 3H10L12 4.4 14 3H16 M12 4V20 M8 21H10L12 19.6 14 21H16", 1.85)
    yield "text", middle, beam
    yield "vertical-text", middle, rotate(beam, 90)
    yield "crosshair", middle, stroke("M12 2.5V8 M12 16V21.5 M2.5 12H8 M16 12H21.5", 1.6) + ring(12, 12, 1.65, GOLD, INK, 1)
    yield "cell", middle, stroke("M12 3V21 M3 12H21", 2.75) + ring(12, 12, 1.5, GOLD, "none")
    yield "x-cursor", middle, stroke("M5 5L19 19 M19 5L5 19", 3)
    move = path("M12 1 17 6.8H13.6V10.4H17.2V7L23 12 17.2 17V13.6H13.6V17.2H17L12 23 7 17.2H10.4V13.6H6.8V17L1 12 6.8 7V10.4H10.4V6.8H7Z")
    yield "move", middle, move + ring(12, 12, 1.6, GOLD, "none")
    axis = path("M1 12 8.6 5V10H15.4V5L23 12 15.4 19V14H8.6V19Z") + line("M10.6 12H13.4", GOLD, 1.6)
    for i, name in enumerate(("ew-resize", "nwse-resize", "ns-resize", "nesw-resize")):
        yield name, middle, rotate(axis, 45 * i)
    split = path("M1 12 8 6V10H16V6L23 12 16 18V14H8V18Z") + stroke("M12 4V20", 2.25)
    for i, name in enumerate(("col-resize", "row-resize")):
        yield name, middle, rotate(split, 90 * i)
    single = path("M12 2 20 11H14V21H10V11H4Z") + line("M12 14V19", GOLD, 1.7)
    for i, (direction, hot) in enumerate(zip(("up", "right", "down", "left"), ((12, 2), (22, 12), (12, 22), (2, 12)))):
        yield direction + "-arrow", hot, rotate(single, 90 * i)
    pen = path("M2 22 4 15 17 2 22 7 9 20Z") + line("M15 5L19 9", GOLD, 2) + line("M4.6 18.8 6 17.4", BLUE, 2)
    yield "pencil", (2, 22), pen
    picker = path("M2 22 3.5 17 12 8.5 10.5 7 13 4.5 14.5 6 18.5 2 22 5.5 18 9.5 19.5 11 17 13.5 15.5 12 7 20.5Z")
    yield "color-picker", (2, 22), picker + line("M5.5 18.5 12 12", BLUE, 2)
