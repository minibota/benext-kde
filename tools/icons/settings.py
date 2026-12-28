"""Beryllium System Settings categories and control modules.

The first name of each entry is the Icon value used by a Plasma 6 desktop
entry. Draw at 96 units with broad silhouettes at the 16–24 px tier.
"""
from functools import partial

TILT = "matrix(1 -.11 0 1 0 5)"
INK = "#14365b"
WHITE = "#ffffff"
GOLD = "#a85d03"


def panel(i, body="blue", title="sun", x=8, y=15, w=80, h=66):
    i.rect(x, y, w, h, 7, body, i.rim)
    i.rect(x + 1, y + 1, w - 2, 15, 5, title)
    i.glint(f"M{x+4} {y+11}v-3q0 -4 5 -4h{w-18}")
    i.dot(x + 10, y + 9, 3.8, INK)
    if not i.compact:
        i.rect(x + w - 15, y + 5, 8, 8, 1, "none", INK, 2)


def monitor(i, display="ocean"):
    i.path("M38 61H58L60 75L72 78V83H24V78L36 75Z", "steel", i.rim)
    i.rect(5, 11, 86, 58, 7, "navy", i.rim)
    i.rect(11, 17, 74, 46, 3, display)
    i.glint("M13 57V21Q13 19 18 19H80")


def brush(i):
    i.path("M44 60L77 14Q86 3 92 11Q96 17 86 26L56 69Z", "amber", GOLD)
    i.path("M47 52L61 65L51 75L35 60Z", "steel", INK)
    i.path("M36 58Q22 57 21 73Q20 81 10 84Q39 92 51 73Z", "navy", i.rim)
    i.path("M21 73Q20 81 10 84Q32 91 45 80Q36 82 32 72Z", "red")
    i.glint("M54 49L81 14")


def theme(i):
    with i.group(TILT):
        panel(i, "ocean", x=6, y=15, w=74, h=58)
        i.path("M10 61L29 37L43 51L55 41L74 66H10Z", "#64e8dc")
    brush(i)


def colors(i):
    i.path("M11 68C-9 29 33 -5 69 12C89 22 96 53 73 57Q59 58 61 71C65 95 25 94 11 68Z",
           "page", i.rim)
    i.glint("M10 39Q22 4 58 12")
    for x, y, color in [(23, 55, "red"), (33, 30, "sun"), (61, 31, "mint"), (39, 72, "blue")]:
        i.dot(x, y, 10, color, INK, 1)
    i.dot(48, 52, 5, INK)


def fonts(i, add=False):
    with i.group(TILT):
        i.rect(12, 9, 69, 76, 8, "page", i.rim)
        i.line("M25 67L45 25H49L67 67M32 54H60", INK, 10 if i.compact else 8)
        if not i.compact:
            i.line("M21 68H34M59 68H72", INK, 5)
    if add:
        i.dot(72, 69, 21, "mint", INK)
        i.line("M72 58V80M61 69H83", WHITE, 7)


def icons(i):
    with i.group(TILT):
        i.rect(10, 11, 33, 33, 8, "blue", i.blue)
        i.dot(68, 28, 17, "red", "#a12f4c")
        i.path("M27 48L46 81H7Z", "sun", GOLD)
        i.path("M68 46L88 65L68 85L48 65Z", "mint", "#106a57")
        i.glint("M14 31V21Q14 15 20 15H35M56 23Q63 10 77 19M55 64L68 51")


def cursor(i):
    i.path("M20 17L80 49L54 56L69 80L54 88L41 61L20 78Z", "page", INK, 4)
    i.path("M25 67V26L67 47L48 52L61 78L56 80L42 54Z", "navy")
    i.line("M11 38L5 46M41 16L48 7M12 12L6 7", "#ffae0a", 7)


def wallpaper(i):
    with i.group(TILT):
        i.rect(6, 14, 84, 68, 8, "page", i.rim)
        i.rect(12, 20, 72, 56, 4, "aqua")
        i.dot(64, 34, 10, "sun")
        i.path("M12 62L34 34L56 61L68 48L84 65V76H12Z", "mint", INK, 1)
        i.path("M12 72L35 55L50 63L69 60L84 75H12Z", "green")
        i.glint("M13 44V24Q13 21 17 21H79")


