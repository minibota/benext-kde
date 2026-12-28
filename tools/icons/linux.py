"""Desktop utilities for Linux and KDE. Geometry is in 96-unit app coordinates."""

TILT = "matrix(1 -.13 0 1 0 6)"
WHITE = "#f8fcff"


def mediawriter(i):
    i.path("M7 72V40A34 34 0 1 1 41 74H9Z", "blue", i.blue)
    i.glint("M10 59V39Q13 11 40 9")
    i.line("M55 24C51 15 39 20 39 29V51A10 10 0 1 1 29 41H53", WHITE, 6)
    with i.group("rotate(35 68 60)"):
        i.rect(57, 28, 22, 21, 2, "steel", i.rim)
        i.line("M63 35V38M73 35V38", "#233852", 4)
        i.rect(52, 45, 32, 43, 7, "navy", i.rim)
        i.glint("M55 71V53Q55 48 61 48H74")
        i.line("M62 78H74", "#39effc", 4)


def podman(i):
    i.path("M9 29L48 7L87 29V68L48 89L9 68Z", "purple", "#64228f")
    i.glint("M12 59V31L48 10")
    i.path("M15 49Q19 27 38 27Q52 26 59 39Q79 30 82 56L80 66L48 83L16 65Z",
           "page", "#63178f")
    for x, y, r in [(37, 46, 4), (67, 52, 3)]:
        for sign in (-1, 1):
            i.dot(x + sign * r * 2.4, y - 3, r, "#381344")
            i.line(f"M{x+sign*r} {y+10}l{sign*6} 2", "#65226d", 2)
        i.dot(x, y + 4, r + 1, "#351644")


def filezilla(i):
    with i.group(TILT):
        i.rect(9, 10, 78, 76, 10, "red", "#af1337")
        i.glint("M12 59V21Q12 13 22 13H78")
        i.path("M19 21H57V31H30V42H41V52H30V68H19ZM46 37H77V45L56 66H78V76H41V68L63 47H46Z", WHITE)


def partitions(i):
    with i.group(TILT):
        i.rect(6, 18, 83, 62, 9, "steel", i.rim)
        i.rect(6, 13, 83, 56, 9, "page", i.rim)
        for x, w, fill in [(12, 28, "blue"), (43, 14, "mint"), (60, 23, "sun")]:
            i.rect(x, 20, w, 41, 3, fill, i.rim, 1)
            i.glint(f"M{x+2} 48V23H{x+w-3}")
        i.dot(78, 74, 3, "#046688")
    i.line("M35 64H61M41 57L34 64L41 71M55 57L62 64L55 71", "#153453", 6)


def wallet(i):
    with i.group(TILT):
        i.rect(6, 17, 81, 65, 10, "navy", i.rim)
        i.rect(15, 23, 64, 21, 4, "sun", "#824e1b")
        i.rect(6, 32, 81, 50, 8, "amber", "#883c15")
        i.glint("M9 64V41Q9 35 15 35H81")
        i.rect(51, 43, 40, 28, 9, "navy", i.rim)
        i.dot(66, 54, 6, "sun")
        i.line("M66 54V63", "#ffcb4b", 5)


def ktorrent(i):
    i.dot(48, 47, 41, "ocean", i.blue)
    i.glint("M11 43Q16 14 44 9")
    i.path("M17 51H28V35H41V51H52L35 70ZM44 43L61 24L78 43H67V59H55V43Z", WHITE)


def paint(i):
    i.path("M60 10C29 -3 0 30 7 59S62 98 57 74Q50 56 70 56C96 57 88 19 60 10Z",
           "amber", "#8e481b")
    i.glint("M9 50Q11 20 41 11")
    for x, y, fill in [(28, 58, "blue"), (24, 37, "mint"), (42, 23, "red"), (61, 31, "sun")]:
        i.dot(x, y, 8, fill, "#833d2e", 1)
        i.glint(f"M{x-5} {y}q1 -5 5 -5")
    i.path("M56 59Q91 11 91 23Q94 29 65 66Z", "blue", i.rim)
    i.path("M42 81Q49 77 48 69Q48 56 63 60Q76 81 42 81Z", "navy", i.rim)
    i.path("M52 60L60 51L71 60L64 68Z", "steel", i.rim)


