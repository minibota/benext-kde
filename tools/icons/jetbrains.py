"""JetBrains family. Letterforms are paths so icons have no font dependency."""
from functools import partial

# 17 x 24 monoline capitals on a common baseline, drawn in a 96-unit view box.
LETTERS = {
    "A": "M0 24L8.5 0L17 24M4 16H13",
    "B": "M1 0H9C18 0 18 12 9 12H1M9 12C19 12 19 24 9 24H1V0",
    "C": "M16 4C13 -2 0 -3 0 12S13 26 16 20",
    "D": "M1 0H7C20 0 20 24 7 24H1Z",
    "E": "M16 0H1V24H16M1 12H12",
    "F": "M16 0H1V24M1 12H13",
    "G": "M16 4C11 -3 0 -1 0 12C0 24 10 27 16 21V13H10",
    "H": "M1 0V24M16 0V24M1 12H16",
    "I": "M3 0H14M8.5 0V24M3 24H14",
    "J": "M4 0H15V16C15 26 4 26 1 20",
    "K": "M1 0V24M16 0L1 15M7 10L17 24",
    "L": "M2 0V24H16",
    "M": "M0 24V0L8.5 13L17 0V24",
    "O": "M0 12C0 -4 17 -4 17 12S0 28 0 12Z",
    "P": "M1 24V0H9C18 0 18 14 9 14H1",
    "Q": "M0 12C0 -4 17 -4 17 12S0 28 0 12ZM11 18L18 25",
    "R": "M1 24V0H9C18 0 18 14 9 14H1M9 14L17 24",
    "S": "M15 3C10 -2 1 -1 1 6C1 13 16 10 16 18C16 25 6 26 0 21",
    "T": "M0 0H17M8.5 0V24",
    "U": "M1 0V16C1 27 16 27 16 16V0",
    "W": "M0 0L4 24L8.5 10L13 24L17 0",
    "Y": "M0 0L8.5 12V24M17 0L8.5 12",
}


def monogram(icon, code, base, left, tip):
    # A folded, brightly colored plate under a dark enamel badge.
    icon.path("M4 24L36 5L64 11L87 29L91 61L72 88L34 91L8 72Z", base, icon.rim, 1)
    icon.path("M4 24L36 5L64 11L35 58L8 72Z", left)
    icon.path("M4 24L17 35L8 72Z", "#071b52", "", None, .22)
    icon.path("M8 72L35 58L81 72L72 88L34 91Z", tip)
    icon.path("M51 34L67 5L92 15L88 49L72 64Z", tip)
    icon.path("M67 5L92 15L72 19L51 34Z", "#ffffff", "", None, .28)
    icon.glint("M7 25L37 7L58 12")
    icon.glint("M70 8L89 16")
    with icon.group("matrix(1 -.075 0 1 0 3.6)"):
        side = 68 if icon.compact else 59
        x = (96-side)/2
        icon.rect(x, x+2.5, side, side, 5, "#030919", "#051531", 1.25)
        icon.rect(x, x, side, side, 5, "navy", "#0c1222", 1.3)
        icon.rect(x, x, side, side, 5, "#020514", "", None, .56)
        icon.glint(f"M{x+2} {x+13}v-7q0 -4 4 -4h{side-12}")
        scale = 1.22 if icon.compact else 1
        with icon.group(f"translate({48-21*scale} {27 if icon.compact else 29}) scale({scale})"):
            for k, letter in enumerate(code):
                with icon.group(f"translate({k*25} 0)"):
                    icon.line(LETTERS[letter], "#ffffff", 5.7 if icon.compact else 5.1)
            icon.rect(-1, 33, 22, 4.7, .8, "#ffffff")


