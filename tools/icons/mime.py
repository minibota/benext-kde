"""File-type emblems on folded sheets. All lettering is stroked vector artwork."""
from functools import partial

# A 6 × 8 grid makes the badges independent of fonts available in the compositor.
LETTERS = {
    "A":"M0 8L3 0L6 8M1.2 5H4.8", "B":"M0 0H3.5Q6 0 6 2T3.5 4H0M3.5 4Q6 4 6 6T3.5 8H0V0",
    "C":"M6 1Q5 0 3 0Q0 0 0 4T3 8Q5 8 6 7", "D":"M0 0H2Q6 0 6 4T2 8H0Z",
    "E":"M6 0H0V8H6M0 4H5", "F":"M6 0H0V8M0 4H5", "G":"M6 1Q5 0 3 0Q0 0 0 4T3 8H6V4H4",
    "H":"M0 0V8M0 4H6M6 0V8", "I":"M1 0H5M3 0V8M1 8H5", "J":"M1 0H5V6Q5 8 2.5 8T0 6",
    "K":"M0 0V8M0 5L6 0M2.5 3L6 8", "L":"M0 0V8H6", "M":"M0 8V0L3 5L6 0V8",
    "N":"M0 8V0L6 8V0", "O":"M3 0Q0 0 0 4T3 8T6 4T3 0Z", "P":"M0 8V0H3.5Q6 0 6 2.2T3.5 4.5H0",
    "Q":"M3 0Q0 0 0 4T3 8T6 4T3 0ZM3.7 5.7L6.5 8.5", "R":"M0 8V0H3.5Q6 0 6 2.2T3.5 4.5H0M3 4.5L6 8",
    "S":"M6 1Q5 0 3 0Q0 0 0 2Q0 3.2 3 4Q6 4.8 6 6Q6 8 3 8Q1 8 0 7", "T":"M0 0H6M3 0V8",
    "U":"M0 0V5Q0 8 3 8T6 5V0", "V":"M0 0L3 8L6 0", "W":"M0 0L1 8L3 4L5 8L6 0",
    "X":"M0 0L6 8M0 8L6 0", "Y":"M0 0L3 4L6 0M3 4V8", "Z":"M0 0H6L0 8H6",
    "+":"M0 4H6M3 1V7", "7":"M0 0H6L2 8", "3":"M0 0H6L2.5 3.5Q6 3.5 6 6Q6 8 3 8H0",
    "4":"M4 0L0 5H6M5 2V8", "#":"M2 0L1 8M5 0L4 8M0 3H6M0 5.5H6",
}

TONES = {
    "red":"#bf223c", "orange":"#bc420f", "amber":"#9d510e", "indigo":"#434ebc",
    "blue":"#1261b8", "aqua":"#007699", "navy":"#324561", "mint":"#007769",
    "green":"#147848", "purple":"#8636be", "ocean":"#3133af", "sun":"#975b04",
}


def letters(i, text, x, y, w, h, color, weight=1.5):
    advance = 9
    span = len(text) * advance - 3
    with i.group(f"translate({x} {y}) scale({w/span:.4f} {h/8:.4f}) translate({-span/2} -4)"):
        for n, letter in enumerate(text):
            with i.group(f"translate({advance*n} 0)"):
                i.line(LETTERS[letter], color, weight)


