"""Application-specific Beryllium artwork. All artwork is built from Qt SVG primitives."""

TILT = "matrix(1 -.13 0 1 0 6)"


def blend(i, name, start, middle, end, x=100, y=100):
    i.defs[name] = (
        f'    <linearGradient id="{name}" x1="0%" y1="0%" x2="{x}%" y2="{y}%">'
        f'<stop stop-color="{start}"/><stop offset=".5" stop-color="{middle}"/>'
        f'<stop offset="1" stop-color="{end}"/></linearGradient>'
    )
    return f"url(#{name})"


def edge(i):
    # Three overlapping blades keep the descending curl open to the background.
    crest = blend(i, "crest", "#23d2ff", "#03c8c0", "#00e550", 84, 39)
    wave = blend(i, "wave", "#0374c8", "#0782d9", "#0051b8", 34, 96)
    curl = blend(i, "curl", "#002355", "#09589a", "#064275", 100, 27)
    i.path("M49 37C31 42 37 63 55 70Q70 76 82 69Q85 68 83 72"
           "C65 97 25 96 14 67Q12 36 49 37Z", curl, i.border)
    i.path("M6 48C6 15 56 13 58 47C56 37 48 34 39 40"
           "C19 55 27 88 55 88C28 93 6 73 6 48Z", wave)
    i.path("M6 48C7 20 31 5 49 5C73 5 91 23 90 43"
           "C89 60 70 66 57 59Q53 57 56 54C65 21 13 14 6 48Z", crest)
    i.glint("M11 31C24 0 66 -1 83 25M9 49Q8 62 22 75")
    i.line("M43 38Q55 34 58 46Q56 37 43 38", "#005ba4", 1.4)


def chatgpt(i):
    # Each lobe closes against the next one after a 60-degree rotation.
    green = blend(i, "teal", "#36d9ad", "#0ea784", "#056752", 27, 100)
    i.rect(7, 6, 82, 82, 22, green, "#076e5a")
    i.glint("M10 41V28Q10 9 29 9H66Q79 9 84 19")
    with i.group("translate(48 47) scale(.352)"):
        for n in range(6):
            with i.group(f"rotate({n*60})"):
                i.line("M25 -74C0 -105 -52 -88 -52 -47V0L0 30", "#ffffff", 14 if i.compact else 12)


def vivaldi(i):
    red = blend(i, "candy", "#ff6559", "#f2383e", "#c5152c", 30, 95)
    i.rect(6, 5, 84, 84, 21, red, "#bd1b2c")
    i.glint("M9 38V28Q9 8 28 8H69Q78 8 84 17")
    if not i.compact:
        i.path("M25 69L45 88H68Q89 88 89 68V42L71 24Z", "#a40828", "", 0, .35)
    i.dot(48, 47, 32, "page")
    i.path("M28 40C24 33 34 27 38 34L46 48C51 57 64 51 59 40"
           "C55 32 65 27 69 34Q71 37 69 40L53 68Q48 74 43 68Z", red)


def opera(i):
    outer = blend(i, "outer", "#ff4946", "#f70038", "#9d0027", 25, 100)
    inner = blend(i, "inner", "#76001a", "#e3011a", "#ff544f", 4, 95)
    i.path("M48 5A42 42 0 1 0 48 89A42 42 0 1 0 48 5Z"
           "M48 15C75 15 75 79 48 79C21 79 21 15 48 15Z", outer, "#b71330", 1)
    i.path("M44 16C61 2 89 17 89 47C89 76 63 90 44 78"
           "C75 84 76 10 44 16Z", inner)
    i.glint("M10 35C15 16 36 1 60 10M32 64Q37 83 52 81")


