"""Common Linux, database, engineering, graphics and system tools."""
TILT = "matrix(1 -.13 0 1 0 6)"


def android(i):
    i.dot(48,49,41,"blue",i.rim)
    i.dot(48,49,32,"page",i.rim)
    i.glint("M11 45Q19 5 58 11")
    i.line("M48 9V22",i.rim,8)
    i.line("M48 9V22","steel",5)
    i.line("M27 81L48 25L69 81","#144378",10)
    i.line("M27 81L48 25L69 81","steel",6)
    i.line("M27 52Q48 62 69 52","green",7)
    i.dot(48,28,12,"green","#175331",2)
    i.dot(48,28,5,"page")


def qt(i):
    i.path("M3 28L21 10H91V70L74 85H3Z","green","#176d36")
    i.path("M3 28H74V85H3Z","mint")
    i.path("M74 28L91 10V70L74 85Z","#17833a")
    i.path("M3 28L21 10H91L74 28Z","#9ce235")
    i.glint("M6 80V29H72")
    i.rect(15,38,27,34,11,"none","#fff",7)
    i.line("M34 65L45 77M56 35V64Q56 72 65 70M49 44H65","#fff",6.2)


def pgadmin(i):
    # Elephant, with a folded ear, visible tusk and raised trunk.
    i.path("M45 15C7 -2 -5 16 15 62Q20 78 35 64L45 52Z","blue",i.rim,2)
    i.path("M52 15C94 -4 98 18 82 48Q94 47 91 56Q86 67 70 66L48 48Z","blue",i.rim,2)
    i.path("M25 31C20 0 72 0 75 29Q62 43 71 59L59 63L56 80C53 95 36 88 39 69Q18 76 24 61L34 57Q25 47 25 31Z",
           "blue", "#f0fbff", 3)
    i.line("M39 69Q41 58 47 59M58 62Q60 45 67 40","#d7f6ff",3)
    i.dot(38,34,3.8,"#fff")
    i.dot(61,33,3.8,"#fff")
    i.glint("M29 24Q35 8 58 15")


def qgis(i):
    i.dot(44,45,38,"green","#30773c")
    i.dot(44,45,22,"page","#348e54")
    i.path("M41 39H62L90 67V88H69L41 60Z","sun","#aa6300")
    i.path("M42 40L89 87H70L42 59Z","green")
    i.glint("M9 39Q16 3 55 11")


def keepass(i):
    i.dot(45,45,38,"green","#196b53")
    i.glint("M10 40Q17 5 56 10")
    i.dot(45,45,28,"page","#206241")
    i.line("M38 43Q38 27 50 31Q56 33 51 41L44 46V53","#246539",6)
    i.dot(44,61,3.5,"#246539")
    i.line("M63 63L85 85M75 75L81 69",i.rim,11)
    i.line("M63 63L85 85M75 75L81 69","#fdbb32",7)
    i.dot(61,60,13,"sun","#7f530b")
    i.dot(61,60,5,"#38522a")


def shield(i):
    i.path("M48 5Q64 14 85 15V47Q83 73 48 90Q13 73 11 47V15Q32 14 48 5Z","blue",i.rim)
    i.path("M48 15Q61 22 75 23V46Q72 67 48 78Q23 67 21 46V23Q34 22 48 15Z","page")
    i.path("M48 23L67 29V46Q65 60 48 69Z","blue")
    i.glint("M14 43V18L37 13")


def lastpass(i):
    i.rect(6,12,84,72,16,"red","#b01632")
    i.glint("M9 44V29Q9 15 24 15H70")
    for x in (21,40,59):
        i.dot(x,48,6.2,"#fff")
    i.line("M75 29V67","#fff",4)


def virtualbox(i):
    i.path("M48 4L88 23V70L48 92L8 70V23Z","steel",i.rim)
    i.path("M48 44L88 23V70L48 92Z","blue",i.rim)
    i.path("M48 44L8 23L48 4L88 23Z","page",i.rim)
    i.line("M17 40L28 69L38 51","#1552a3",6)
    i.line("M57 54L77 43M56 65L77 54M56 76L77 65","#e6f8ff",5)
    i.path("M34 23L48 16L62 23L48 30Z","blue")


def remmina(i):
    for x,y,material in ((6,9,"blue"),(34,39,"mint")):
        i.rect(x+11,y+39,34,7,3,"steel",i.rim)
        i.rect(x,y,56,39,4,"steel",i.rim)
        i.rect(x+4,y+4,48,30,2,material,i.rim)
    i.line("M20 53V67H26M74 31V20H69",i.rim,5)