def mark(i, glyph, label, colour):
    """Draw the file glyph inside a 48 × 40 rectangle."""
    ink = TONES[colour]
    small = i.compact
    if glyph == "lines":
        i.line("M4 6H44M4 18H39M4 30H28", ink, 5.5)
    elif glyph == "word":
        i.line("M0 5H19M0 16H13M0 27H18M1 38H42", "#7296c2", 4)
        letters(i, "W" if label == "DOC" else "T", 33, 17, 21, 25, ink, 1.65)
    elif glyph == "pdf":
        i.line("M8 36C13 39 36-2 23 2C14 6 33 37 44 29C53 17 1 21 5 35Q6 37 8 36", ink, 4)
    elif glyph == "table":
        i.rect(1, 1, 46, 38, 3, colour, ink)
        i.line("M2 13H46M2 26H46M16 13V38M32 13V38", "#f7fff0", 3 if small else 2.4)
        i.rect(20, 17, 8, 6, 1, "#ffff8d")
    elif glyph == "slides":
        i.rect(1, 2, 46, 29, 3, colour, ink)
        i.line("M8 23L17 14L26 19L38 8", "#ffffed", 4)
        i.line("M24 32V39M15 39H33", ink, 3.5)
    elif glyph == "database":
        i.path("M4 8H44V32C44 42 4 42 4 32Z", colour, ink)
        i.line("M4 15C4 25 44 25 44 15M4 24C4 34 44 34 44 24", "#fff", 2.6)
        i.path("M4 8C4-1 44-1 44 8S4 17 4 8", "page", ink)
    elif glyph == "drawing":
        i.dot(17, 16, 15, colour, ink)
        i.rect(20, 15, 25, 23, 2, "page", ink, 3.5)
        i.path("M25 33L33 21L41 33Z", "#ca6805")
    elif glyph == "formula":
        i.line("M1 18H8L15 37L24 3H46", ink, 5)
        i.line("M29 15L43 31M43 15L29 31", ink, 4)
    elif glyph == "extension":
        i.path("M4 10H15C9-2 33-2 27 10H37V20C49 14 49 36 37 30V39H26"
               "C32 27 10 27 16 39H4V29C16 35 16 13 4 19Z", colour, ink)
    elif glyph == "data":
        i.line("M17 2H13Q9 2 9 10V13L3 20L9 27V30Q9 38 13 38H17"
               "M31 2H35Q39 2 39 10V13L45 20L39 27V30Q39 38 35 38H31", ink, 4.6)
        i.dot(24, 14, 3.1, ink)
        i.dot(24, 26, 3.1, ink)
    elif glyph == "markup":
        i.line("M12 8L1 20L12 32M36 8L47 20L36 32M29 2L19 38", ink, 5.5)
    elif glyph == "shell":
        i.rect(0, 0, 48, 40, 4, "navy")
        i.line("M8 9L19 20L8 30", "#fff", 4.4)
        i.line("M25 31H39", "#63fcd6", 4)
    elif glyph == "python":
        i.path("M10 31H7C-2 31-2 10 7 10H23V8H13V5C13-2 35-2 35 5V13Q35 19 29 19H17Q10 19 10 26Z", "blue")
        i.path("M38 9H41C50 9 50 30 41 30H25V32H35V35C35 42 13 42 13 35V27Q13 21 19 21H31Q38 21 38 14Z", "sun")
        i.dot(19, 5, 1.9, "#fff")
        i.dot(29, 35, 1.9, "#786024")
    elif glyph == "coffee":
        i.path("M4 15H36V22Q36 35 20 35Q4 35 4 22Z", "red", ink)
        i.line("M37 18H40Q49 18 42 25L35 28", ink, 3)
        i.line("M3 38H39M15 10Q11 7 17 1M23 10Q19 7 25 1", "#1168ad", 3.2)
    elif glyph == "md":
        i.line("M2 32V8L13 22L24 8V32M37 8V32M30 25L37 32L44 25", ink, 5)
    elif glyph == "photo":
        i.rect(0, 0, 48, 40, 3, "aqua", ink)
        i.dot(35, 11, 6, "#ffe06c")
        i.path("M2 36L15 14L27 29L35 20L46 36Z", "#efffff")
        i.path("M3 36L15 22L28 36Z", "#82eea0")
    elif glyph == "vector":
        i.line("M6 8Q25 52 42 8", ink, 4)
        i.rect(1, 3, 10, 10, 1, "sun", ink)
        i.rect(37, 3, 10, 10, 1, "sun", ink)
        i.dot(24, 30, 7, "blue", "#18509d")
    elif glyph == "music":
        i.path("M12 7L42 1V30C42 39 26 41 26 33C26 27 33 25 37 26V11L17 15V33C17 42 1 43 1 35C1 30 7 28 12 29Z", colour, ink)
    elif glyph == "movie":
        i.rect(0, 1, 48, 38, 3, colour, ink)
        i.path("M17 8L36 20L17 32Z", "#fff")
        if not small:
            for x in (3, 41):
                for y in (5, 14, 23, 32):
                    i.rect(x, y, 4, 4, 1, "#fff")
    elif glyph == "zipper":
        i.rect(14, -2, 20, 43, 2, "navy")
        for j in range(5):
            i.rect(16 + j%2*8, -1+j*5, 8, 4, 1, "#f4e3bf")
        i.rect(13, 23, 22, 16, 3, "sun", "#935b0c")
        i.rect(18, 30, 12, 5, 1, ink)
    elif glyph == "package":
        i.path("M2 9L24 1L46 9V31L24 39L2 31Z", "amber", "#9d510e")
        i.path("M2 9L24 17V39L2 31Z", "#bc631b")
        i.path("M2 9L24 1L46 9L24 17Z", "#ffcb6e")
        i.path("M8 6L17 3L38 11V23L30 26V14Z", "navy")
    elif glyph == "mail":
        i.rect(0, 4, 48, 32, 3, "page", ink)
        i.line("M2 7L24 23L46 7", ink, 4)
    elif glyph == "calendar":
        i.rect(2, 3, 44, 36, 4, "page", ink)
        i.rect(2, 3, 44, 10, 2, colour, ink)
        i.line("M12 1V8M35 1V8", "#294360", 4)
        for x in (9, 20, 31):
            for y in (18, 28):
                i.rect(x, y, 7, 6, 1, ink)
    elif glyph == "lock":
        i.line("M12 22V12A12 12 0 0 1 36 12V22", "#334967", 5)
        i.rect(5, 15, 38, 24, 4, colour, ink)
        i.dot(24, 25, 4, "#201f38")
        i.line("M24 25V32", "#201f38", 3.5)
    elif glyph == "play":
        i.dot(24, 20, 20, colour, ink)
        i.path("M18 10L35 20L18 30Z", "#fff")
    elif glyph == "disc":
        i.dot(24, 20, 20, "steel", ink)
        i.path("M24 20L8 9Q14 2 24 1ZM24 20L40 31Q35 39 24 39Z", colour)
        i.dot(24, 20, 6, "#fff", ink)
    elif glyph == "book":
        i.rect(8, 0, 33, 40, 3, colour, ink)
        i.line("M15 2V38", "#fff8d3", 3)
        i.path("M25 0H34V20L29 16L25 20Z", "sun")
    elif glyph == "map":
        i.path("M0 9L16 2L32 9L48 2V32L32 39L16 32L0 39Z", "green", ink)
        i.path("M16 2L32 9V39L16 32Z", "mint")
        i.line("M3 25L16 19L32 26L45 15", "#fff", 3)
        i.path("M24 25C21 19 4 3 24 0C44 3 27 19 24 25Z", "red", "#af2344", 1)
        i.dot(24, 9, 4, "#fff")
    elif glyph == "binary":
        i.line("M7 4V17M40 23V36M24 23V36", ink, 4)
        for x,y in ((19,4),(34,4),(3,23)):
            i.rect(x, y, 9, 13, 4, "none", ink, 4)
    elif glyph == "gear":
        for angle in range(0, 180, 45):
            with i.group(f"rotate({angle} 24 20)"):
                i.line("M24 3V37", ink, 7)
        i.dot(24, 20, 15, colour, ink)
        i.dot(24, 20, 7, "#fff")
    elif glyph == "font":
        letters(i, "A", 23, 19, 32, 31, ink, 1.15)
        i.line("M2 35H16M31 35H46", ink, 4)
    elif glyph == "generic":
        i.line("M18 5H34L42 13V33H18Z", ink, 3.5)
        i.line("M12 10V38H37", ink, 3.5)
    elif glyph == "letters":
        letters(i, label, 24, 20, 40 if len(label)>1 else 24,
                22 if len(label)>2 else 28, ink, 1.62)
    else:
        raise ValueError(glyph)