def plasma(i):
    with i.group(TILT):
        i.rect(7, 14, 82, 67, 8, "ocean", i.blue)
        i.glint("M10 49V23Q10 17 17 17H80")
        i.rect(8, 60, 80, 20, 5, "navy")
        i.rect(13, 65, 20, 10, 2, "sun")
        i.line("M40 70H53M74 70H79", WHITE, 5)
        i.line("M39 26L52 37L39 49", WHITE, 7)
        i.dot(62, 46, 5, WHITE)


def style(i):
    with i.group(TILT):
        panel(i, "page")
        i.line("M19 46H75", INK, 6)
        i.dot(40, 46, 9, "blue", INK, 2)
        i.rect(18, 60, 26, 13, 4, "mint", INK, 1)
        i.rect(51, 60, 26, 13, 4, "steel", INK, 1)


def decorations(i):
    with i.group(TILT):
        i.rect(7, 14, 55, 24, 4, "sun", GOLD)
        i.line("M14 21L23 30M23 21L14 30", INK, 4)
        i.rect(46, 21, 9, 9, 1, "none", INK, 3)
        i.rect(7, 38, 82, 44, 4, "page", i.rim)
        i.rect(13, 44, 70, 32, 2, "blue")
        i.glint("M15 66V47H78")


def splash(i):
    with i.group(TILT):
        i.rect(6, 13, 84, 70, 8, "navy", i.rim)
        i.glint("M9 49V22Q9 16 15 16H79")
        i.path("M29 27H43L49 32H68V42H29ZM29 46H43L49 51H68V60H29Z", "sun")
        i.line("M21 70H74", "#7083a4", 5)
        i.line("M21 70H51", "#57dbff", 5)


def wallpaper_screen(i):
    monitor(i)
    i.path("M11 45L33 24L57 43L85 26V63H11Z", "#0abcc9")
    i.path("M11 61L43 41L65 48L85 36V63H11Z", "blue")
    i.rect(11, 53, 74, 10, 2, "navy")
    i.rect(12, 53, 21, 10, 2, "sun")


def display(i, scale=False):
    monitor(i, "blue")
    if scale:
        i.line("M25 40V29H37M59 29H71V40M25 44V53H37M59 53H71V44", WHITE, 6)
    else:
        i.path("M12 59L46 25L54 55L85 32V62H12Z", "ocean")
        i.glint("M12 61L46 25L54 55L85 32")


def night(i):
    i.path("M61 7A41 41 0 1 0 89 65Q51 72 46 41Q43 20 61 7Z", "sun", GOLD)
    i.path("M74 11Q76 29 92 32Q76 35 74 52Q70 35 55 32Q70 29 74 11Z", "aqua", i.blue)
    i.glint("M13 44Q17 18 44 12")


def mouse(i):
    with i.group("rotate(25 48 48)"):
        i.rect(19, 6, 58, 83, 28, "page", i.rim)
        i.path("M19 45V33Q19 7 47 7V45Z", "blue", INK)
        i.line("M20 45H76", INK, 3)
        i.rect(42, 16, 11, 22, 5, "navy", i.rim)
        i.glint("M25 34Q25 16 40 13M24 51Q24 78 43 82")


def touchpad(i):
    with i.group(TILT):
        i.rect(7, 12, 82, 72, 9, "steel", i.rim)
        i.rect(12, 17, 72, 44, 6, "page")
        i.line("M11 63H85M47 63V83", INK, 4)
        i.line("M26 40H69M56 28L69 40L56 52", "#1266c5", 7)


def touch(i):
    i.rect(6, 9, 84, 60, 7, "navy", i.rim)
    i.rect(12, 15, 72, 48, 3, "ocean")
    i.dot(40, 34, 14, "none", WHITE, 5)
    i.path("M34 69V34C34 26 46 26 46 34V51L69 56Q79 59 76 72L71 88H36L18 68Q13 58 24 59Z",
           "page", INK, 3)
    i.glint("M38 60V36")


def tablet(i):
    with i.group(TILT):
        i.rect(5, 17, 86, 64, 8, "navy", i.rim)
        i.rect(19, 23, 66, 52, 3, "steel")
        i.line("M12 30V39M12 50V59", WHITE, 4)
        i.line("M29 62Q30 35 48 42Q61 49 34 62", "#085ac2", 4)
    i.path("M41 59L46 42L76 9Q82 2 89 10Q95 16 88 23L58 55Z", "sun", INK, 2)
    i.path("M41 59L46 42L58 55Z", INK)


