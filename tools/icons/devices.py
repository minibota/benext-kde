"""Small industrial forms, using the same materials and upper-left light as applications."""
from functools import partial

TILT = "matrix(1 -.13 0 1 0 6)"


def ellipse(i, x, y, rx, ry, *style):
    i.shape("ellipse", f'cx="{x}" cy="{y}" rx="{rx}" ry="{ry}"', *style)


def wallpaper(i, x, y, w, h):
    with i.group(f"translate({x} {y}) scale({w / 64:.4f} {h / 40:.4f})"):
        i.rect(0, 0, 64, 40, 2, "blue")
        i.path("M64 0V40H0L34 24Z", "ocean")
        i.path("M64 0V31L34 24Z", "indigo")
        i.path("M64 0V27L34 24Z", "navy", "", None, .48)
        i.glint("M2 14V2H39")


def screen(i, tower=False, tv=False):
    if tv:
        i.line("M24 69L13 82M70 69L81 82", i.rim, 7)
    else:
        i.path("M43 58H56L59 73L76 77V81L36 86L21 80L40 74Z", "steel", i.rim)
        i.line("M38 81L70 77", "#eef9ff", 2)
    with i.group(TILT):
        i.rect(4, 14, 84, 55, 6, "steel", i.rim)
        i.rect(8, 16, 84, 55, 6, "navy", i.rim)
        if tv:
            i.rect(13, 21, 74, 44, 2, "purple")
            i.path("M41 29L41 58L66 43Z", "#ffffff")
        else:
            wallpaper(i, 13, 21, 74, 42)
        i.glint("M14 18H86")
        i.dot(80, 67, 1.8, "#7effc6")
    if tower:
        with i.group(TILT):
            i.path("M5 33L24 25L36 30V78L17 84L5 78Z", "steel", i.rim)
            i.rect(14, 33, 24, 50, 3, "navy", i.rim)
            i.line("M19 41H33M19 49H30", "#9cadbd", 3)
            i.dot(26, 69, 4, "#6efbce")


def laptop(i):
    with i.group(TILT):
        i.rect(7, 11, 72, 53, 5, "navy", i.rim)
        wallpaper(i, 12, 16, 62, 42)
        i.path("M6 60H78L93 78V82L23 86L6 66Z", "#70839d", i.rim)
        i.path("M6 60H78L93 78L23 81Z", "steel", i.rim)
        i.path("M18 63H74L81 70L25 72Z", "#34455d")
        if not i.compact:
            i.line("M23 67L77 66M34 64L38 71M49 64L53 70M64 64L68 70", "#a3b9cc", 1)
        i.path("M43 74L61 73L65 77L47 78Z", "#f4ffff")
        i.glint("M25 80L89 77")


def mobile(i, tablet=False, player=False):
    w = 61 if tablet else 43
    x = 48 - w // 2
    with i.group(TILT):
        i.rect(x-4, 6, w, 80, 8, "steel", i.rim)
        i.rect(x, 8, w, 80, 8, "navy", i.rim)
        i.line(f"M{44} 13H54", "#96aeca", 2.7)
        if player:
            i.rect(x+4, 19, w-8, 29, 2, "purple")
            i.path("M43 24L58 34L43 43Z", "page")
            i.dot(49, 66, 14, "page")
            i.dot(49, 66, 7, "navy")
        else:
            wallpaper(i, x+4, 18, w-8, 56)
            if not i.compact:
                for k, colour in enumerate(("mint", "sun", "red")):
                    i.rect(34+11*k, 61, 8, 8, 2, colour, "#dceeff", .8)
            i.line("M43 81H55", "#e7f2fe", 3.2)