def sheet(i, label, glyph, colour):
    # The spine, folded corner and baseline share the tilt of Beryllium folders.
    edge = TONES[colour]
    with i.group("matrix(1 -.105 0 1 0 5)"):
        i.path("M13 81V11Q13 5 20 5H57L78 25V82Q78 88 71 88H20Q13 88 13 81Z", colour, i.rim)
        i.path("M18 83V13Q18 7 24 7H58L81 29V83Q81 89 75 89H24Q18 89 18 83Z", "page", i.border)
        i.glint("M20 30V13Q20 9 25 9H54")
        i.path("M58 7V23Q58 29 64 29H81Z", colour, edge)
        if not i.compact:
            i.line("M25 16H47", edge, 3.4)
            i.line("M25 22H37", edge, 2.6, .5)
        if glyph == "letters" and not i.compact:
            # Short center mark, full extension in the projecting badge.
            with i.group("translate(25 30) scale(.99 .76)"):
                mark(i, "markup", label, colour)
        else:
            placement = "translate(23 31) scale(1.11 1.19)" if i.compact else "translate(28 29) scale(.91 .77)"
            with i.group(placement):
                mark(i, glyph, label, colour)
        if i.compact:
            i.rect(19, 80, 61, 8, 2, colour)
        else:
            width = max(38, len(label)*12+14)
            start = 85-width
            i.rect(start, 64, width, 22, 4, "#192c47", "", None, .18)
            i.rect(start, 62, width, 22, 4, edge, edge, 1)
            i.glint(f"M{start+4} 63.5H81")
            letters(i, label, start + width/2, 73.5, len(label)*11-4, 12.5, "#ffffff")