def keyboard(i, virtual=False):
    with i.group(TILT):
        i.rect(4, 20, 88, 55, 8, "blue" if virtual else "navy", i.rim)
        w = 12 if i.compact else 9
        for y in [28, 43]:
            for x in range(10, 82, 19 if i.compact else 13):
                i.rect(x, y, w, 9, 2, "page")
        i.rect(25, 58, 46, 9, 3, "sun")
    if virtual:
        i.dot(73, 68, 18, "mint", INK)
        i.line("M65 70L73 62L81 70M73 63V77", WHITE, 5)


def keys(i):
    with i.group(TILT):
        i.rect(9, 13, 78, 71, 13, "steel", i.rim)
        i.rect(14, 15, 68, 60, 10, "navy", i.rim)
        i.line("M35 32H60V56H36V32C36 17 17 19 24 30Q25 32 35 32"
               "M60 32C78 32 74 13 63 21Q60 23 60 32M60 56C60 74 80 67 72 58Q70 56 60 56"
               "M36 56C19 56 20 73 32 67Q36 65 36 56", WHITE, 6)


def controller(i):
    i.path("M30 22H66Q79 22 84 39L92 70Q90 87 76 80L61 63H35L20 80Q6 87 4 70L12 39Q17 22 30 22Z",
           "navy", i.rim)
    i.line("M18 45H39M29 34V56", WHITE, 7)
    i.dot(61, 49, 6, "sun")
    i.dot(73, 37, 6, "red")
    i.glint("M16 37Q19 25 30 25H66Q76 25 79 34")


def media(i):
    with i.group(TILT):
        i.rect(6, 14, 84, 68, 8, "navy", i.rim)
        i.rect(11, 19, 74, 58, 4, "purple")
        i.path("M37 29L68 48L37 67Z", WHITE, WHITE, 4)
        i.glint("M13 44V23H81")


def sound(i):
    i.path("M5 35H20L44 14V82L20 61H5Z", "navy", i.rim)
    i.path("M20 35L44 14V82L20 61Z", "blue", i.blue)
    i.line("M58 31Q74 48 58 65M72 18Q102 48 72 78", i.blue if not i.compact else "#258dff", 8)
    i.glint("M24 54V38L41 22")


def music(i):
    i.path("M31 70V20L81 8V61C81 79 52 85 51 69Q51 56 70 56V31L42 38V72"
           "C42 90 12 95 11 80Q10 67 31 66Z", "purple", i.rim)
    i.glint("M36 58V23L76 13")


def disk(i, smart=False):
    with i.group(TILT):
        i.rect(8, 14, 80, 68, 8, "navy", i.rim)
        i.rect(9, 14, 78, 51, 8, "steel", i.rim)
        i.dot(46, 39, 20, "page", INK)
        i.dot(46, 39, 7, "navy")
        i.line("M53 42L74 28", INK, 5)
        i.line("M18 73H36", WHITE, 3)
        i.dot(76, 73, 4, "#6cf093")
    if smart:
        i.dot(70, 67, 22, "mint", INK)
        i.line("M58 68L66 75L81 59", WHITE, 6)


def usb(i):
    with i.group("rotate(35 48 48)"):
        i.rect(31, 5, 34, 29, 2, "steel", i.rim)
        i.line("M41 14V19M55 14V19", INK, 6)
        i.rect(23, 28, 50, 59, 12, "blue", i.blue)
        i.line("M48 72V40M48 63L36 54V49M48 58L60 49", WHITE, 5)
        i.dot(48, 71, 5, WHITE)
        i.glint("M27 67V42Q27 31 37 31H61")


def printer(i):
    with i.group(TILT):
        i.rect(19, 9, 58, 42, 4, "page", i.rim)
        i.line("M28 22H64", INK, 4)
        i.rect(5, 32, 86, 39, 9, "navy", i.rim)
        i.rect(6, 32, 84, 19, 6, "steel", i.rim)
        i.dot(76, 41, 5, "mint", INK)
        i.path("M20 57H76L81 85H15Z", "page", i.rim)
        i.line("M29 70H63", "#1476dd", 5)


def phone(i):
    monitor(i)
    i.line("M25 29L37 40L25 51M43 32L52 40L43 48", WHITE, 5)
    i.rect(57, 34, 33, 55, 6, "navy", i.rim)
    i.rect(61, 40, 25, 38, 2, "mint")
    i.dot(73, 84, 2, WHITE)