def brave(i):
    orange = blend(i, "ember", "#ff9c0c", "#ff5112", "#ee251b", 85, 22)
    outline = ("M13 29L10 23L17 16Q20 13 27 15L35 6H61L69 15Q75 13 79 16L86 23L83 29"
               "L86 36L76 72Q75 76 71 78L48 91L25 78Q21 76 20 72L10 36Z")
    i.path(outline, orange, "#c7470e")
    i.glint("M15 28L13 23L20 17L28 18L36 8H58M13 37L21 66")
    i.path("M48 19L57 21L66 20L76 33Q79 36 75 40L66 50Q70 58 64 62"
           "C62 66 48 56 49 54L59 47Q60 46 56 40Q54 36 68 30Q57 28 52 31L54 44"
           "Q48 47 42 44L44 31Q39 28 28 30Q42 36 40 40Q36 46 37 47L47 54"
           "C48 56 34 66 32 62Q26 58 30 50L21 40Q17 36 20 33L30 20L39 21Z"
           "M48 61L60 66L48 76L36 66Z", "#fffef8")
    if not i.compact:
        i.path("M48 61V76L60 66Z", "#ffdbba")


def obsidian(i):
    gem = blend(i, "crystal", "#c694ff", "#8d59ee", "#5121a8")
    flash = blend(i, "flash", "#b992ff", "#d0b8ff", "#f0e2ff")
    i.path("M43 8Q50 2 55 9L70 29Q71 48 81 57Q83 60 78 65Q70 72 69 83"
           "Q68 92 59 89Q48 85 33 85L15 69Q12 66 16 60L24 40L27 24Z", gem, "#5724a5")
    i.path("M24 40L27 24L43 8Q51 2 54 9Q57 15 50 26Q44 39 51 55L36 57Z", flash)
    i.path("M24 40Q46 51 33 85L15 69Q12 66 16 60Z", "indigo")
    i.path("M38 57Q61 50 73 72Q70 77 69 83Q68 92 59 89Q48 85 33 85Q40 70 38 57Z",
           blend(i, "facet", "#35197b", "#5626af", "#9666e9"))
    i.glint("M29 25L45 10M25 41Q35 47 38 57Q59 50 72 71M53 14Q52 19 48 27Q44 38 50 52")


def github(i):
    i.dot(48, 47, 42, "navy", i.rim)
    i.path("M31 72Q24 75 19 65Q16 60 13 61Q18 57 24 64Q28 69 34 65L39 74Z", "#e5eefe")
    i.path("M24 21Q30 20 38 25Q48 22 58 25Q66 20 72 21Q75 27 72 34"
           "C84 49 74 63 60 64Q64 68 64 78V85Q49 91 32 85V78Q32 69 36 64C22 63 12 49 24 34Q21 27 24 21Z",
           "page")
    i.glint("M11 34A40 40 0 0 1 77 20")


def gitkraken(i):
    i.dot(48, 47, 42, "navy", i.rim)
    mint = "#39d7bd"
    i.path("M48 15C42 15 24 35 33 40L36 50Q48 67 60 50L63 40C72 35 54 15 48 15Z", "mint")
    i.dot(39, 50, 3.8, "#142638")
    i.dot(57, 50, 3.8, "#142638")
    for direction in (1, -1):
        with i.group(f"translate({48-48*direction} 0) scale({direction} 1)"):
            i.line("M41 56V68C19 63 13 35 34 19M46 57V76C20 75 8 50 16 32", mint, 3.8 if i.compact else 3.2)
    i.glint("M11 34A40 40 0 0 1 77 20")


def docker(i):
    for x, rows in ((10, 1), (22, 2), (34, 2), (46, 3), (58, 1)):
        for y in range(rows):
            i.rect(x, 36 - 10*y, 10.5, 8.5, 1, "blue", i.blue, .7)
    i.path("M5 47H60Q70 47 72 44Q67 37 72 28Q79 30 82 39Q88 37 93 40Q92 47 81 50"
           "C73 80 46 87 28 81Q8 76 5 47Z", "blue", i.blue)
    i.path("M13 67Q25 72 38 64Q45 74 62 75Q34 92 13 67Z", "aqua")
    i.dot(24, 57, 3, "#e1fbff")
    i.glint("M8 53L8 49H58M73 33Q72 37 74 41")