def skanpage(i):
    i.rect(6, 38, 84, 44, 9, "steel", i.rim)
    i.path("M6 57L16 31H80L90 57Q90 64 84 64H12Q6 64 6 57Z", "navy", i.rim)
    i.path("M21 53L25 9H71L75 53Z", "page", i.rim)
    i.line("M35 20H61M34 30H52", "#2475af", 5)
    i.line("M15 48H81", "#09c385", 8)
    i.glint("M15 46H81")
    i.dot(76, 73, 4, "#0578ac")


def haruna(i):
    i.path("M12 19Q12 1 28 10L84 41Q96 48 83 56L28 85Q12 93 12 77Z", "ocean", i.blue)
    i.glint("M15 47V18Q15 7 28 14L60 31")
    i.path("M21 82L50 34L62 55L69 45L83 56L28 85Q18 89 21 82Z", "mint")
    i.path("M24 70L47 28L65 56L49 48L42 52L39 49Z", WHITE)
    i.dot(31, 33, 8, "sun")


def helpcenter(i):
    i.dot(48, 47, 40, "blue", i.blue)
    i.glint("M11 42Q17 12 45 10")
    i.line("M33 35C34 15 64 15 64 34C64 46 48 43 48 56", WHITE, 9)
    i.dot(48, 70, 5.5, WHITE)


def infocenter(i):
    i.rect(6, 12, 84, 62, 7, "navy", i.rim)
    i.rect(12, 18, 72, 49, 3, "aqua")
    i.glint("M15 55V21H79")
    i.path("M39 74H57L61 82H70V86H26V82H35Z", "steel", i.rim)
    i.dot(48, 31, 5, WHITE)
    i.line("M44 44H48V57M42 57H54", WHITE, 6)


def organizer(i):
    with i.group(TILT):
        i.rect(10, 16, 76, 67, 8, "page", i.rim)
        i.path("M10 38V23Q10 15 18 15H78Q86 15 86 23V38Z", "blue", i.blue)
        for x in (28, 68):
            i.rect(x, 8, 8, 19, 4, "steel", i.rim)
        i.line("M28 52Q31 46 39 48Q48 50 42 58L28 72H45M54 48H71L59 72", "#134987", 6)


def kontact(i):
    with i.group(TILT):
        for y, fill in [(19, "red"), (38, "sun"), (57, "green")]:
            i.rect(73, y, 16, 17, 3, fill, i.rim)
        i.rect(10, 11, 68, 73, 8, "blue", i.blue)
        i.glint("M13 57V20Q13 14 20 14H71")
        i.line("M19 14V81", "#0c438f", 4)
        i.dot(48, 35, 12, WHITE)
        i.path("M28 69Q28 51 48 51Q68 51 68 69Z", "page")


def yakuake(i):
    i.rect(6, 16, 84, 64, 8, "navy", i.rim)
    i.rect(6, 13, 84, 14, 5, "blue", i.blue)
    i.line("M49 10V39M36 28L49 41L62 28", "#ffcd30", 8)
    i.line("M20 43L35 56L20 68M43 69H63", WHITE, 6)


def htop(i):
    with i.group(TILT):
        i.rect(6, 15, 84, 64, 8, "navy", i.rim)
        i.glint("M9 45V23Q9 18 14 18H81")
        for y, w, c in [(26, 42, "green"), (42, 62, "sun"), (58, 25, "aqua")]:
            i.rect(16, y, 64, 10, 2, "#0b192c")
            i.rect(16, y, w, 10, 2, c)
            if not i.compact:
                for x in range(24, 15+w, 9):
                    i.line(f"M{x} {y}v10", "#0b192c", 2)


def virtual(i):
    i.rect(6, 10, 72, 54, 6, "steel", i.rim)
    i.rect(12, 16, 60, 41, 2, "blue")
    i.path("M31 65H51L56 75H26Z", "steel", i.rim)
    i.path("M39 46L65 33L91 46V75L65 89L39 75Z", "indigo", i.rim)
    i.path("M39 46L65 33L91 46L65 60Z", "page", i.rim)
    i.path("M39 46L65 60V89L39 75Z", "aqua", i.rim)