def toolbox(i):
    # The toolbox is also identifiable without a lettermark at small sizes.
    with i.group("matrix(1 -.12 0 1 0 6)"):
        i.line("M30 27V18Q30 12 36 12H60Q66 12 66 18V27", "#172b44", 10)
        i.line("M30 25V18Q30 12 36 12H60Q66 12 66 18V25", "steel", 5)
        i.rect(6,23,82,57,9,"navy",i.rim)
        i.rect(10,26,81,56,8,"indigo",i.rim)
        i.path("M10 45L91 41V74Q91 82 83 82H35Z", "purple")
        i.path("M10 34Q10 26 18 26H84Q91 26 91 34V51H10Z","red","#522046")
        i.path("M10 34Q10 26 18 26H54L40 51H10Z","sun")
        i.glint("M13 44V35Q13 28 19 28H82")
        i.rect(29,35,42,37,4,"navy","#1b2537",2)
        i.line("M40 43H47V54Q47 61 39 57M55 58V43H60Q66 43 63 50Q69 58 61 58H55", "#fff", 3.6)
        i.rect(37,63,12,3,1,"#fff")


# First alias is the name offered in the offline gallery and launcher audit.
PRODUCTS = {
    "jetbrains-idea idea idea64 idea-ultimate idea-community jetbrains-idea-ce jetbrains-idea-community jetbrains-idea-ultimate idea-ic idea-iu intellij-idea intellij-idea-community intellij-idea-ultimate com.jetbrains.IntelliJ-IDEA com.jetbrains.IntelliJ-IDEA-Ultimate com.jetbrains.IntelliJ-IDEA-Community": ("IJ", "purple", "fire", "blue"),
    "jetbrains-pycharm pycharm pycharm-ce pycharm-community pycharm-professional jetbrains-pycharm-ce jetbrains-pycharm-professional jetbrains-pycharm-community com.jetbrains.PyCharm com.jetbrains.PyCharm-Community com.jetbrains.PyCharm-Professional": ("PC", "mint", "green", "sun"),
    "jetbrains-clion clion com.jetbrains.CLion": ("CL", "blue", "aqua", "mint"),
    "jetbrains-goland goland go-land com.jetbrains.GoLand": ("GO", "blue", "purple", "aqua"),
    "jetbrains-webstorm webstorm com.jetbrains.WebStorm": ("WS", "aqua", "blue", "sun"),
    "jetbrains-datagrip datagrip com.jetbrains.DataGrip": ("DG", "purple", "mint", "sun"),
    "jetbrains-phpstorm phpstorm com.jetbrains.PhpStorm com.jetbrains.PHPStorm": ("PS", "purple", "indigo", "red"),
    "jetbrains-rider rider com.jetbrains.Rider": ("RD", "red", "orange", "purple"),
    "jetbrains-rubymine rubymine com.jetbrains.RubyMine": ("RM", "purple", "red", "fire"),
    "jetbrains-rustrover rustrover com.jetbrains.RustRover": ("RR", "orange", "fire", "indigo"),
    "jetbrains-dataspell dataspell com.jetbrains.DataSpell": ("DS", "indigo", "green", "mint"),
    "jetbrains-aqua aqua-ide com.jetbrains.Aqua": ("AQ", "purple", "aqua", "blue"),
    "jetbrains-writerside writerside com.jetbrains.Writerside": ("WR", "indigo", "aqua", "purple"),
    "jetbrains-gateway jetbrains-remote-dev-server com.jetbrains.Gateway": ("GW", "indigo", "blue", "green"),
    "jetbrains-fleet fleet com.jetbrains.Fleet": ("FL", "purple", "aqua", "indigo"),
    "jetbrains-mps mps com.jetbrains.MPS": ("MP", "blue", "red", "mint"),
    "jetbrains-youtrack youtrack com.jetbrains.YouTrack": ("YT", "purple", "fire", "mint"),
    "jetbrains-teamcity teamcity com.jetbrains.TeamCity": ("TC", "blue", "mint", "aqua"),
}
APPLICATIONS = {key: partial(monogram, code=code, base=base, left=left, tip=tip)
                for key, (code, base, left, tip) in PRODUCTS.items()}
APPLICATIONS["jetbrains-toolbox jetbrains-toolbox-app jetbrains-toolbox-desktop com.jetbrains.Toolbox com.jetbrains.ToolboxApp"] = toolbox