def dbeaver(i):
    i.dot(48, 47, 42, "#e5ddd0", "#4d3832")
    i.path("M13 70L19 54Q8 30 25 38Q46 12 70 22Q79 24 80 42L88 49A40 40 0 0 1 31 85Z", "#362a29")
    i.path("M16 71L23 61L61 29Q79 21 83 38Q86 46 77 58L70 57L63 51Q68 69 52 80L40 87Q24 84 16 71Z",
           blend(i, "fur", "#ad9177", "#9d806d", "#715342"))
    i.path("M17 72L24 61Q19 37 51 22Q62 17 72 25Q55 24 45 38Q23 58 38 66L25 64L20 75Z", "page")
    i.path("M41 35Q36 23 53 30ZM60 32Q61 26 76 27Q79 29 73 39Q68 42 60 32Z"
           "M42 54Q70 74 76 49Q76 63 85 51Q80 82 51 88H41Q52 74 42 54Z", "#372a27")
    i.path("M62 65L72 63L69 72H63Z", "#fffdf9")
    i.glint("M11 35A40 40 0 0 1 70 14")


def postman(i):
    i.dot(48, 47, 42, "orange", "#b44118")
    i.glint("M11 34A40 40 0 0 1 77 20")
    i.path("M19 76L22 67L27 68L51 39L59 46L32 69L32 74L25 72Z"
           "M34 53L54 28L66 25L55 36L40 52Z"
           "M43 58L60 43L68 32L64 47L44 61Z", "page", "#ab4c25", .9)
    i.path("M37 59L55 33L67 29L59 43Z", "#ffffff", "#ad3a13", 1.4)
    i.dot(68, 26, 9.5, "page", "#ad3a13", 1.2)
    i.path("M74 20L68 26L74 32Q81 26 74 20Z", "amber", "#b94923", 1)
    if not i.compact:
        i.line("M64 26L69 21M62 36L58 41", "#f57729", 1.5)


def insomnia(i):
    i.dot(48, 47, 42, "page", i.rim)
    i.path("M24 28C34 41 56 24 42 13A35 35 0 1 1 15 37Q19 40 24 28Z",
           blend(i, "violet", "#9477ef", "#5c4bc7", "#43339b"))
    i.dot(29, 29, 16, "#fcfdff")
    i.glint("M45 15Q71 13 80 38")


def slack(i):
    i.rect(7, 6, 82, 82, 20, "page", i.rim)
    # Rotationally symmetric speech balloons with independent colour channels.
    for n, fill in enumerate(("aqua", "mint", "sun", "red")):
        with i.group(f"rotate({n*90} 48 47)"):
            i.rect(14, 30, 32, 14, 7, fill)
            i.path("M46 26H39A7 7 0 1 1 46 19Z", fill)


def discord(i):
    i.rect(7, 6, 82, 82, 22, "indigo", "#334bb8")
    i.glint("M10 41V28Q10 9 29 9H66Q79 9 84 19")
    i.path("M15 61Q15 40 26 27Q32 24 39 23L41 28Q48 27 55 28L57 23"
           "Q64 24 70 27Q81 40 81 61Q75 67 65 71L60 65Q65 63 68 60L65 59"
           "Q48 67 31 59L28 60Q31 63 36 65L31 71Q21 67 15 61Z", "page")
    for x in (37, 59):
        i.shape("ellipse", f'cx="{x}" cy="48" rx="5.6" ry="7"', "#4958ce")


def zoom(i):
    i.dot(48, 47, 42, "blue", i.blue)
    i.dot(48, 47, 38, "none", "#c5eaff", 1.5)
    i.path("M19 32H49Q58 32 58 41V64H29Q19 64 19 54Z"
           "M62 40L75 31Q77 29 77 32V64L62 54Z", "page")
    i.glint("M10 32Q25 1 60 10")


