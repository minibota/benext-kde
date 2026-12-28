"""Original 96-unit drawings, with simplified 24 px variants for Plasma panels."""
from contextlib import contextmanager

# All the materials are lit from the top left. Only referenced gradients are exported.
MATERIALS = {
    "blue": ("#37beff", "#0a7cee", "#0751a8"),
    "indigo": ("#7b9bff", "#4b5ee3", "#332590"),
    "navy": ("#455a72", "#203149", "#101827"),
    "steel": ("#f0f7ff", "#bdcde0", "#7d95ae"),
    "page": ("#ffffff", "#f7fbff", "#c5e1fc"),
    "aqua": ("#5eeefc", "#0bbbe7", "#0273b8"),
    "mint": ("#60e3b0", "#02ab80", "#007367"),
    "green": ("#a5e941", "#3bbf57", "#078256"),
    "sun": ("#ffec70", "#ffbd1e", "#f27b09"),
    "amber": ("#ffc96c", "#f79a35", "#ce5a0e"),
    "orange": ("#ffb235", "#ff761a", "#da3a0c"),
    "coral": ("#f78a5b", "#e36c44", "#db613b"),
    "red": ("#ff8b67", "#fa4446", "#b90040"),
    "fire": ("#ffed57", "#ff7319", "#f00850"),
    "purple": ("#eb96ff", "#aa50ee", "#6725c5"),
    "ocean": ("#3ceaf7", "#0575e4", "#302796"),
}


class Icon:
    """Small subset of SVG supported by QtSvg, without external assets or fonts."""

    def __init__(self, dark, compact):
        self.compact = compact
        self.defs = {}
        self.layers = []
        self.rim = "#7592b2" if dark else "#253c59"
        self.border = "#559fc9" if dark else "#264965"
        self.blue = "#40bfff" if dark else "#0753ab"
        self.width = 2.8 if compact else 1.5

    def colour(self, name):
        if name not in MATERIALS:
            return name
        a, b, c = MATERIALS[name]
        self.defs[name] = (
            f'    <linearGradient id="{name}" x1="30%" y1="0%" x2="46%" y2="100%">'
            f'<stop stop-color="{a}"/><stop offset=".54" stop-color="{b}"/>'
            f'<stop offset="1" stop-color="{c}"/></linearGradient>'
        )
        return f'url(#{name})'

    def shape(self, tag, geometry, fill, stroke="", width=None, opacity=1):
        attributes = f'{geometry} fill="{self.colour(fill)}"'
        if stroke:
            attributes += f' stroke="{self.colour(stroke)}" stroke-width="{width or self.width}"'
        if opacity != 1:
            attributes += f' opacity="{opacity}"'
        self.layers.append(f'  <{tag} {attributes}/>')

    def path(self, d, *style):
        self.shape("path", f'd="{d}"', *style)

    def rect(self, x, y, w, h, r, *style):
        self.shape("rect", f'x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"', *style)

    def dot(self, x, y, r, *style):
        self.shape("circle", f'cx="{x}" cy="{y}" r="{r}"', *style)

    def line(self, d, colour, width, opacity=1):
        self.path(d, "none", colour, width, opacity)

    def glint(self, d):
        if not self.compact:
            self.line(d, "#ffffff", 1.6, .67)

    @contextmanager
    def group(self, transform):
        self.layers.append(f'  <g transform="{transform}">')
        yield
        self.layers.append("  </g>")

    def render(self):
        size = 24 if self.compact else 96
        return "\n".join([
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            'viewBox="0 0 96 96" stroke-linejoin="round" stroke-linecap="round">',
            '  <defs>', *self.defs.values(), '  </defs>',
            *([] if self.compact else [
                '  <ellipse cx="48" cy="85" rx="38" ry="6" fill="#062249" opacity=".055"/>',
                '  <ellipse cx="48" cy="85" rx="31" ry="4" fill="#062249" opacity=".1"/>',
            ]),
            *self.layers, '</svg>', ''
        ])


# The sloped faces echo the folder covers. The large symbols stay legible in a panel.
TILT = "matrix(1 -.13 0 1 0 6)"