def bluetooth(i):
    i.dot(48, 47, 42, "blue", i.blue)
    i.line("M27 28L67 65L45 78V17L67 31L27 66", WHITE, 8)
    i.glint("M12 33Q26 2 59 10")


def wifi(i):
    for line, color in [("M9 34Q48 1 87 34", "#1a7be4"), ("M22 49Q48 27 74 49", "#1888ef"),
                        ("M34 63Q48 51 62 63", "#1f9ce9")]:
        i.line(line, color, 12)
    i.dot(48, 78, 7, "sun", GOLD)


def globe(i):
    i.dot(48, 47, 41, "ocean", i.blue)
    i.line("M8 47H88M48 8C22 23 22 71 48 86C74 71 74 23 48 8", WHITE, 5)
    if not i.compact:
        i.line("M17 24Q48 35 79 24M17 70Q48 59 79 70", WHITE, 3)
    i.glint("M11 33Q22 6 55 9")


def proxy(i):
    i.line("M20 64V30H74V64M48 31V72", "#367cd2", 7)
    i.rect(29, 7, 38, 29, 7, "blue", i.blue)
    for x, color in [(7, "mint"), (36, "amber"), (65, "purple")]:
        i.rect(x, 58, 24, 25, 5, color, i.rim)


def clock(i):
    i.dot(48, 47, 42, "blue", i.blue)
    i.dot(48, 47, 34, "page", INK)
    i.line("M48 24V47L65 57", INK, 8)
    i.dot(48, 47, 5, "red")
    i.glint("M12 35Q24 4 57 9")


def locale(i):
    with i.group("translate(-1 0) scale(.86)"):
        globe(i)
    i.dot(68, 67, 23, "page", INK)
    i.line("M68 55V68L78 74", INK, 6)


def battery(i):
    with i.group(TILT):
        i.rect(73, 35, 18, 26, 4, "steel", i.rim)
        i.rect(5, 22, 75, 52, 8, "navy", i.rim)
        i.rect(11, 28, 51, 40, 4, "green")
        i.glint("M14 54V31H59")


def power(i):
    i.dot(48, 47, 40, "mint", i.rim)
    i.path("M56 13L23 52H43L37 82L73 41H53Z", "sun", INK, 3)
    i.glint("M14 35Q24 13 43 12")


def bell(i):
    i.dot(48, 76, 11, "amber", GOLD)
    i.path("M43 16Q48 5 53 16Q74 21 74 47Q73 61 85 67V74H11V67Q23 62 22 47Q22 21 43 16Z",
           "sun", GOLD)
    i.line("M21 68H75", "#b56108", 4)
    i.glint("M27 53Q25 23 45 21")


def update(i):
    i.dot(48, 47, 41, "mint", i.rim)
    i.line("M48 24V61M31 44L48 62L65 44M28 71H68", WHITE, 8)
    i.glint("M13 33Q26 3 61 11")


def flatpak(i):
    i.path("M10 26L48 6L86 26V67L48 88L10 67Z", "blue", INK)
    i.path("M10 26L48 6L86 26L48 47Z", "page", INK)
    i.path("M48 47L86 26V67L48 88Z", "indigo", INK)
    i.path("M28 26L48 16L68 26L48 37Z", "aqua", INK)


def shield(i):
    i.path("M48 6L84 19V41Q84 73 48 89Q12 73 12 41V19Z", "blue", i.blue)
    i.path("M48 12L78 23V41Q79 67 48 82Z", "ocean")
    i.line("M29 45L42 58L67 32", WHITE, 9)
    i.glint("M17 44V23L48 11L76 22")


def firewall(i):
    i.path("M39 59Q14 44 31 23L38 32Q53 19 45 5Q67 11 68 35L78 24Q87 44 68 60Z", "orange", GOLD)
    for y, sizes in [(45, (39, 39)), (66, (18, 38, 18))]:
        x = 7
        for width in sizes:
            i.rect(x, y, width, 18, 3, "red", INK)
            x += width + 4


def password(i):
    i.line("M26 48V31C26 1 70 1 70 31V48", i.rim, 14)
    i.line("M26 48V31C26 1 70 1 70 31V48", "#bdcde0", 8)
    i.rect(14, 36, 68, 49, 8, "sun", GOLD)
    i.dot(48, 55, 8, INK)
    i.line("M48 57V71", INK, 8)
    i.glint("M18 68V46Q18 40 24 40H74")


