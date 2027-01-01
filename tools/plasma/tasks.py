"""Flat Task Manager frames for both Plasma styles."""


def atlas(night, svg):
    normal = ("#2e343d", "#49525e") if night else ("#f2f4f7", "#c5ccd5")
    hover = ("#373e48", "#5a6472") if night else ("#fafbfc", "#aeb7c2")
    active = ("#3a424e", "#616b78") if night else ("#ffffff", "#aeb8c4")
    active_hover = ("#424b57", "#737d8b") if night else ("#f8f9fb", "#929eac")
    minimized = ("#272c34", "#3f4752") if night else ("#eceef2", "#d0d5dd")
    gold = "#ffd249" if night else "#edb008"
    red = "#ff7970" if night else "#cc3b35"
    green = "#50d6a0" if night else "#16835c"
    states = {
        "normal": (normal, None, None),
        "focus": (active, gold, None),
        "hover": (hover, None, None),
        "launcher-hover": (hover, None, None),
        "focus-hover": (active_hover, gold, None),
        "attention-hover": (hover, None, red),
        "minimized": (minimized, None, None),
        "attention": (normal, None, red),
        # Plasma overlays a second, variable-width frame on the current state.
        "progress": (("none", "none"), green, None),
    }
    sides = ("", "north-", "east-", "west-")
    parts = [frame(side + state, i * 48, j * 48, j >= 2, *args)
             for i, (state, args) in enumerate(states.items())
             for j, side in enumerate(sides)]
    return svg(parts, len(states), len(sides))


def frame(prefix, x, y, vertical, colors, stripe, led):
    # Keep the full hit target. A 46 px horizontal delegate paints a 38 px
    # button around 28 px of content. Adjacent buttons share a 4 px gap.
    dx, dy = (4, 2) if vertical else (2, 4)
    mx, my = (9, 10) if vertical else (10, 9)
    fill, edge = colors
    # Multiples of four keep the slices on whole pixels at quarter scales.
    # Give the progress overlay small end caps so it works at low values.
    overlay = fill == "none"
    sx, sy = (4, 8) if overlay else (16 if led else 12, 12)
    cw, ch = sx - dx, sy - dy
    parts = []

    def rect(left, top, width, height, color):
        return (f'<rect x="{left}" y="{top}" width="{width}" height="{height}" '
                f'fill="{color}"/>')

    def piece(name, left, top, width, height, art, flip_x=1, flip_y=1):
        # Invisible geometry fixes the slice bounds, even for empty overlays.
        bounds = f'<rect width="{width}" height="{height}" fill-opacity="0"/>'
        transform = f'translate({x + left} {y + top}) scale({flip_x} {flip_y})'
        parts.append(f'  <g id="{prefix}-{name}" transform="{transform}">{bounds}{art}</g>')

    piece("center", sx, sy, 16, 12, rect(0, 0, 16, 12, fill))
    for side, left, fx in (("left", 0, 1), ("right", 2 * sx + 16, -1)):
        art = "" if overlay else rect(dx, 0, cw, 12, fill) + rect(dx, 0, 1, 12, edge)
        piece(side, left, sy, sx, 12, art, fx)
    for side, top, fy in (("top", 0, 1), ("bottom", 2 * sy + 12, -1)):
        band = stripe if side == "bottom" else None
        piece(side, sx, top, 16, sy, rect(0, dy, 16, ch, fill)
              + rect(0, dy, 16, 3 if band else 1, band or edge), 1, fy)
        for end, left, fx in (("left", 0, 1), ("right", 2 * sx + 16, -1)):
            if overlay:
                piece(side + end, left, top, sx, sy, "", fx, fy)
                continue
            light = ""
            if led and side + end == "topright":
                light = f'<rect x="5" y="4" width="{cw - 5}" height="4" rx="1" fill="{led}"/>'
            corner = (f'<g transform="translate({dx} {dy})">'
                      f'<path d="M0 {ch} V6 A6 6 0 0 1 6 0 H{cw} V{ch} Z" fill="{edge}"/>'
                      f'<path d="M1 {ch} V6 A5 5 0 0 1 6 1 H{cw} V{ch} Z" fill="{fill}"/>{light}</g>')
            piece(side + end, left, top, sx, sy, corner, fx, fy)

    for side in ("left", "right", "top", "bottom"):
        w, h = (mx, 1) if side in ("left", "right") else (1, my)
        parts.append(f'  <rect id="{prefix}-hint-{side}-margin" x="{x + 2}" y="{y + 38}" '
                     f'width="{w}" height="{h}" fill="#fa00fe"/>')
    return "\n".join(parts)