def dolphin(i):
    # Twin-pane file browser with a yellow tab.
    with i.group(TILT):
        i.rect(5, 14, 81, 67, 9, "#074995", i.blue)
        i.rect(11, 17, 80, 66, 8, "blue", i.blue)
        i.glint("M13 68V26Q13 19 20 19H81")
        i.rect(16, 23, 70, 53, 5, "page", "#084ea0")
        i.rect(16, 23, 23, 53, 4, "#a2dcff")
        i.path("M16 33V27Q16 23 20 23H82Q86 23 86 27V33Z", "#1479e7")
        i.path("M16 33V24Q16 21 20 21H40L45 25H48V33Z", "sun")
        i.line("M22 44H32M22 54H31M22 64H28", "#176ab9", 5)
        # A dolphin silhouette, distinct from a generic blue folder.
        i.path("M41 63Q44 48 57 45L53 39Q61 39 66 44Q76 44 79 49L84 51Q84 54 74 53"
               "Q68 54 66 57L71 63Q64 63 60 59Q48 62 47 67L51 71Q44 71 42 68L38 71Z", "blue")
        if not i.compact:
            i.dot(74, 49, 1.3, "#e5faff")


def konsole(i):
    with i.group(TILT):
        i.rect(4, 14, 83, 66, 8, "steel", i.rim)
        i.rect(10, 17, 82, 65, 8, "navy", i.rim)
        i.path("M10 31V25Q10 17 18 17H84Q92 17 92 25V31Z", "steel", i.rim)
        i.path("M10 31V25Q10 17 18 17H45L51 23V31Z", "sun", "#ac7008")
        i.glint("M13 26Q13 19 20 19H43")
        if not i.compact:
            i.line("M73 24H83", "#466282", 3)
        i.line("M24 43L39 55L24 68", "#eaffff", 8 if i.compact else 7)
        i.line("M49 68H73", "#65ffc4", 7)


def kate(i):
    with i.group(TILT):
        i.rect(11, 8, 63, 76, 6, "blue", i.blue)
        i.rect(16, 11, 61, 75, 5, "page", i.border)
        i.rect(12, 9, 12, 76, 4, "blue", i.blue)
        i.glint("M14 79V14")
        i.line("M34 28H63M34 40H55M34 52H48", "#317cca", 5)
        if not i.compact:
            i.line("M34 64H41", "#79aade", 4)
    with i.group("rotate(35 66 59)"):
        i.path("M57 82V29H75V82L66 95Z", "sun", "#7c4c16")
        i.path("M57 32V26Q57 21 62 21H70Q75 21 75 26V32Z", "red", "#87373d")
        i.rect(57, 32, 18, 7, 1, "steel", i.border)
        i.path("M57 80L66 95L75 80Z", "#ffe4bb", "#92551f")
        i.path("M61 87H71L66 95Z", "#202634")
        i.glint("M61 40V78")


def firefox(i):
    i.dot(49, 50, 37, "indigo", "#6241b6")
    i.dot(53, 54, 25, "purple")
    i.path("M17 29Q13 16 24 11L31 23L45 18L41 31L49 39L39 43Q29 43 29 54"
           "C32 67 52 73 66 59Q72 51 66 40Q56 28 54 16L54 5Q64 17 71 18L74 10"
           "C95 29 96 59 78 78C61 97 25 92 12 70Q0 49 17 29Z", "fire", "#d34418")
    i.path("M18 45Q28 40 39 43Q28 45 30 55Q36 69 57 64Q38 81 20 65Q12 56 18 45Z", "orange")
    i.path("M61 23C86 40 86 66 62 75Q78 59 68 43Z", "#ffcd35")
    i.dot(30, 34, 2.7, "#5a2042")
    i.glint("M18 28Q16 20 23 14M58 14Q69 23 74 22")


def browser(i, mono=False):
    a, b, c = ("aqua", "blue", "indigo") if mono else ("red", "sun", "green")
    i.dot(48, 47, 42, "navy", i.border)
    i.path("M12 25A42 42 0 0 1 86.6 30H49L33 56Z", a)
    i.path("M86.6 30A42 42 0 0 1 48 89H45L65 52L54 30Z", b)
    i.path("M45 89A42 42 0 0 1 12 25L33 54L59 63Z", c)
    i.glint("M12 29A40 40 0 0 1 83 28")
    i.dot(48, 47, 19, "page", "#254671", 1)
    i.dot(48, 47, 14, "ocean" if mono else "blue")
    i.glint("M37 45Q42 32 54 37")


def google_chat(i):
    with i.group(TILT):
        i.path("M22 23V15Q22 9 30 9H80Q88 9 88 17V57Q88 64 80 64H77V79L58 64H26Z", "blue", i.blue)
        i.path("M25 29V17Q25 12 32 12H56V29Z", "red")
        i.path("M56 12H78Q85 12 85 19V41H69V29H56Z", "sun")
        i.path("M7 35Q7 24 18 24H61Q72 24 72 35V61Q72 72 61 72H36L17 84V72Q7 72 7 61Z", "mint", "#007761")
        i.glint("M9 49V35Q9 26 18 26H61")
        i.line("M21 42H57M21 55H45", "#ffffff", 7)