def teams(i):
    i.dot(73, 24, 10, "indigo", "#4349a7")
    i.dot(49, 18, 13, "indigo", "#4852a7")
    i.path("M65 39H87Q91 39 91 44V60Q90 79 72 77Q60 76 60 63Z", "indigo", "#4547a6")
    i.path("M27 37H70V64Q70 86 49 86Q27 86 27 65Z",
           blend(i, "iris", "#b5baff", "#818af6", "#6364c6"), "#4349a7")
    i.rect(6, 30, 45, 45, 6, "indigo", "#393790")
    i.line("M17 42H40M28 42V64", "#fff", 6)
    i.glint("M9 49V37Q9 33 14 33H44M40 16Q42 8 51 9")


def whatsapp(i):
    i.path("M25 79L6 87L12 67A40 40 0 1 1 25 79Z", "green", i.rim, 1)
    i.path("M26 78L8 85L14 67A38.5 38.5 0 1 1 26 78Z", "none", "#f2fff8", 5)
    i.path("M28 28Q31 24 36 26L43 39L37 45Q42 55 54 59L60 52L72 58"
           "Q74 66 66 69C50 76 19 46 25 32Z", "#ffffff")
    i.glint("M24 21Q45 0 71 20")


def signal(i):
    i.dot(48, 47, 42, "blue", i.blue)
    i.glint("M11 34A40 40 0 0 1 77 20")
    i.path("M36 67L24 71L27 58A24 24 0 1 1 36 67Z", "#ffffff")
    i.shape("path", 'd="M36 75L16 79L20 59A31 31 0 1 1 36 75Z" stroke-dasharray="7 5"',
            "none", "#fbffff", 3 if i.compact else 2.4)


def office(i, kind):
    material, ink = {
        "writer": ("blue", "#087acb"), "calc": ("green", "#078055"),
        "impress": ("orange", "#d95617"), "base": ("purple", "#822abf"),
        "draw": ("sun", "#af7800"), "math": ("steel", "#494c61"),
        "main": ("navy", "#263846"),
    }[kind]
    with i.group(TILT):
        i.path("M19 8H50L80 38V82Q80 87 75 87H19Q14 87 14 82V13Q14 8 19 8Z",
               material, i.border)
        i.path("M59 8H75Q80 8 80 13V29Z", material, ink)
        i.path("M21 16H47L73 42V79H21Z", "page", ink, .8)
        i.glint("M17 73V14Q17 11 22 11H47")
        if kind == "writer":
            i.line("M30 30H52M30 40H62M30 50H40M30 60H40M30 70H63", ink, 4)
            i.rect(46, 47, 20, 17, 1, material)
            i.path("M47 61L54 52L60 58L64 55V62Z", "#ffffff")
        elif kind == "calc":
            i.rect(28, 37, 38, 34, 1, "none", ink, 3.5)
            i.rect(28, 37, 38, 9, 1, material)
            i.line("M41 45V70M54 45V70M29 58H64", ink, 3.4)
        elif kind == "impress":
            i.line("M46 60V69M37 70H55", ink, 4)
            i.rect(29, 36, 36, 24, 1, "none", ink, 4)
            i.line("M37 53L45 44L51 50L58 43", ink, 3.5)
        elif kind == "base":
            i.path("M30 39C30 30 63 30 63 39V63C63 73 30 73 30 63Z", material, ink, 2)
            i.line("M32 40Q47 47 61 40M32 49Q47 56 61 49M32 58Q47 65 61 58", "#ffffff", 3)
        elif kind == "draw":
            i.dot(40, 43, 12, material, ink, 2)
            i.rect(45, 50, 20, 20, 1, "page", ink, 3)
            i.path("M27 69L38 53L51 69Z", material, ink, 2)
        elif kind == "math":
            i.line("M30 47H43M36.5 40V54M51 47H63M30 59L42 71M42 59L30 71M51 65H63", ink, 4)
            i.dot(57, 59, 2, ink)
            i.dot(57, 71, 2, ink)


