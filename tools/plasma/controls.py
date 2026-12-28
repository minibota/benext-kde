"""FrameSvg and single-element artwork used by Plasma Components 3.

The mixer, notifications and quick menus keep their own native models, actions,
accessibility and layout. The assets here are shared by all PC3 widgets.
"""


def shadow(x, y, extent=10):
    """Generate the same nine tiles for KSvg popups and KWindowShadow."""
    parts = ['''  <defs>
    <linearGradient id="shade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0" stop-color="#081320" stop-opacity="0"/>
      <stop offset=".55" stop-color="#081320" stop-opacity=".08"/>
      <stop offset="1" stop-color="#081320" stop-opacity=".29"/>
    </linearGradient>
    <radialGradient id="curve" cx="1" cy="1" r="1" fx="1" fy="1">
      <stop offset="0" stop-color="#081320" stop-opacity=".29"/>
      <stop offset=".45" stop-color="#081320" stop-opacity=".08"/>
      <stop offset="1" stop-color="#081320" stop-opacity="0"/>
    </radialGradient>
  </defs>''']
    center = 32 - 2 * extent
    parts.append(f'  <rect id="shadow-center" x="{x+extent}" y="{y+extent}" '
                 f'width="{center}" height="{center}" fill="none"/>')
    for edge, corner, dx, dy, angle in (
        ("top", "topleft", 0, 0, 0), ("right", "topright", 32, 0, 90),
        ("bottom", "bottomright", 32, 32, 180), ("left", "bottomleft", 0, 32, 270)
    ):
        transform = f'translate({x+dx} {y+dy}) rotate({angle})'
        parts.append(f'  <g id="shadow-{edge}" transform="{transform}">'
                     f'<rect x="{extent}" width="{center}" height="{extent}" fill="url(#shade)"/></g>')
        parts.append(f'  <g id="shadow-{corner}" transform="{transform}">'
                     f'<rect width="{extent}" height="{extent}" fill="url(#curve)"/></g>')
        parts.append(f'  <rect id="shadow-hint-{edge}-margin" x="{x+34}" y="{y}" '
                     f'width="{extent}" height="{extent}" fill="#fa00fe"/>')
    return "\n".join(parts)


def handles(night):
    """Plasma centers these SVG elements independently, using their natural bounds."""
    focus = "#89c5ff" if night else "#0753ab"
    hover = "#ffe39b" if night else "#995b00"
    variant = "dark" if night else "light"
    parts = [
        f'  <rect id="beryllium-{variant}" x="44" y="40" width="1" height="1" fill="#fa00fe"/>',
        '  <rect id="hint-handle-size" x="96" y="0" width="18" height="18" fill="#fa00fe"/>',
    ]
    for orientation, y, angle in (("horizontal", 48, 0), ("vertical", 96, 90)):
        # No strokes on the handle silhouette. Its natural size must stay 18 × 18.
        key = f"{orientation}-slider"
        parts.append(f'''  <g id="{key}-handle" transform="translate(0 {y})">
    <rect width="18" height="18" rx="4" fill="#273345"/>
    <rect x="1" y="1" width="16" height="16" rx="3" fill="#ffcf39"/>
    <path d="M3 2h12" stroke="#fff1a7" stroke-width="1.5"/>
    <path d="M3 16h12" stroke="#dfa126" stroke-width="1.5"/>
    <path transform="rotate({angle} 9 9)" d="M6 5h2v8H6z M10 5h2v8h-2z" fill="#664600"/>
  </g>
  <g id="{key}-shadow" transform="translate(48 {y})">
    <rect width="22" height="22" fill="none"/>
    <rect x="1" y="2" width="20" height="20" rx="6" fill="#081320" opacity=".14"/>
    <rect x="2" y="3" width="18" height="18" rx="4" fill="#081320" opacity=".2"/>
  </g>
  <g id="{key}-focus" transform="translate(96 {y})">
    <rect width="24" height="24" fill="none"/>
    <rect x="1" y="1" width="22" height="22" rx="6" fill="none" stroke="{focus}" stroke-width="2"/>
  </g>
  <g id="{key}-hover" transform="translate(144 {y})">
    <rect width="20" height="20" fill="none"/>
    <rect x=".5" y=".5" width="19" height="19" rx="5" fill="none" stroke="{hover}"/>
  </g>''')
    return "\n".join(parts)