def vlc(i):
    i.path("M6 69L64 58L90 68V79L32 90L6 80Z", "orange", "#ad440e")
    i.path("M6 69L64 58L90 68L32 80Z", "amber", "#be5012")
    i.path("M20 68L40 13Q41 8 48 8Q55 8 56 13L76 68C66 79 30 79 20 68Z", "orange", "#bd420b")
    i.path("M36 24Q48 30 60 24L64 35Q49 42 32 35Z M28 46Q48 55 68 46L72 58Q48 68 24 58Z", "page")
    i.glint("M27 67L44 14Q46 10 51 11")
    i.glint("M9 70L32 79L86 69")


def settings(i):
    # Wide gear teeth survive downsampling at 16 px.
    i.path("M40 5H56L59 16L64 19L74 13L85 24L79 34L81 39L92 42V56L81 59L78 64"
           "L84 74L73 85L63 79L58 81L55 91H40L37 81L32 79L22 85L11 74L17 64L15 59"
           "L4 56V41L15 38L17 33L11 23L22 12L32 18L37 16Z", "steel", i.border, 2)
    i.glint("M7 47V43L17 40L20 33L14 23L22 15L32 20L39 18L42 7H54")
    i.dot(48, 48, 26, "navy", "#ebf6ff", 2)
    i.dot(48, 48, 20, "blue")
    i.line("M39 48L45 55L58 41", "#ffffff", 6)


def discover(i):
    with i.group(TILT):
        i.line("M31 34V24C31 4 63 4 63 24V34", i.border, 8)
        i.path("M15 27H72L79 34L86 80L77 85H21L9 78Z", "blue", i.blue)
        i.path("M15 27L23 34L21 85L9 78Z", "#0753a1")
        i.path("M23 33H79L86 80Q86 85 78 85H21Z", "aqua", i.blue)
        i.glint("M24 79L25 35H76")
        i.line("M40 39V24C40 5 69 5 69 24V39", "#145186", 7)
        i.line("M40 39V24C40 5 69 5 69 24V39", "#fcfbef", 4)
        i.path("M53 41L59 53L72 55L62 64L64 77L53 70L41 76L44 64L34 55L47 53Z", "sun", "#b56d06")


def ark(i):
    i.path("M7 21L59 8L89 21V75L37 89L7 75Z", "amber", "#904917")
    i.path("M7 21L37 34V89L7 75Z", "#b96422", "#804016")
    i.path("M7 21L59 8L89 21L37 34Z", "sun", "#a5561c")
    i.glint("M12 21L59 10L84 21M39 83V36L86 24")
    i.path("M25 17L41 13L70 26V70L55 74V30Z", "navy", "#5a3f2a")
    if not i.compact:
        i.line("M59 35H63M63 40H67M59 45H63M63 50H67", "#e4f6ff", 3)
        i.line("M16 65L27 70", "#ffe8a6", 4)
    i.rect(55, 55, 15, 21, 4, "steel", i.rim)
    i.rect(59, 64, 7, 7, 2, "navy")


def spectacle(i):
    with i.group(TILT):
        i.path("M6 30L18 21H28L35 11H61L73 21H82Q90 21 90 30V69Q90 78 82 78H19L6 70Z", "steel", i.rim)
        i.rect(13, 27, 78, 54, 8, "navy", i.rim)
        i.rect(19, 17, 14, 7, 2, "red", "#a72134")
        i.line("M21 38H29", "#ffcd27", 6)
        i.glint("M15 65V35Q15 29 22 29H83")
        i.dot(56, 54, 31, "steel", i.rim)
        i.dot(56, 54, 25, "navy")
        i.dot(56, 54, 18, "ocean")
        i.dot(50, 47, 6, "#d5ffff")
        if not i.compact:
            i.dot(64, 58, 3, "#868cff")
            i.line("M22 49V67", "#5d748b", 3)


def okular(i):
    with i.group(TILT):
        i.rect(12, 10, 64, 74, 6, "red", "#ad2551")
        i.rect(18, 14, 62, 72, 4, "page", i.border)
        i.path("M24 14H40V41L32 34L24 41Z", "red")
        i.line("M47 25H68M47 36H58M28 52H50M28 64H43", "#5588b6", 4)
    i.line("M71 69L86 84", i.rim, 14)
    i.line("M71 69L86 84", "#21334a", 9)
    i.dot(58, 57, 23, "aqua", i.border, 4)
    i.dot(58, 57, 17, "page")
    i.path("M43 57Q58 39 73 57Q58 75 43 57Z", "blue")
    i.dot(58, 57, 6, "#102e60")
    i.dot(56, 55, 2.5, "#eeffff")