def filelight(i):
    i.dot(48,48,39,"steel",i.rim)
    for r, width in ((32,10),(19,12)):
        for angle,c in ((0,"#ec5655"),(90,"#feb832"),(180,"#30af78"),(270,"#358ded")):
            with i.group(f"rotate({angle + (20 if r==19 else 0)} 48 48)"):
                i.line(f"M48 {48-r}A{r} {r} 0 0 1 {48+r-2} {48-r*.34}",c,width)
    i.dot(48,48,10,"navy")


def connect(i):
    with i.group(TILT):
        i.rect(6,14,72,53,4,"steel",i.rim)
        i.rect(11,19,62,43,3,"blue")
        i.line("M20 74H54",i.rim,6)
    i.rect(54,24,33,64,5,"navy",i.rim)
    i.rect(58,29,25,48,2,"aqua")
    i.dot(70.5,82,2,"#fff")
    i.line("M28 34Q47 15 66 34M36 42Q47 31 58 42","#edffff",5)
    i.dot(47,50,3,"#fff")


def kfind(i):
    with i.group(TILT):
        i.path("M7 20H32L40 28H75V76H7Z","blue",i.blue)
        i.rect(10,32,69,44,5,"blue",i.blue)
        i.glint("M13 68V39Q13 34 19 34H74")
    i.line("M61 61L83 83",i.rim,14)
    i.line("M61 61L83 83","#18283c",9)
    i.dot(48,47,24,"steel",i.rim)
    i.dot(48,47,18,"aqua",i.rim)
    i.glint("M34 49Q32 36 47 33")


def kwrite(i):
    with i.group(TILT):
        i.rect(12,9,65,75,5,"steel",i.rim)
        i.rect(16,12,65,73,4,"page",i.rim)
        i.rect(16,12,65,16,3,"sun")
        i.line("M27 42H63M27 54H57M27 66H38","#50789c",4)
        for x in (28,46,64):
            i.line(f"M{x} 8V19",i.rim,4)
    i.path("M45 76L50 58L78 23L90 33L60 69Z","blue",i.rim)
    i.path("M45 76L50 58L60 69Z","steel",i.rim)


def pen(i):
    i.path("M14 75L36 53L51 68L29 90L11 91Z","navy",i.rim)
    i.path("M11 91L14 74L28 87Z","sun")
    i.line("M39 64L79 14",i.rim,15)
    i.line("M39 64L79 14","sun",10)
    i.line("M35 64L44 53","steel",14)


def krita(i):
    i.dot(48,47,40,"purple",i.rim)
    i.path("M8 47A40 40 0 0 1 85 32L47 47Z","aqua")
    i.path("M48 47L85 32Q97 66 63 84Z","fire")
    i.dot(48,47,18,"page")
    pen(i)


def gimp(i):
    i.path("M7 30Q44 55 77 13Q85 54 68 67Q46 85 17 58Z","steel",i.rim,2)
    i.path("M24 49Q38 33 59 42Q73 56 55 65Q35 71 24 49","navy")
    i.dot(23,36,13,"page",i.rim)
    i.dot(44,32,16,"page",i.rim)
    i.dot(20,37,5,"#1b2432")
    i.dot(40,34,7,"#1b2432")
    i.dot(13,52,10,"navy")
    i.dot(10,49,3,"#c0e0ff")
    i.line("M40 56L80 78","#995021",7)
    i.line("M66 70L76 76","steel",10)
    i.path("M73 80Q77 64 92 81L91 89Q88 83 73 80","orange",i.rim)


def inkscape(i):
    i.path("M48 6L91 52Q94 58 87 61L71 67L77 72H69L62 70L48 83L40 76L18 76L25 70L6 61Q1 56 8 51Z","navy",i.rim)
    i.path("M21 43L48 13L75 43L55 32L48 41L40 31Z","page")
    i.path("M11 57L31 50L19 58L44 54L28 65Z","#f8fbff")
    i.dot(55,84,3.6,"navy",i.rim)


def blender(i):
    i.path("M34 12Q37 5 43 9L79 32Q93 41 91 56Q88 80 61 84Q39 87 24 64"
           "L13 73Q5 78 3 68Q2 65 7 60L29 40H10Q2 39 7 31L13 28H48L35 18Z","orange","#c3541c")
    i.dot(58,55,22,"page")
    i.dot(58,55,15,"blue")
    i.glint("M45 55Q48 42 60 43")