def drive(i, locked=False, network=False, ssd=False):
    i.path("M5 60L21 26L81 19L92 49V71L13 82Q5 82 5 75Z", "steel", i.rim)
    i.path("M5 60L22 25L80 18L92 49Z", "page", i.rim)
    i.path("M5 60L92 49V71L12 82Q5 82 5 76Z", "navy", i.rim)
    i.glint("M8 61L89 51")
    i.line("M17 70L54 65", "#7594b3", 3)
    i.dot(77, 62, 4, "#68ffd1")
    if network:
        with i.group(TILT):
            i.line("M31 38L49 25L67 38H31", "#0779d5", 4)
            for x, y in ((31, 39), (67, 39), (49, 25)):
                i.dot(x, y, 7, "blue", i.blue)
    elif locked:
        i.line("M40 26V17A10 10 0 0 1 60 17V26", "#32435a", 7)
        i.rect(32, 23, 36, 27, 4, "sun", "#8f600e")
        i.dot(50, 34, 4, "#543416")
        i.line("M50 34V41", "#543416", 4)
    elif ssd:
        with i.group(TILT):
            for x in (29, 44, 59):
                i.rect(x, 28, 12, 15, 2, "navy", i.rim)
                i.line(f"M{x+2} 42h7", "#ffd156", 2)
    else:
        with i.group(TILT):
            ellipse(i, 49, 37, 22, 10, "steel", i.rim)
            ellipse(i, 49, 37, 8, 4, "navy")
            i.line("M69 27L57 34", "#4484c2", 3.5)


def usb(i):
    with i.group("rotate(37 48 48)"):
        i.rect(31, 3, 34, 35, 3, "steel", i.rim)
        for x in (36, 51):
            i.rect(x, 10, 8, 9, 1, "navy")
        i.rect(23, 30, 47, 62, 9, "navy", i.rim)
        i.rect(27, 28, 45, 59, 8, "blue", i.blue)
        i.glint("M29 70V38Q29 30 36 30H62")
        i.line("M49 71V44M49 64L38 55V49M49 59L60 51V46", "#edfbff", 3.6)
        i.dot(49, 71, 4.5, "#efffff")
        i.dot(38, 48, 3.2, "#efffff")
        i.rect(57, 43, 6, 6, 1, "#efffff")
        i.path("M43 45H55L49 36Z", "#efffff")


def sd(i):
    with i.group(TILT):
        i.path("M19 82V9H61L76 24V85H22Z", "navy", i.rim)
        for x in range(25, 62, 8):
            i.rect(x, 13, 5, 16, 1, "sun")
        i.rect(23, 34, 49, 45, 3, "page")
        i.path("M23 34H72V50H23Z", "red")
        i.path("M29 73L41 56L50 64L57 59L67 73Z", "blue")
        i.glint("M21 24V11H58")


def optical(i):
    i.dot(48, 47, 41, "steel", i.rim)
    i.path("M48 47L16 25Q28 8 48 8Z", "aqua")
    i.path("M48 47L27 14Q32 11 38 10Z", "#fff4b3")
    i.path("M48 47L79 71Q68 86 48 86Z", "purple")
    i.path("M48 47L69 80Q62 84 57 85Z", "#ffc9fa")
    i.glint("M9 49Q8 21 37 10")
    i.dot(48, 47, 15, "page", i.rim)
    i.dot(48, 47, 8, "navy")


def printer(i, scan=False):
    with i.group(TILT):
        if not scan:
            i.rect(21, 7, 55, 38, 2, "page", i.rim)
            i.line("M31 17H62M31 25H55", "#527daa", 3)
        else:
            i.path("M10 44V8L77 15L88 49Z", "steel", i.rim)
            i.path("M16 40V15L72 22L80 45Z", "page", i.rim)
        i.rect(6, 34, 84, 39, 7, "navy", i.rim)
        i.rect(6, 34, 84, 24, 6, "steel", i.rim)
        i.glint("M9 44Q9 36 17 36H81")
        i.dot(78, 46, 4, "#06c687", "#166275", 1)
        if not scan:
            i.rect(16, 53, 64, 12, 3, "#0b172a", i.rim)
            i.path("M23 60H73L80 85H16Z", "page", i.rim)
            i.line("M30 69H61M28 76H67", "#2075c5", 3)
        else:
            i.path("M10 41L20 30H76L86 41Z", "aqua", i.rim)
            i.line("M15 39H81", "#affff5", 3)