def envelope(i):
    i.rect(6, 20, 84, 60, 7, "blue", i.blue)
    i.path("M7 25L47 53L89 25V73Q89 79 82 79H13Q7 79 7 73Z", "page", i.blue)
    i.path("M9 76L47 45L87 76Q85 79 80 79H14Q10 79 9 76Z", "steel", "#7098bd")
    i.path("M7 25Q8 20 14 20H82Q88 20 89 25L51 56Q48 58 45 56Z", "page", i.blue)
    i.glint("M9 26L46 54Q48 56 50 54L87 26")


def kmail(i):
    with i.group(TILT):
        envelope(i)
    i.dot(70, 67, 21, "blue", i.blue)
    i.line("M63 56V78M77 56L64 67L77 78", "#fbffff", 6)


def elisa(i):
    i.dot(45, 48, 41, "purple", "#662bc2")
    i.glint("M8 41Q19 3 55 11")
    i.dot(45, 48, 31, "indigo")
    if not i.compact:
        i.dot(45, 48, 23, "none", "#d4bbff", 1.2, .5)
        i.dot(45, 48, 28, "none", "#d4bbff", 1.2, .5)
    i.dot(45, 48, 14, "red")
    i.dot(45, 48, 5, "#4a137c")
    i.path("M66 58V23Q66 18 70 21L87 30Q95 37 88 47Q84 39 76 39V68"
           "C76 87 42 92 42 73Q42 59 66 58Z", "sun", "#9d4705")
    i.glint("M69 56V24L85 32M46 69Q51 60 66 61")


def monitor(i):
    i.path("M39 64H57L60 79L73 83V88H23V83L36 79Z", "steel", i.rim)
    i.rect(5, 10, 86, 62, 8, "steel", i.rim)
    i.rect(10, 15, 76, 51, 4, "navy", i.rim)
    i.glint("M8 36V19Q8 12 16 12H80")
    if not i.compact:
        i.line("M15 31H80M15 49H80M29 20V60M48 20V60M67 20V60", "#5581a9", 1.5, .5)
    i.line("M16 45H29L38 25L49 56L61 33L67 45H80", "#62ffc3", 7 if i.compact else 5)


def calculator(i):
    with i.group(TILT):
        i.rect(11, 6, 69, 81, 8, "steel", i.rim)
        i.rect(16, 9, 69, 81, 8, "navy", i.rim)
        i.rect(23, 16, 55, 20, 4, "#b8efd5", "#0c2e3b")
        i.line("M56 26H61M69 21V30", "#255262", 4)
        i.glint("M20 17Q21 11 27 11H74")
        for x in (23, 43, 63):
            for y in (42, 57, 72):
                if x == 63 and y == 72:
                    continue
                height = 26 if x == 63 and y == 57 else 11
                i.rect(x, y, 14, height, 2, "sun" if x == 63 else "steel")
        if not i.compact:
            i.line("M67 70H73M70 67V73", "#782f14", 2)


def gwenview(i):
    i.rect(9, 15, 73, 62, 5, "navy", i.rim)
    with i.group(TILT):
        i.rect(14, 21, 76, 62, 5, "page", i.border)
        i.rect(20, 27, 64, 46, 2, "aqua")
        i.dot(68, 40, 9, "sun")
        i.path("M20 66L40 40L68 73H20Z", "mint")
        i.path("M32 51L40 40L50 51L42 49L38 53Z", "#efffff")
        i.path("M36 73Q53 58 70 55L84 64V73Z", "green")
        i.glint("M18 42V25H84")


def calendar(i):
    with i.group(TILT):
        i.rect(8, 15, 79, 70, 7, "steel", i.rim)
        i.rect(11, 15, 77, 65, 6, "page", i.border)
        i.path("M11 36V22Q11 15 18 15H81Q88 15 88 22V36Z", "red", "#b9243c")
        i.line("M29 11V23M69 11V23", "#334561", 10)
        i.line("M29 11V20M69 11V20", "#d5e7f6", 5)
        i.line("M25 51L35 45V70M26 70H43M50 46H71L57 70", "#173960", 7)
        i.glint("M13 30V22Q13 17 20 17H23M36 17H62")