def profile(i, multiple=False):
    if multiple:
        with i.group("translate(35 -1) scale(.7)"):
            person(i, "mint")
        with i.group("translate(-6 12) scale(.86)"):
            person(i, "blue")
    else:
        person(i, "blue")


def person(i, color):
    i.path("M12 80V74C12 37 84 37 84 74V80Q48 91 12 80Z", color, i.rim)
    i.dot(48, 28, 21, "page", i.rim)
    i.glint("M18 76Q18 59 34 56M32 23Q35 11 48 11")


def login(i):
    with i.group(TILT):
        i.rect(6, 13, 84, 69, 8, "ocean", i.blue)
        i.dot(48, 31, 10, "page")
        i.path("M29 55C29 35 67 35 67 55Z", "page")
        i.rect(23, 61, 50, 13, 6, "navy")
        for x in (36, 48, 60):
            i.dot(x, 67, 3, WHITE)
        i.glint("M10 55V22Q10 17 17 17H80")


def accessibility(i):
    i.dot(48, 47, 42, "blue", i.blue)
    i.dot(48, 25, 8, WHITE)
    i.line("M22 36L48 41L74 36M48 42V53M34 71L48 53L62 71", WHITE, 8)
    i.glint("M11 35Q23 6 56 9")


def windows(i, actions=False):
    with i.group(TILT):
        panel(i, "steel", "blue", 6, 14, 63, 48)
        panel(i, "ocean", "sun", 26, 34, 64, 48)
    if actions:
        i.path("M53 41L91 65L74 67L82 81L71 88L62 70L53 79Z", WHITE, INK, 3)


def virtual(i):
    with i.group(TILT):
        for x, y, color in [(6, 15, "blue"), (51, 15, "mint"), (6, 50, "purple"), (51, 50, "navy")]:
            i.rect(x, y, 39, 30, 4, color, i.rim)
            i.glint(f"M{x+3} {y+19}v-16h32")


def switcher(i):
    with i.group(TILT):
        i.rect(4, 24, 88, 47, 5, "navy", i.rim)
        i.rect(8, 29, 80, 37, 3, "steel")
        panel(i, "blue", x=24, y=15, w=48, h=63)


def effects(i):
    i.path("M11 70L53 28L67 42L25 84Z", "navy", i.rim)
    i.path("M42 39L53 28L67 42L56 53Z", "page", i.rim)
    for x, y, size in [(75, 19, .9), (24, 21, .75), (73, 68, 1)]:
        with i.group(f"translate({x} {y}) scale({size})"):
            i.path("M0 -18Q2 -2 17 0Q2 2 0 18Q-2 2 -17 0Q-2 -2 0 -18Z", "sun", GOLD)


def activities(i):
    with i.group(TILT):
        i.rect(8, 13, 61, 58, 8, "blue", i.blue)
        i.rect(27, 24, 60, 58, 8, "mint", i.rim)
        i.line("M38 55H47L53 40L62 67L68 55H76", WHITE, 5)
        i.glint("M12 49V17H62M31 48V28H79")


def apps(i, default=False):
    with i.group(TILT):
        panel(i, "page")
        for x, color in [(15, "blue"), (39, "mint"), (63, "purple")]:
            i.rect(x, 39, 18, 19, 4, color, i.rim, 1)
            i.line(f"M{x+2} 68h13", INK, 5)
    if default:
        i.dot(70, 65, 23, "mint", INK)
        i.line("M58 65L67 74L82 56", WHITE, 6)


def services(i):
    with i.group(TILT):
        for y, x, color in [(11, 34, "blue"), (38, 64, "sun"), (65, 47, "mint")]:
            i.rect(7, y, 82, 20, 9, "navy", i.rim)
            i.line(f"M17 {y+10}H79", "#bed0e5", 4)
            i.dot(x, y+10, 12, color, i.rim)


def search(i):
    i.line("M59 60L83 84", i.rim, 17)
    i.line("M59 60L83 84", INK, 13)
    i.dot(39, 39, 32, "blue", i.blue)
    i.dot(39, 39, 23, "page", INK, 2)
    i.glint("M13 34Q18 7 47 12")


def search_in(i, document=False):
    with i.group(TILT):
        if document:
            i.path("M11 11H52L68 27V79H11Z", "page", i.rim)
            i.path("M52 11L68 27H52Z", "steel", i.rim)
            i.line("M22 30H43M22 45H40M22 60H33", INK, 5)
        else:
            panel(i, "steel", x=5, y=16, w=76, h=56)
            i.line("M16 43H36M16 55H28", INK, 5)
    with i.group("translate(35 31) scale(.64)"):
        search(i)