def filetype(label, glyph, colour):
    return partial(sheet, label=label, glyph=glyph, colour=colour)


MIMETYPES = {
    "text-plain text-x-generic text-x-readme text-x-log text-x-changelog text-x-generic-template text-x-authors text-x-copying text-x-credits": filetype("TXT", "lines", "navy"),
    "application-pdf application-x-pdf application-x-gzpdf application-x-bzpdf application-x-xzpdf application-x-lzpdf": filetype("PDF", "pdf", "red"),
    "application-msword application-msword-template application-vnd.ms-word application-vnd.openxmlformats-officedocument.wordprocessingml.document application-vnd.openxmlformats-officedocument.wordprocessingml.template application-vnd.ms-word.document.macroenabled.12": filetype("DOC", "word", "blue"),
    "application-vnd.ms-excel application-vnd.openxmlformats-officedocument.spreadsheetml.sheet application-vnd.openxmlformats-officedocument.spreadsheetml.template application-vnd.ms-excel.sheet.macroenabled.12 application-vnd.ms-excel.sheet.binary.macroenabled.12": filetype("XLS", "table", "green"),
    "application-vnd.ms-powerpoint application-vnd.openxmlformats-officedocument.presentationml.presentation application-vnd.openxmlformats-officedocument.presentationml.slide application-vnd.openxmlformats-officedocument.presentationml.slideshow application-vnd.openxmlformats-officedocument.presentationml.template application-vnd.ms-powerpoint.presentation.macroenabled.12": filetype("PPT", "slides", "orange"),
    "application-vnd.oasis.opendocument.text application-vnd.oasis.opendocument.text-template application-vnd.oasis.opendocument.text-master application-vnd.oasis.opendocument.text-flat-xml x-office-document application-x-abiword application-sxw": filetype("ODT", "word", "aqua"),
    "application-vnd.oasis.opendocument.spreadsheet application-vnd.oasis.opendocument.spreadsheet-template application-vnd.oasis.opendocument.spreadsheet-flat-xml x-office-spreadsheet application-x-gnumeric": filetype("ODS", "table", "mint"),
    "application-vnd.oasis.opendocument.presentation application-vnd.oasis.opendocument.presentation-template application-vnd.oasis.opendocument.presentation-flat-xml x-office-presentation": filetype("ODP", "slides", "amber"),
    "application-vnd.oasis.opendocument.graphics application-vnd.oasis.opendocument.graphics-template application-vnd.oasis.opendocument.graphics-flat-xml x-office-drawing": filetype("ODG", "drawing", "sun"),
    "application-vnd.oasis.opendocument.database application-vnd.sun.xml.base x-office-database": filetype("ODB", "database", "purple"),
    "application-vnd.oasis.opendocument.formula application-vnd.oasis.opendocument.formula-template x-office-formula": filetype("ODF", "formula", "navy"),
    "application-vnd.openofficeorg.extension": filetype("OXT", "extension", "ocean"),
    "application-rtf text-rtf": filetype("RTF", "lines", "indigo"),
    "text-csv text-x-csv text-tab-separated-values": filetype("CSV", "table", "aqua"),
    "text-markdown text-x-markdown text-x-rst": filetype("MD", "md", "navy"),
    "application-json text-json application-json5 application-schema+json application-ld+json application-json-patch+json": filetype("JSON", "data", "amber"),
    "application-geo+json application-geopackage+sqlite3 application-vnd.google-earth.kml+xml application-vnd.google-earth.kmz application-gpx+xml": filetype("GEO", "map", "green"),
    "application-sql text-x-sql text-sql": filetype("SQL", "database", "blue"),
    "application-vnd.sqlite3 application-x-sqlite2 application-x-sqlite3 application-x-sqlite application-vnd.ms-access": filetype("DB", "database", "indigo"),
    "application-yaml application-x-yaml text-yaml text-x-yaml": filetype("YML", "lines", "purple"),
    "application-xml text-xml application-xhtml+xml text-x-opml+xml text-x-maven+xml": filetype("XML", "markup", "indigo"),
    "text-html application-x-mimearchive": filetype("HTML", "markup", "orange"),
    "text-css text-x-scss text-x-sass text-x-less": filetype("CSS", "data", "blue"),
    "text-x-python text-x-python3 application-x-python-bytecode application-x-ipynb+json": filetype("PY", "python", "blue"),
    "text-x-java application-x-java application-x-java-applet": filetype("JAVA", "coffee", "red"),
    "application-java-archive application-x-jar application-x-java-archive": filetype("JAR", "zipper", "red"),
    "text-x-c++src text-x-c++hdr text-x-objc++src": filetype("C++", "letters", "blue"),
    "text-x-csrc text-x-chdr text-x-objcsrc": filetype("C", "letters", "aqua"),
    "text-x-csharp": filetype("C#", "letters", "purple"),
    "text-x-go": filetype("GO", "letters", "aqua"),
    "text-x-rust text-rust": filetype("RS", "letters", "orange"),
    "text-x-ruby application-x-ruby": filetype("RB", "letters", "red"),
    "text-x-php application-x-php": filetype("PHP", "letters", "indigo"),
    "text-javascript application-javascript application-x-javascript text-x-javascript text-jsx": filetype("JS", "letters", "sun"),
    "text-typescript application-typescript text-x-typescript text-tsx": filetype("TS", "letters", "blue"),
    "text-x-kotlin application-x-kotlin": filetype("KT", "letters", "purple"),
    "text-x-qml text-x-qmltypes": filetype("QML", "letters", "green"),
    "text-x-sh text-x-script application-x-shellscript application-x-executable-script text-x-shellscript application-x-powershell": filetype("SH", "shell", "mint"),
    "text-x-source text-x-cmake text-x-makefile text-x-patch text-x-diff": filetype("CODE", "markup", "navy"),
    "text-x-extension-ini text-x-ini application-x-desktop application-toml text-x-toml text-x-dockerfile text-x-config": filetype("CFG", "gear", "navy"),
    "application-zip application-x-zip application-x-zip-compressed": filetype("ZIP", "zipper", "amber"),
    "application-x-7z-compressed": filetype("7Z", "zipper", "navy"),
    "application-vnd.rar application-x-rar application-x-rar-compressed": filetype("RAR", "zipper", "purple"),
    "application-x-tar application-x-compressed-tar application-x-bzip-compressed-tar application-x-lzma-compressed-tar application-x-xz-compressed-tar application-x-zstd-compressed-tar": filetype("TAR", "zipper", "mint"),
    "application-gzip application-x-gzip": filetype("GZ", "zipper", "blue"),
    "application-x-generic-archive package-x-generic application-x-archive application-x-bzip application-x-xz application-zstd application-x-compress application-x-lzma application-x-lz4": filetype("ARC", "zipper", "indigo"),
    "application-x-rpm application-x-source-rpm": filetype("RPM", "package", "red"),
    "application-vnd.debian.binary-package application-x-deb": filetype("DEB", "package", "purple"),
    "application-vnd.flatpak application-vnd.flatpak.ref application-vnd.flatpak.repo application-vnd.android.package-archive android-package-archive": filetype("PKG", "package", "blue"),
    "application-x-executable application-x-pie-executable application-vnd.appimage application-x-iso9660-appimage application-x-ms-dos-executable application-x-msdownload": filetype("RUN", "play", "mint"),
    "application-octet-stream application-x-sharedlib application-x-object application-x-binary": filetype("BIN", "binary", "navy"),
    "application-x-cd-image application-x-iso application-x-raw-disk-image application-x-compressed-iso application-vnd.efi.iso application-x-apple-diskimage application-x-qemu-disk": filetype("ISO", "disc", "aqua"),
    "image-png image-apng": filetype("PNG", "photo", "blue"),
    "image-jpeg image-jpg image-jp2": filetype("JPG", "photo", "orange"),
    "image-gif": filetype("GIF", "movie", "purple"),
    "image-webp": filetype("WEBP", "photo", "green"),
    "image-svg+xml image-svg+xml-compressed image-svg": filetype("SVG", "vector", "amber"),
    "image-x-generic image-bmp image-tiff image-x-icon image-heif image-avif image-x-xpixmap image-x-eps image-x-xcf application-x-krita image-vnd.adobe.photoshop": filetype("IMG", "photo", "mint"),
    "audio-mpeg audio-mp3": filetype("MP3", "music", "purple"),
    "audio-x-generic audio-ogg audio-flac audio-x-wav audio-wav audio-x-vorbis+ogg audio-x-opus+ogg audio-aac audio-mp4 audio-x-m4a audio-midi application-ogg": filetype("AUD", "music", "indigo"),
    "video-mp4 video-x-m4v": filetype("MP4", "movie", "blue"),
    "video-x-generic video-webm video-mpeg video-x-matroska video-quicktime video-x-msvideo video-x-ms-wmv video-ogg video-x-theora+ogg": filetype("VID", "movie", "navy"),
    "font-x-generic font-ttf font-otf font-collection font-woff font-woff2 application-x-font-ttf application-x-font-otf application-x-font-type1 application-font-woff": filetype("FONT", "font", "indigo"),
    "application-epub+zip application-x-mobipocket-ebook application-x-fictionbook+xml": filetype("BOOK", "book", "purple"),
    "message-rfc822 message-news application-mbox application-msoutlook": filetype("MAIL", "mail", "blue"),
    "text-calendar x-office-calendar": filetype("ICS", "calendar", "red"),
    "application-pgp-encrypted application-pgp application-x-pem-key application-pkcs12 application-x-pkcs12 application-pgp-keys application-pkix-cert application-certificate": filetype("KEY", "lock", "amber"),
    "unknown application-x-generic": filetype("FILE", "generic", "navy"),
}