def openoffice(i, kind):
    # Keep the round silhouette and gull distinct from LibreOffice's pages
    # when both suites are pinned to a panel. Simplify the marks below 25 px.
    material = {
        "main": "ocean", "writer": "blue", "calc": "mint", "impress": "orange",
        "base": "purple", "draw": "sun", "math": "navy",
    }[kind]
    i.dot(48, 47, 42, material, i.rim)
    i.glint("M11 33A40 40 0 0 1 77 20")
    gull = "M0 0Q15-9 29 1Q39-13 62-8Q41-7 30 10Q18-2 0 0Z"
    if kind == "main":
        with i.group("translate(36 32) scale(.66)"):
            i.path(gull, "#e1fbff")
        with i.group("translate(13 56) scale(1.09 1.28)"):
            i.path(gull, "#ffffff")
        return
    with i.group("translate(18 27) scale(.96)"):
        i.path(gull, "#ffffff")
    ink = "#694100" if kind == "draw" else "#ffffff"
    width = 6 if i.compact else 4.5
    if kind == "writer":
        i.line("M28 46H68M28 57H68M28 68H54", ink, width)
    elif kind == "calc":
        i.rect(28, 44, 40, 26, 2, "none", ink, width)
        i.line("M29 56H67M44 45V69", ink, width-1)
    elif kind == "impress":
        i.rect(27, 43, 42, 23, 2, ink)
        i.path("M43 47L56 54.5L43 62Z", "#d6510b")
        i.line("M48 66V73M40 73H56", ink, width-1)
    elif kind == "base":
        i.path("M30 48C30 39 66 39 66 48S30 57 30 48Z"
               "M30 54Q48 62 66 54V60Q48 68 30 60Z"
               "M30 64Q48 72 66 64V70Q48 78 30 70Z", ink)
    elif kind == "draw":
        i.dot(42, 55, 13, "#ffffff", ink, 3.5)
        i.rect(46, 53, 21, 18, 1, ink)
    elif kind == "math":
        i.line("M26 56H32L39 71L48 44H70", ink, width)
        i.line("M53 55L65 67M65 55L53 67", ink, width-1)


def youtube(i):
    i.rect(4, 17, 88, 61, 17, "red", "#af0820")
    i.path("M39 31L67 47L39 64Z", "#ffffff")
    i.glint("M7 43V35Q7 20 24 20H71")


def drive(i):
    i.path("M34 9H61L90 59L77 82H20L6 59Z", "blue", i.border)
    i.path("M34 9H61L20 82L6 59Z", "mint")
    i.path("M34 9H61L90 59H62Z", "sun")
    i.path("M34 9H61L48 33Z", "#148242")
    i.path("M6 59H33L20 82Z", "#0c578f")
    i.path("M62 59H90L77 82Z", "red")
    i.path("M34 59L48 34L62 59Z", "page")
    i.glint("M10 58L35 11H60")


def gmail(i):
    with i.group(TILT):
        i.rect(6, 18, 84, 61, 7, "page", i.border)
        i.path("M6 29L22 40V79H12Q6 79 6 73Z", "blue")
        i.path("M74 40L90 29V73Q90 79 84 79H74Z", "green")
        i.path("M6 36V26Q7 13 20 20L48 41L76 20Q89 13 90 26V36L48 66Z", "red")
        i.path("M6 36V26Q7 13 20 20L22 22V47Z", "#c62c26")
        i.path("M74 22L76 20Q89 13 90 26V36L74 47Z", "sun")
        i.glint("M24 26L48 44L71 27")


def meet(i):
    i.rect(5, 16, 63, 63, 8, "blue", i.border)
    i.path("M5 32L21 16H43V32Z", "sun")
    i.path("M43 16H60Q68 16 68 24V42L52 54V32H43Z", "red")
    i.path("M5 63H52V43L84 21Q91 16 91 25V72Q91 79 84 74L68 62V72Q68 79 60 79H16Z",
           "green")
    i.path("M52 43L68 32V62L52 52Z", "#0d773b")
    i.rect(21, 32, 31, 31, 2, "page")
    i.glint("M10 44V34L23 21")