def keyboard(i):
    with i.group(TILT):
        i.rect(3, 23, 89, 55, 6, "navy", i.rim)
        i.rect(5, 19, 88, 54, 6, "steel", i.rim)
        rows, cols = (2, 5) if i.compact else (3, 8)
        pitch = 78 / cols
        for row in range(rows):
            for col in range(cols):
                i.rect(round(10+col*pitch), 25+row*(30//rows), round(pitch)-2,
                       30//rows-2, 1.5, "navy" if row+col else "blue")
        i.rect(10, 57, 12, 9, 2, "navy")
        i.rect(25, 57, 45, 9, 2, "navy")
        i.rect(73, 57, 14, 9, 2, "navy")


def mouse(i):
    with i.group("rotate(24 48 48)"):
        i.rect(19, 9, 55, 79, 26, "navy", i.rim)
        i.rect(23, 6, 54, 76, 26, "steel", i.rim)
        i.path("M23 41V32Q23 6 50 6V41Z", "blue", i.blue)
        i.line("M23 41H76M50 8V41", "#43566b", 2.5)
        i.rect(45, 19, 10, 17, 5, "navy")
        i.glint("M28 31Q28 15 42 11")


def camera(i, webcam=False):
    if webcam:
        i.path("M23 82L36 59H61L76 82Z", "steel", i.rim)
        i.rect(7, 15, 82, 53, 25, "navy", i.rim)
        i.dot(75, 38, 3, "#74ffd0")
        y = 41
    else:
        i.path("M26 30L34 15H61L70 30Z", "steel", i.rim)
        i.rect(11, 20, 12, 12, 3, "red", i.rim)
        i.rect(4, 26, 88, 53, 9, "navy", i.rim)
        i.rect(5, 26, 86, 15, 5, "steel", i.rim)
        i.rect(73, 32, 10, 5, 2, "#fffbb4")
        y = 52
    i.dot(47, y, 24, "steel", i.rim)
    i.dot(47, y, 19, "navy")
    i.dot(47, y, 14, "ocean")
    i.dot(41, y-6, 4, "#e5ffff")
    i.glint(f"M36 {y+8}Q44 {y+17} 55 {y+10}")


def audio(i, cans=False):
    if cans:
        i.line("M12 52V43A36 36 0 0 1 84 43V52", i.rim, 9)
        i.line("M12 52V43A36 36 0 0 1 84 43V52", "steel", 5)
        for x in (6, 65):
            i.rect(x, 42, 25, 41, 10, "navy", i.rim)
            i.rect(x + (16 if x == 6 else -3), 43, 12, 41, 5, "blue", i.blue)
            i.glint(f"M{x+6} 66V52")
    else:
        with i.group(TILT):
            for x in (7, 49):
                i.rect(x, 13, 37, 68, 6, "steel", i.rim)
                i.rect(x+4, 16, 36, 67, 6, "navy", i.rim)
                i.dot(x+22, 35, 8, "steel")
                i.dot(x+22, 61, 14, "blue", "#112232")
                i.dot(x+22, 61, 7, "navy")
                i.glint(f"M{x+13} 56q8-11 17 0")


def chip(i):
    for k in (22, 35, 48, 61, 74):
        i.line(f"M{k} 6V88M6 {k}H90", "#946225", 6)
        i.line(f"M{k} 6V88M6 {k}H90", "#ffcb5c", 3)
    i.rect(13, 12, 70, 70, 6, "navy", i.rim)
    i.rect(22, 21, 52, 52, 3, "steel", i.rim)
    i.rect(28, 27, 40, 40, 3, "ocean", i.blue)
    if not i.compact:
        i.path("M31 30H53V48H31ZM56 30H65V63H56ZM31 51H53V63H31Z", "#7ee9ff", "", None, .52)
        i.dot(18, 75, 2.2, "#fff8ad")


def pcb(i, kind="ram"):
    with i.group("matrix(1 -.23 0 1 0 11)"):
        i.rect(5, 24, 86, 49, 3, "mint", "#0c6151")
        for x in range(10, 89, 6):
            if x != 40:
                i.rect(x, 64, 4, 9, 1, "sun")
        if kind == "ram":
            for x in (10, 30, 50, 70):
                i.rect(x, 31, 16, 26, 2, "navy", "#26485a")
                i.glint(f"M{x+4} 33h8")
        elif kind == "net":
            i.rect(15, 35, 26, 18, 2, "navy")
            i.line("M39 41H59M39 48H59", "#b2ffe3", 2)
            i.rect(56, 27, 35, 34, 3, "steel", i.rim)
            i.path("M63 36H84V50H79V54H68V50H63Z", "#14253b")
            i.dot(88, 53, 2, "#67ff5b")
        else:
            i.path("M32 36H69L58 44H32Z", "#aeffab")
            i.line("M32 32V50M62 36V50", "#ffffff", 4)
            i.dot(26, 51, 7, "#ffffff")
            i.dot(56, 51, 7, "#ffffff")
            for y, col in ((34, "#fe90ac"), (48, "#aeffab")):
                i.dot(79, y, 7, col, "#136257")
                i.dot(79, y, 3, "navy")


def gamepad(i):
    i.path("M8 43Q14 15 34 22Q48 27 62 22Q82 15 88 43L93 69Q92 90 76 77"
           "L63 64H33L20 77Q4 89 3 69Z", "steel", i.rim)
    i.glint("M12 42Q17 18 34 25Q48 30 62 25Q78 19 84 41")
    i.line("M16 43H36M26 33V53", "#233852", 7)
    for x, y, c in ((61, 44, "blue"), (71, 34, "green"), (81, 44, "red"), (71, 54, "sun")):
        i.dot(x, y, 5, c, "#425c79", 1)


DEVICES = {
    "computer computer-desktop": partial(screen, tower=True),
    "computer-laptop laptop": laptop,
    "video-display monitor display": screen,
    "video-television television": partial(screen, tv=True),
    "drive-harddisk drive-harddisk-root drive-multidisk drive-multipartition drive-partition drive-harddisk-ata drive-harddisk-ieee1394 drive-harddisk-usb drive-harddisk-system": drive,
    "drive-harddisk-solidstate drive-harddisk-ssd drive-harddisk-nvme": partial(drive, ssd=True),
    "drive-harddisk-encrypted drive-harddisk-locked": partial(drive, locked=True),
    "drive-harddisk-network network-server network-workgroup": partial(drive, network=True),
    "drive-removable-media-usb drive-removable-media-usb-pendrive drive-removable-media media-flash-memory-stick": usb,
    "media-flash-sd-mmc media-flash media-flash-smart-media": sd,
    "media-optical drive-optical media-optical-audio media-optical-blu-ray media-optical-data media-optical-dvd media-optical-recordable media-optical-video": optical,
    "smartphone phone phone-apple-iphone phone-android": mobile,
    "input-tablet tablet computer-tablet input-touchscreen": partial(mobile, tablet=True),
    "multimedia-player multimedia-player-ipod": partial(mobile, player=True),
    "printer cups cupsprinter printer-laser printer-network printer-local": printer,
    "scanner scanner-flatbed": partial(printer, scan=True),
    "input-keyboard keyboard": keyboard,
    "input-mouse mouse": mouse,
    "camera-photo camera camera-digital": camera,
    "camera-web webcam": partial(camera, webcam=True),
    "audio-speakers audio-speaker": audio,
    "audio-headphones-bluetooth audio-headset-bluetooth headphones headset": partial(audio, cans=True),
    "cpu processor": chip,
    "memory ram": pcb,
    "network-card network-wired network-rj45-female": partial(pcb, kind="net"),
    "audio-card soundcard": partial(pcb, kind="audio"),
    "input-gamepad input-gaming joystick": gamepad,
}