def obs(i):
    i.dot(48,48,42,"navy",i.rim,2)
    i.dot(48,48,37,"#161a22","#4a5667",1.3)
    for a in range(0,360,120):
        with i.group(f"rotate({a} 48 48)"):
            i.path("M21 43C24 10 69 10 71 41C64 26 44 26 40 42C37 52 43 58 48 61C34 62 24 55 21 43","steel")


def steam(i):
    i.dot(48,48,42,"ocean",i.rim)
    i.line("M6 56L36 68L60 37","#eef8ff",11)
    i.dot(37,67,13,"page")
    i.dot(37,67,9,"navy")
    i.dot(61,36,19,"page")
    i.dot(61,36,14,"navy")
    i.dot(61,36,10,"none","#edf8ff",2.5)
    i.line("M7 56L37 67","#fff",9)


def codex(i):
    # Terminal prompt inset in a rounded blue cloud.
    i.path("M20 75C-2 72 -1 42 17 35C19 7 60 2 70 29C97 26 101 70 74 75Q48 88 20 75Z","blue",i.rim)
    i.glint("M8 51Q11 39 21 38Q25 12 51 18")
    i.line("M29 38L42 49L29 60M50 61H66","#f6fcff",6.5)


def zed(i):
    i.rect(9,9,78,78,12,"steel",i.rim)
    i.rect(13,13,70,70,9,"navy")
    i.line("M23 27H65L25 67H71M23 38H38M58 56H71","#eef6ff",6)


def kdev(i):
    with i.group(TILT):
        i.rect(6,12,84,72,9,"blue",i.rim)
        i.glint("M10 57V24Q10 16 20 16H76")
        i.line("M30 33L16 48L30 63M66 33L80 48L66 63M54 26L42 70","#f3faff",6)


def git(i):
    i.path("M5 48L48 5L91 48L48 91Z","orange","#bb4217")
    i.line("M32 22L67 57M48 38V70","#fff",6)
    for x,y in ((48,38),(48,69),(68,57)):
        i.dot(x,y,7,"#fff")


def cloud(i):
    i.path("M9 59Q10 39 26 41C36 7 78 13 80 46L75 64H6Z","orange","#c95c21")
    i.path("M70 63L82 43Q94 45 93 63Z","sun")
    i.line("M10 70H87","#f28d1a",5)


def python(i):
    for rot, color in [(0,"blue"),(180,"sun")]:
        with i.group(f"rotate({rot} 48 48)"):
            i.path("M28 24Q28 8 46 8Q66 8 66 20V35Q66 46 55 46H39Q25 46 25 60V68H18Q5 68 5 48Q5 30 19 30H48V26H28Z", color,i.rim,1)
            i.dot(37,18,3,"#fff")


APPLICATIONS = {
    "android-studio studio android-studio-canary com.google.AndroidStudio": android,
    "QtProject-qtcreator qtcreator org.qt-project.qtcreator org.qt.Project.QtCreator": qt,
    "pgadmin4 pgadmin pgAdmin4 org.pgadmin.pgadmin4": pgadmin,
    "qgis qgis-icon org.qgis.qgis": qgis,
    "keepassxc keepassxc-dark org.keepassxc.KeePassXC": keepass,
    "bitwarden com.bitwarden.desktop Bitwarden": shield,
    "lastpass LastPass com.lastpass.LastPass": lastpass,
    "virtualbox virtualbox-vm VBox org.virtualbox.VirtualBox": virtualbox,
    "remmina org.remmina.Remmina": remmina,
    "filelight org.kde.filelight": filelight,
    "kdeconnect kdeconnect-indicator org.kde.kdeconnect.app org.kde.kdeconnect": connect,
    "kfind org.kde.kfind": kfind,
    "kwrite org.kde.kwrite": kwrite,
    "krita org.kde.krita": krita,
    "gimp gimp-3.0 org.gimp.GIMP": gimp,
    "inkscape org.inkscape.Inkscape": inkscape,
    "blender org.blender.Blender": blender,
    "com.obsproject.Studio obs obs-studio": obs,
    "steam com.valvesoftware.Steam steam-native": steam,
    "codex openai-codex com.openai.codex com.openai.Codex": codex,
    "zed zeditor dev.zed.Zed": zed,
    "kdevelop org.kde.kdevelop": kdev,
    "git git-gui gitg org.gnome.gitg": git,
    "cloudflare-warp warp-taskbar com.cloudflare.Warp": cloud,
    "python python3 idle idle3": python,
}