def files(night, surface, line, frame, svg):
    """Yield the additional paths relative to a Plasma desktop theme."""
    blue = "#63afff" if night else "#1463c5"
    outline = "#85c1ff" if night else "#084b9d"
    track = "#444e5c" if night else "#cdd6e2"
    trim = "#7b889b" if night else "#7a899d"
    header = "#313946" if night else "#e1e6ee"
    hover = "#34537a" if night else "#d7eaff"
    pressed = "#344969" if night else "#cddffa"
    button = "#394350" if night else "#fbfcfe"
    rule = "#525e70" if night else "#b1bdcd"

    # plasma-pa paints the live audio meter with a second groove-highlight.
    # A translucent fill lets the overlapping, louder segment stay visible.
    yield "widgets/slider.svg", svg([
        frame("groove-", 0, 0, track, trim, margin=4),
        frame("groove-highlight-", 48, 0, blue, outline, margin=4, opacity=".70"),
        handles(night),
    ], 4, 3)
    bar = svg([
        frame("bar-inactive-", 0, 0, track, trim, margin=4),
        frame("bar-active-", 48, 0, blue, outline, margin=4),
        '  <rect id="hint-bar-size" x="0" y="34" width="8" height="8" fill="#fa00fe"/>',
    ], 2, 1)
    yield "widgets/bar_meter_horizontal.svg", bar
    yield "widgets/bar_meter_vertical.svg", bar
    yield "widgets/line.svg", svg([
        f'  <rect id="horizontal-line" width="16" height="1" fill="{rule}"/>',
        f'  <rect id="vertical-line" x="20" width="1" height="16" fill="{rule}"/>',
    ], 1, 1)

    # PlasmoidHeading is only used when dialogs/background is from the same
    # image set. Both PC3 notification popups and the mixer use this component.
    yield "widgets/plasmoidheading.svg", svg([
        frame("header-", 0, 0, header, line, "#ffcf39", margin=10, accent_side="top"),
        frame("footer-", 48, 0, header, line, margin=10),
    ], 2, 1)
    tab = "#3a414f" if night else "#ffda56"
    accent = "#ffcf39" if night else "#c58d00"
    yield "widgets/tabbar.svg", svg([
        frame(f"{direction}-active-tab-", 48*i, 0, tab, "#b49126", accent,
              margin=7, accent_side=side)
        for i, (direction, side) in enumerate((
            ("north", "bottom"), ("south", "top"), ("east", "left"), ("west", "right")
        ))
    ], 4, 1)

    # Qt Quick menus used widgets/background in Plasma 6.3. Recent releases
    # explicitly request solid/widgets/tooltip and draw the shadow separately.
    popup = svg([frame("", 0, 0, surface, line, margin=6),
                 frame("mask-", 48, 0, "#000000", "#000000"), shadow(96, 0)], 3, 1)
    yield "widgets/background.svg", popup
    yield "solid/widgets/tooltip.svg", popup
    yield "widgets/viewitem.svg", svg([
        frame("normal-", 0, 0, "none", "none"),
        frame("hover-", 48, 0, hover, "#4385c8"),
        frame("selected-", 96, 0, pressed, blue),
        frame("selected+hover-", 144, 0, hover, blue),
    ], 4, 1)
    yield "widgets/listitem.svg", svg([
        frame("normal-", 0, 0, "none", "none", margin=6),
        frame("hover-", 48, 0, hover, "#4385c8", margin=6),
        frame("pressed-", 96, 0, pressed, blue, margin=6),
        frame("section-", 144, 0, header, rule, margin=6),
        f'  <rect id="separator" y="35" width="24" height="1" fill="{rule}"/>',
    ], 4, 1)

    # Raised controls use hover/focus as transparent overlays. Flat buttons
    # render their hover surface and delegate their margins to toolbutton-hover.
    yield "widgets/button.svg", svg([
        frame("normal-", 0, 0, button, trim, margin=7),
        frame("pressed-", 48, 0, pressed, blue, margin=7),
        frame("hover-", 96, 0, "none", blue, margin=1),
        frame("focus-", 144, 0, "none", blue, margin=2),
        frame("mask-normal-", 0, 48, "#000000", "#000000", margin=7),
        frame("toolbutton-hover-", 48, 48, hover, "#4385c8", margin=5),
        frame("toolbutton-pressed-", 96, 48, pressed, blue, margin=5),
        frame("toolbutton-focus-", 144, 48, "none", blue, margin=1),
        shadow(192, 0, 2),
    ], 5, 2)