def runner(i):
    with i.group(TILT):
        i.rect(4, 22, 88, 52, 8, "navy", i.rim)
        i.line("M18 35L32 48L18 60", "#60e8ff", 8)
        i.line("M43 58H73", WHITE, 7)
        i.glint("M8 52V31Q8 26 15 26H84")


def shortcuts(i):
    with i.group("translate(1 1) scale(.81)"):
        globe(i)
    i.path("M62 36H84L70 56H89L52 90L59 66H42Z", "sun", INK, 3)


def spell(i):
    with i.group("translate(0 1) scale(.88)"):
        fonts(i)
    i.line("M43 65L59 80L88 46", INK, 15)
    i.line("M43 65L59 80L88 46", "#22c389", 10)


def xorg(i):
    i.dot(48, 47, 40, "amber", GOLD)
    i.path("M10 15H31L48 39L65 15H84L58 47L85 81H62L46 58L27 81H9L36 47Z", "navy", INK)
    i.glint("M17 18H29L47 43L68 18H78")


def info(i):
    i.dot(48, 47, 41, "blue", i.blue)
    i.dot(48, 26, 7, WHITE)
    i.line("M40 43H48V69M38 69H58", WHITE, 9)
    i.glint("M11 35Q23 6 56 9")


def feedback(i):
    with i.group(TILT):
        i.path("M19 11H77Q89 11 89 24V58Q89 71 77 71H45L22 87V71H19Q7 71 7 58V24Q7 11 19 11Z",
               "blue", i.blue)
        for x in (27, 48, 69):
            i.dot(x, 41, 6, WHITE)
        i.glint("M11 46V22Q11 15 19 15H76")


