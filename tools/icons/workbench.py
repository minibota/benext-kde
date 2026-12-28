"""Editors, terminals, assistants and work tools for the Beryllium app family."""

TILT = "matrix(1 -.13 0 1 0 6)"
INK = "#101725"
WHITE = "#f8fcff"


def cursor(i):
    i.path("M10 26L48 5L86 26V69L48 90L10 69Z", "navy", i.rim)
    i.path("M10 26L48 5L86 26Z", INK)
    i.path("M10 26H86L48 90L47 47Z", "page", i.rim, 1)
    i.path("M10 26H86L47 47Z", WHITE)
    i.glint("M15 27H82")


def sublime(i):
    i.rect(8, 8, 80, 80, 12, "navy", i.rim)
    i.glint("M11 45V21Q11 11 21 11H69")
    i.path("M22 59L74 43V61L22 77Z", "orange")
    i.path("M22 35L74 48V62L22 48Z", "amber")
    i.path("M22 35L74 19V37L22 52Z", "sun")


def vim(i):
    i.path("M5 48L48 5L91 48L48 91Z", "green", "#076c42")
    i.glint("M10 47L48 9")
    i.path("M7 16H39V25H32L35 53L54 25H47V16H78V25H71L35 76H23L16 25H7Z", "page", INK, 3)
    if not i.compact:
        with i.group("skewX(-19)"):
            i.dot(78, 47, 3, WHITE, INK, 1)
            i.line("M78 54V66M87 54V66M87 55Q94 50 94 57V66M94 55Q101 50 101 57V66", INK, 6)
            i.line("M78 54V66M87 54V66M87 55Q94 50 94 57V66M94 55Q101 50 101 57V66", WHITE, 3)


def neovim(i):
    i.path("M13 25L33 8V69L13 87Z", "ocean", i.blue)
    i.path("M63 27L83 9V71L63 88Z", "green", "#037243")
    i.path("M13 25L33 8L83 71L63 88Z", "mint", "#0c7957", 1)
    i.glint("M17 25L33 12L75 65")


def emacs(i):
    i.dot(48, 47, 41, "purple", "#68288e")
    i.glint("M11 42Q17 13 43 9")
    i.path("M39 22C60 14 69 16 69 25C69 34 56 30 43 34Q31 38 62 47"
           "C32 55 30 64 61 63S70 76 31 77Q78 68 50 69C11 70 14 48 48 46"
           "C15 34 22 28 45 27Q75 22 39 22Z", WHITE)


def alacritty(i):
    i.rect(9, 8, 78, 58, 6, "orange", "#b63c17")
    i.rect(5, 15, 86, 69, 7, "steel", i.rim)
    i.rect(11, 21, 74, 57, 3, "navy", INK)
    i.path("M21 70L42 26H54L75 70H64L48 37L32 70Z", "fire")
    i.path("M48 47L55 60L48 76L41 60Z", "aqua")
    i.glint("M48 51L44 60")


def kitty(i):
    i.path("M25 42Q17 34 17 10Q18 5 34 14Q48 8 62 14Q78 5 79 10Q79 34 71 42Z",
           "amber", "#9e491b")
    for x in (37, 59):
        i.dot(x, 29, 8, WHITE)
        i.rect(x - 2, 24, 4, 10, 2, INK)
    i.line("M7 25L24 31M7 35L24 36M89 25L72 31M89 35L72 36", "#764326", 3)
    i.rect(17, 40, 62, 46, 6, "navy", i.rim)
    i.line("M31 52L42 63L31 74M49 73H63", WHITE, 5)
    for x in (12, 65):
        i.rect(x, 37, 19, 10, 5, "amber", "#9e491b")


def warp(i):
    i.rect(7, 8, 82, 79, 16, "navy", i.rim)
    i.glint("M10 46V23Q10 11 23 11H68")
    i.path("M21 37Q21 30 28 30H43L35 65H51L50 71H28Q21 71 21 64Z", "aqua")
    i.path("M49 23H68Q75 23 75 30V53Q75 60 68 60H41Z", "page")


def wezterm(i):
    with i.group(TILT):
        i.rect(6, 12, 84, 72, 10, "navy", i.rim)
        i.glint("M9 49V23Q9 15 18 15H76")
        i.line("M39 34C17 28 11 40 29 47S41 67 18 63M34 25L24 72M49 31L53 66L63 42L72 66L77 31",
               "#9290ff", 6.5)


def tmux(i):
    with i.group(TILT):
        i.rect(5, 15, 86, 66, 7, "navy", i.rim)
        i.rect(11, 21, 74, 53, 2, "mint")
        i.line("M51 20V75M51 47H86", INK, 5)
        i.line("M21 35L32 47L21 59M33 59H42", WHITE, 5)


def copilot(i):
    i.path("M15 42C16 1 80 1 81 42L90 50V68Q48 99 6 68V50Z", "navy", i.rim)
    i.path("M22 48L48 39L74 48V72Q48 88 22 72Z", "page")
    for x in (37, 59):
        i.rect(x - 3, 54, 6, 14, 3, INK)
    for angle in (0, 1):
        with i.group("translate(96 0) scale(-1 1)" if angle else "translate(0 0)"):
            i.path("M22 36Q24 20 38 23Q50 25 40 39Q19 50 22 36Z", "steel", WHITE, 3)
            i.glint("M26 34Q30 25 38 27")