def kdenlive(i):
    with i.group(TILT):
        i.rect(8, 29, 81, 52, 5, "navy", i.rim)
        i.line("M11 40H86", "#96b5d3", 3)
        i.rect(15, 48, 28, 10, 2, "aqua")
        i.rect(31, 64, 27, 10, 2, "purple")
        i.path("M50 43Q50 40 54 42L80 57Q83 59 80 61L54 75Q50 77 50 73Z", "sun")
        with i.group("rotate(-8 9 30)"):
            i.rect(7, 16, 81, 15, 3, "navy", i.rim)
            for x in (9, 29, 49, 69):
                i.path(f"M{x} 31l9 -15h10l-9 15Z", "page")


def telegram(i):
    i.dot(48, 47, 42, "aqua", i.blue)
    i.glint("M12 32A40 40 0 0 1 77 20")
    i.path("M17 44L74 21Q79 19 78 24L67 73Q66 78 61 74L47 64L38 71L32 54L17 49Q12 47 17 44Z",
           "page", "#0a73b5")
    i.path("M32 54L67 31L40 59L38 71Z", "#72bbe9")
    i.path("M40 59L38 71L47 64Z", "#4589c6")


def code(i):
    # Folded blue ribbon.
    i.path("M9 26L18 17L66 59L66 89L9 35Z", "ocean", i.blue)
    i.path("M9 62L66 8V33L18 78L9 70Z", "aqua", i.blue)
    i.path("M66 8L87 15V80L66 89Z", "blue", i.blue)
    i.glint("M13 62L64 12M69 12L84 17")


def spotify(i):
    i.dot(48, 47, 42, "green", "#0b8d44")
    i.glint("M11 34A40 40 0 0 1 77 20")
    i.line("M21 33Q50 25 76 38", "#112634", 9)
    i.line("M25 49Q47 42 71 54", "#112634", 8)
    i.line("M29 64Q47 58 65 69", "#112634", 7)


def thunderbird(i):
    i.dot(49, 49, 40, "ocean", i.blue)
    with i.group("translate(10 27) scale(.8 .69)"):
        envelope(i)
    i.path("M8 44Q6 16 41 11L33 5Q64 2 76 26Q57 17 48 32L40 44Q30 34 22 47Q19 63 36 81"
           "Q15 78 8 56L4 63Z", "aqua", i.blue)
    i.path("M33 36Q43 35 52 45L33 44Z", "sun", "#bd6816")
    i.dot(32, 29, 4.5, "#1d315d")
    i.dot(33, 28, 1.5, "#ffffff")
    i.glint("M11 40Q16 18 45 13")
    i.path("M76 45L89 34Q94 64 68 79L61 74L70 68Z", "blue")


# Each row starts with a compact, stable icon name for custom launchers and previews.
APPLICATIONS = {
    "dolphin org.kde.dolphin system-file-manager": dolphin,
    "konsole org.kde.konsole utilities-terminal": konsole,
    "kate org.kde.kate": kate,
    "firefox firefox-esr org.mozilla.firefox": firefox,
    "google-chrome google-chrome-stable com.google.Chrome": browser,
    "chromium chromium-browser org.chromium.Chromium": lambda i: browser(i, mono=True),
    "google-chat googlechat chat.google.com": google_chat,
    "vlc org.videolan.VLC": vlc,
    "systemsettings systemsettings5 systemsettings6 org.kde.systemsettings": settings,
    "plasmadiscover plasma-discover org.kde.discover": discover,
    "ark org.kde.ark": ark,
    "spectacle org.kde.spectacle": spectacle,
    "okular org.kde.okular": okular,
    "kmail org.kde.kmail2 org.kde.kmail": kmail,
    "elisa org.kde.elisa": elisa,
    "plasma-systemmonitor org.kde.plasma-systemmonitor utilities-system-monitor": monitor,
    "kcalc org.kde.kcalc accessories-calculator": calculator,
    "gwenview org.kde.gwenview": gwenview,
    "kalendar org.kde.kalendar org.kde.merkuro.calendar merkuro-calendar": calendar,
    "kdenlive org.kde.kdenlive": kdenlive,
    "telegram telegram-desktop org.telegram.desktop Telegram": telegram,
    "code visual-studio-code com.visualstudio.code": code,
    "spotify com.spotify.Client": spotify,
    "thunderbird org.mozilla.Thunderbird net.thunderbird.Thunderbird": thunderbird,
}


def files(dest, dark, applications=APPLICATIONS):
    for names, draw in applications.items():
        for family in ("scalable", "compact"):
            icon = Icon(dark, family == "compact")
            draw(icon)
            svg = icon.render()
            for alias in names.split():
                yield dest / "apps" / family / (alias + ".svg"), svg