# Category and KCM identifiers are aliases for frontends using the service ID.
_ITEMS = (
    ("preferences-desktop-font settings-appearance-font kcm_fonts", "Tipos de letra", fonts),
    ("preferences-desktop-theme-global settings-appearance-themes settings-appearance kcm_lookandfeel",
     "Tema global", theme),
    ("preferences-desktop-default-applications settings-applications-defaults kcm_componentchooser",
     "Aplicaciones predeterminadas", partial(apps, default=True)),
    ("preferences-security settings-applications-permissions settings-security-privacy",
     "Seguridad y privacidad", shield),
    ("applications-all settings-applications", "Aplicaciones y ventanas", apps),
    ("preferences-desktop-display settings-hardware-display kcm_plymouth", "Pantalla y monitor", display),
    ("preferences-desktop-mouse settings-hardware-input-pointing-devices settings-hardware-input kcm_mouse",
     "Ratón y panel táctil", mouse),
    ("preferences-desktop-touchscreen settings-hardware-input-touchscreen kcm_touchscreen",
     "Pantalla táctil", touch),
    ("preferences-desktop-keyboard settings-hardware-keyboard kcm_keyboard", "Teclado", keyboard),
    ("preferences-desktop-multimedia settings-hardware-multimedia", "Multimedia", media),
    ("preferences-system-disks settings-hardware-removable-storage", "Discos y cámaras", disk),
    ("preferences-desktop-peripherals settings-hardware", "Dispositivos conectados", usb),
    ("preferences-system-network settings-network-networksettings kcm_networkmanagement",
     "Wi-Fi e internet", wifi),
    ("preferences-system-network-connection settings-network kcm_netpref", "Conexión de red", globe),
    ("preferences-desktop-user settings-personalization", "Personalización", profile),
    ("preferences-desktop-locale settings-regionalsettings kcm_qtquicksettings kcm_regionandlang",
     "Idioma y hora", locale),
    ("preferences-desktop-search settings-workspace-search", "Buscar", search),
    ("preferences-system-login settings-workspace-session kcm_sddm", "Inicio de sesión", login),
    ("preferences-system-windows settings-workspace-windowmanagement", "Gestión de ventanas", windows),
    ("preferences-desktop settings-workspace kcm_landingpage kcm_workspace",
     "Espacio de trabajo", wallpaper_screen),
    ("ktip kcm_about-distro", "Acerca de este sistema", info),
    ("preferences-desktop-accessibility kcm_access", "Accesibilidad", accessibility),
    ("preferences-desktop-activities kcm_activities", "Actividades", activities),
    ("preferences-desktop-baloo kcm_baloofile", "Búsqueda de archivos", partial(search_in, document=True)),
    ("preferences-system-bluetooth kcm_bluetooth", "Bluetooth", bluetooth),
    ("preferences-system-time kcm_clock kcm_recentFiles", "Fecha y hora", clock),
    ("preferences-desktop-color kcm_colors", "Colores", colors),
    ("preferences-desktop-cursors kcm_cursortheme", "Cursores", cursor),
    ("preferences-desktop-plasma-theme kcm_desktoptheme", "Estilo de Plasma", plasma),
    ("preferences-smart-status kcm_disks", "Estado del disco", partial(disk, smart=True)),
    ("battery kcm_energyinfo", "Energía", battery),
    ("preferences-desktop-feedback kcm_feedback", "Enviar comentarios", feedback),
    ("preferences-security-firewall kcm_firewall", "Cortafuegos", firewall),
    ("flatpak-discover kcm_flatpak", "Permisos de Flatpak", flatpak),
    ("preferences-desktop-font-installer kcm_fontinst", "Instalar tipografías", partial(fonts, add=True)),
    ("preferences-desktop-gaming kcm_gamecontroller", "Mando de juego", controller),
    ("preferences-desktop-icons kcm_icons", "Iconos", icons),
    ("preferences-kde-connect kcm_kdeconnect", "KDE Connect", phone),
    ("preferences-system-session-services kcm_kded", "Servicios en segundo plano", services),
    ("preferences-desktop-keyboard-shortcut kcm_keys", "Atajos de teclado", keys),
    ("krunner kcm_krunnersettings", "KRunner", runner),
    ("preferences-desktop-display-randr kcm_kscreen", "Configuración de pantalla", partial(display, scale=True)),
    ("preferences-desktop-effects kcm_kwin_effects", "Efectos del escritorio", effects),
    ("preferences-system-windows-actions kcm_kwin_scripts kcm_kwinoptions kcm_kwinrules",
     "Reglas y comportamiento de las ventanas", partial(windows, actions=True)),
    ("preferences-desktop-virtual kcm_kwin_virtualdesktops", "Escritorios virtuales", virtual),
    ("preferences-desktop-theme-windowdecorations kcm_kwindecoration", "Decoración de ventanas", decorations),
    ("preferences-system-tabbox kcm_kwintabbox", "Selector de tareas", switcher),
    ("xorg kcm_kwinxwayland", "Compatibilidad X11", xorg),
    ("redshift-status-on kcm_nightlight", "Luz nocturna", night),
    ("preferences-desktop-notification-bell kcm_notifications", "Notificaciones", bell),
    ("plasma-search kcm_plasmasearch", "Búsqueda de Plasma", search_in),
    ("preferences-system-power-management kcm_powerdevilprofilesconfig", "Gestión de energía", power),
    ("preferences-devices-printer kcm_printer_manager", "Impresoras", printer),
    ("preferences-system-network-proxy kcm_proxy", "Proxy", proxy),
    ("preferences-desktop-sound kcm_pulseaudio", "Sonido", sound),
    ("preferences-desktop-user-password kcm_screenlocker", "Bloqueo de pantalla", password),
    ("emblem-music-symbolic kcm_soundtheme", "Sonidos del sistema", music),
    ("preferences-system-splash kcm_splashscreen", "Bienvenida", splash),
    ("preferences-desktop-theme-applications kcm_style", "Estilo de aplicaciones", style),
    ("preferences-desktop-tablet kcm_tablet", "Tableta gráfica", tablet),
    ("preferences-desktop-touchpad kcm_touchpad", "Panel táctil", touchpad),
    ("system-software-update kcm_updates", "Actualización de software", update),
    ("preferences-system-users kcm_users", "Usuarios", partial(profile, multiple=True)),
    ("input-keyboard-virtual kcm_virtualkeyboard", "Teclado virtual", partial(keyboard, virtual=True)),
    ("preferences-desktop-wallpaper kcm_wallpaper", "Fondo de escritorio", wallpaper),
    ("preferences-web-browser-shortcuts kcm_webshortcuts", "Búsquedas web", shortcuts),
    ("tools-check-spelling kcmspellchecking", "Corrector ortográfico", spell),
)

SETTINGS = {names: draw for names, _, draw in _ITEMS}
LABELS = {names.split()[0]: label for names, label, _ in _ITEMS}