def claude(i):
    # Irregular, gently tapered spokes keep their spacing at panel sizes.
    for angle, length in [(0, 37), (25, 41), (53, 37), (84, 42), (108, 38), (139, 41),
                          (171, 37), (199, 41), (226, 37), (251, 41), (278, 38), (310, 39), (335, 36)]:
        with i.group(f"rotate({angle} 48 47)"):
            i.path(f"M44 47L43 {49-length}Q46 {44-length} 51 {47-length}L52 47Z", "coral")
    i.dot(48, 47, 12, "#e36c44")


def gemini(i):
    i.path("M48 4Q54 41 92 47Q54 53 48 90Q42 53 4 47Q42 41 48 4Z", "ocean", i.blue)
    i.path("M48 4Q42 41 4 47Q42 53 48 90Q33 49 48 4Z", "purple")
    i.glint("M19 47Q40 41 47 20")


def perplexity(i):
    i.rect(9, 8, 78, 80, 13, "mint", "#007068")
    i.glint("M12 46V22Q12 11 23 11H69")
    i.line("M48 16V80M29 36V17L67 54V78L48 62L29 78V54L67 17V36M29 61H20V36H76V61H67",
           WHITE, 5 if i.compact else 4)


def notion(i):
    i.path("M8 14L67 9L86 22V80L28 87L8 72Z", "page", INK, 4)
    i.path("M8 14L27 27V87L8 72Z", "navy", INK, 3)
    i.line("M27 27L85 22", INK, 4)
    with i.group(TILT):
        i.path("M34 35H49L67 64V40H62V35H78V40H74V77H65L45 47V72H50V77H34V72H39V40H34Z", INK)


def figma(i):
    for y, fill in [(8, "orange"), (35, "purple")]:
        i.path(f"M48 {y}h-14a13.5 13.5 0 0 0 0 27h14Z", fill, i.rim, 1)
        i.glint(f"M24 {y+12}q1 -9 11 -9h9")
    i.path("M48 8H62A13.5 13.5 0 0 1 62 35H48Z", "red", i.rim, 1)
    i.dot(62, 48.5, 13.5, "aqua", i.rim, 1)
    i.path("M48 62H34A13.5 13.5 0 1 0 48 75Z", "mint", i.rim, 1)
    i.glint("M24 74Q25 65 35 65H44M53 47Q55 38 63 38")


def drawio(i):
    with i.group(TILT):
        i.rect(9, 10, 78, 76, 11, "amber", "#ad4812")
        i.glint("M12 47V23Q12 13 23 13H68")
        i.line("M28 61L48 31L68 61", WHITE, 5)
        for x, y in [(48, 31), (28, 63), (68, 63)]:
            i.rect(x - 12, y - 10, 24, 20, 4, "page", "#ac5314", 1)


def onlyoffice(i):
    for y, fill in [(66, "orange"), (47, "green"), (28, "aqua")]:
        i.path(f"M7 {y}l41 -19l41 19l-41 19Z", fill, i.rim)
        i.glint(f"M13 {y}l35 -16")


def mysql(i):
    i.rect(7, 8, 82, 79, 13, "blue", i.blue)
    i.glint("M10 48V23Q10 11 21 11H65")
    i.line("M46 66L36 54Q31 72 28 59Q26 51 30 44L18 24Q14 15 29 22"
           "Q46 25 59 55L75 64L66 66L78 76", WHITE, 4)
    i.dot(31, 31, 2, WHITE)
    i.path("M57 18L63 24L68 19L62 13Q75 11 74 24L84 34L77 41L67 31Q54 31 57 18Z", "steel", i.rim, 1)


def mongo(i):
    i.dot(48, 47, 40, "page", i.rim)
    i.glint("M12 42Q18 14 43 10")
    i.path("M48 12C47 21 5 43 46 73L48 83L50 73C89 43 52 24 48 12Z", "green", "#006e49")
    i.path("M48 12C52 24 89 43 50 73Z", "mint")
    i.path("M48 29L50 73H46Z", "#deffc7")


APPLICATIONS = {
    "cursor Cursor cursor-ai co.anysphere.Cursor": cursor,
    "sublime-text sublime_text subl com.sublimetext.three com.sublimetext.four": sublime,
    "vim gvim Vim org.vim.Vim": vim,
    "neovim nvim nvim-qt neovim-qt io.neovim.nvim": neovim,
    "emacs emacsclient org.gnu.emacs": emacs,
    "alacritty Alacritty org.alacritty.Alacritty": alacritty,
    "kitty kitty-terminal net.kovidgoyal.kitty": kitty,
    "warp-terminal warp-terminal-preview dev.warp.Warp": warp,
    "wezterm org.wezfurlong.wezterm": wezterm,
    "tmux": tmux,
    "github-copilot githubcopilot github.com.copilot": copilot,
    "claude Claude claude-desktop claude.ai com.anthropic.Claude": claude,
    "gemini google-gemini gemini.google.com": gemini,
    "perplexity perplexity-ai perplexity.ai www.perplexity.ai": perplexity,
    "notion Notion notion-app notion-desktop notion.so www.notion.so": notion,
    "figma figma-linux io.github.Figma_Linux.figma_linux figma.com www.figma.com": figma,
    "drawio draw.io drawio-desktop com.jgraph.drawio.desktop app.diagrams.net": drawio,
    "onlyoffice-desktopeditors onlyoffice desktopeditors org.onlyoffice.desktopeditors": onlyoffice,
    "mysql-workbench mysql-workbench-community com.mysql.Workbench": mysql,
    "mongodb-compass mongodb-compass-community com.mongodb.Compass": mongo,
}