def nextcloud(i):
    i.rect(6, 9, 84, 76, 19, "blue", i.blue)
    i.glint("M9 45V30Q9 12 27 12H67")
    i.line("M27 47H31M65 47H69", "#ffffff", 6)
    for x, radius in ((20, 8), (48, 16), (76, 8)):
        i.dot(x, 47, radius, "none", "#ffffff", 6)


# The first name is suited to manually assigned launchers. Multiple aliases cover
# native packages, reverse-DNS desktop ids and common web app launchers.
APPLICATIONS = {
    "microsoft-edge microsoft-edge-stable microsoft-edge-beta microsoft-edge-dev msedge com.microsoft.Edge com.microsoft.EdgeDev": edge,
    "chatgpt ChatGPT chatgpt-desktop chatgpt.com chat.openai.com openai com.openai.ChatGPT io.github.lencx.ChatGPT": chatgpt,
    "vivaldi vivaldi-stable vivaldi-snapshot com.vivaldi.Vivaldi": vivaldi,
    "opera opera-stable opera-beta opera-developer com.opera.Opera": opera,
    "brave-browser brave brave-browser-beta brave-browser-nightly com.brave.Browser": brave,
    "obsidian Obsidian md.obsidian.Obsidian": obsidian,
    "github-desktop github-desktop-linux io.github.shiftey.Desktop": github,
    "gitkraken gitkraken-desktop com.axosoft.GitKraken": gitkraken,
    "docker-desktop docker docker-desktop-icon com.docker.DockerDesktop": docker,
    "dbeaver dbeaver-ce io.dbeaver.DBeaverCommunity": dbeaver,
    "postman Postman com.getpostman.Postman": postman,
    "insomnia rest.insomnia.Insomnia": insomnia,
    "slack slack-desktop com.slack.Slack": slack,
    "discord Discord discord-canary discord-ptb com.discordapp.Discord": discord,
    "zoom Zoom ZoomLauncher us.zoom.Zoom": zoom,
    "teams ms-teams microsoft-teams teams-for-linux com.github.IsmaelMartinez.teams_for_linux": teams,
    "whatsapp whatsapp-desktop whatsdesk web.whatsapp.com io.github.mimbrero.WhatsAppDesktop": whatsapp,
    "signal-desktop signal org.signal.Signal": signal,
    "libreoffice-writer org.libreoffice.LibreOffice.writer": lambda i: office(i, "writer"),
    "libreoffice-calc org.libreoffice.LibreOffice.calc": lambda i: office(i, "calc"),
    "libreoffice-impress org.libreoffice.LibreOffice.impress": lambda i: office(i, "impress"),
    "libreoffice-base org.libreoffice.LibreOffice.base": lambda i: office(i, "base"),
    "libreoffice-draw org.libreoffice.LibreOffice.draw": lambda i: office(i, "draw"),
    "libreoffice-math org.libreoffice.LibreOffice.math": lambda i: office(i, "math"),
    "libreoffice-startcenter libreoffice-main libreoffice org.libreoffice.LibreOffice org.libreoffice.LibreOffice.startcenter": lambda i: office(i, "main"),
    "openoffice4-writer openoffice-writer": lambda i: openoffice(i, "writer"),
    "openoffice4-calc openoffice-calc": lambda i: openoffice(i, "calc"),
    "openoffice4-impress openoffice-impress": lambda i: openoffice(i, "impress"),
    "openoffice4-base openoffice-base": lambda i: openoffice(i, "base"),
    "openoffice4-draw openoffice-draw": lambda i: openoffice(i, "draw"),
    "openoffice4-math openoffice-math": lambda i: openoffice(i, "math"),
    "openoffice4-startcenter openoffice-startcenter openoffice4-main openoffice-main openoffice4 openoffice": lambda i: openoffice(i, "main"),
    "youtube youtube.com www.youtube.com": youtube,
    "google-drive googledrive drive.google.com": drive,
    "gmail google-mail mail.google.com": gmail,
    "google-meet meet.google.com": meet,
    "nextcloud Nextcloud nextcloud-client com.nextcloud.desktopclient.nextcloud": nextcloud,
}