def syncthing(i):
    i.dot(48, 47, 41, "aqua", i.blue)
    i.glint("M11 42Q18 11 45 9")
    i.line("M23 46L59 24L64 69Z", WHITE, 5)
    for x, y in [(23, 46), (59, 24), (64, 69)]:
        i.dot(x, y, 9, WHITE)


def rustdesk(i):
    i.rect(8, 8, 80, 80, 19, "blue", i.blue)
    i.glint("M11 42V27Q11 11 27 11H63")
    i.path("M20 48L48 20L76 48L48 76Z", WHITE)
    i.line("M38 43H53L49 39M58 53H43L47 57", "#137ae6", 4)


def anydesk(i):
    i.path("M4 47L36 14L69 47L36 80Z", "red", "#b62431")
    i.path("M50 14H61L93 47L61 80H50L82 47Z", "red")
    i.path("M20 47L36 31L53 47L36 64Z", WHITE)


def arduino(i):
    i.rect(4, 16, 88, 63, 24, "mint", "#05767e")
    i.glint("M8 41Q9 19 29 19H60")
    i.line("M48 47C36 27 14 27 14 47S36 67 48 47S82 27 82 47S60 67 48 47Z", WHITE, 6)
    i.line("M23 47H33M62 47H72M67 42V52", WHITE, 4)


def wireshark(i):
    i.dot(48, 47, 41, "ocean", i.blue)
    i.glint("M11 42Q18 11 45 9")
    i.path("M11 61Q25 61 29 54Q40 26 73 18Q54 41 65 58Q74 66 86 59Q76 75 55 65Q30 76 11 61Z",
           "page", "#144d8b")
    i.path("M23 72Q43 75 53 69Q75 77 81 68Q66 87 49 84Q33 84 23 72Z", "aqua")


def kaffeine(i):
    i.path("M63 40H78Q90 40 87 52Q86 65 65 65", "none", "#6083a2", 9)
    i.path("M12 37H72Q72 81 52 81H32Q12 81 12 37Z", "blue", i.blue)
    i.glint("M16 42Q16 67 29 75")
    i.path("M36 49L52 58L36 68Z", WHITE)
    i.line("M33 27Q27 21 34 16M49 27C38 18 58 16 49 7", "#76a6cb", 6)
    i.line("M11 82H75", "#89a5c1", 6)


APPLICATIONS = {
    "mediawriter fedora-media-writer org.fedoraproject.MediaWriter": mediawriter,
    "podman-desktop io.podman_desktop.PodmanDesktop": podman,
    "filezilla org.filezillaproject.Filezilla": filezilla,
    "partitionmanager kde-partitionmanager org.kde.partitionmanager": partitions,
    "kwalletmanager kwalletmanager5 kwalletmanager6 org.kde.kwalletmanager5 org.kde.kwalletmanager": wallet,
    "ktorrent org.kde.ktorrent": ktorrent,
    "kolourpaint org.kde.kolourpaint": paint,
    "skanpage org.kde.skanpage": skanpage,
    "haruna org.kde.haruna": haruna,
    "khelpcenter org.kde.khelpcenter": helpcenter,
    "kinfocenter org.kde.kinfocenter": infocenter,
    "korganizer org.kde.korganizer": organizer,
    "kontact org.kde.kontact": kontact,
    "yakuake org.kde.yakuake": yakuake,
    "htop htop-logo io.github.htop_dev.htop": htop,
    "virt-manager virt-manager-icon org.virt_manager.virt-manager": virtual,
    "syncthing syncthing-gtk syncthingtray me.kozec.syncthingtk": syncthing,
    "rustdesk com.rustdesk.RustDesk": rustdesk,
    "anydesk com.anydesk.Anydesk": anydesk,
    "arduino-ide arduino cc.arduino.IDE2 cc.arduino.arduinoide": arduino,
    "wireshark org.wireshark.Wireshark": wireshark,
    "kaffeine org.kde.kaffeine": kaffeine,
}
