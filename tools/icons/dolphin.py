"""Special folders and overlays for KDE file views.

The file manager supplies placement, selection and version-control state.
Badges deliberately have opaque backing so they remain visible over previews.
"""
from pathlib import Path
from runpy import run_path

# Reuse the two-size Beryllium folder template. Artwork lives on its 40-unit
# sloping front cover. Keep the paths usable as monochrome sidebar symbols too.
_FOLDER_ROWS = {
    "folder-database folder-sql": (
        "Bases de datos", "#75f3e7",
        "M5 9C5 0 35 0 35 9S5 18 5 9ZM5 15Q20 24 35 15V22Q20 31 5 22ZM5 27Q20 36 35 27V33Q20 42 5 33Z"),
    "folder-build": (
        "Compilación", "#ffcb54",
        "M21 5L27 2L38 13L33 18L29 14L10 36Q8 38 6 36L3 33Q1 31 4 28L24 10L20 6Z M9 7L14 3L19 8L14 13Z"),
    "folder-docker": (
        "Contenedores", "#a3f7ff",
        "M2 19H29Q32 17 31 11Q36 12 36 17H40Q39 21 34 22Q29 36 16 36Q3 36 2 19Z M7 12H13V17H7Z "
        "M15 12H21V17H15Z M23 12H29V17H23Z M15 4H21V10H15Z M11 25A2 2 0 1 0 7 25A2 2 0 1 0 11 25Z"),
    "folder-archive folder-tar folder-compressed": (
        "Archivos comprimidos", "#ffcc58",
        "M10 1H20V6H10Z M20 6H30V11H20Z M10 11H20V16H10Z M20 16H30V21H20Z M12 21H24L29 35"
        "Q29 38 26 38H10Q7 38 7 35Z M15 28L14 33H22L21 28Z"),
    "folder-backup folder-backups": (
        "Copias de seguridad", "#95f7cd",
        "M5 13A17 17 0 1 1 3 25H9A11 11 0 1 0 11 15L17 14L10 22L0 15L4 15Z "
        "M18 11H23V19L29 23L26 27L18 22Z"),
    "folder-design folder-drawing folder-paint": (
        "Diseño", "#ffbf82",
        "M4 35L6 25L27 4Q29 1 32 4L37 9Q39 11 36 14L15 35L5 37Z M11 26L15 30L29 16L25 12Z"),
    "folder-notes folder-log": (
        "Notas", "#ffeb92",
        "M5 6H35V26L24 37H5Z M10 13H29V17H10Z M10 21H24V25H10Z M24 26V33L31 26Z"),
    "folder-book folder-library folder-books": (
        "Libros", "#b8fbf2",
        "M1 6Q10 3 18 8V35Q10 30 1 33Z M22 8Q30 3 39 6V33Q30 30 22 35Z"),
    "folder-mail": (
        "Correo", "#ffe29a",
        "M2 8H38V33H2Z M5 11L20 23L35 11V16L20 29L5 16Z"),
    "folder-chart folder-calculate": (
        "Gráficos", "#8cf693",
        "M3 19H12V36H3Z M16 11H25V36H16Z M29 3H38V36H29Z"),
    "folder-table folder-spreadsheet": (
        "Hojas de cálculo", "#a5ff9b",
        "M3 4H37V36H3Z M8 13H17V20H8Z M22 13H32V20H22Z M8 24H17V31H8Z M22 24H32V31H22Z"),
    "folder-presentation": (
        "Presentaciones", "#ffc794",
        "M2 4H38V26H22V30L30 35L27 39L20 34L13 39L10 35L18 30V26H2Z M16 8V22L28 15Z"),
    "folder-nextcloud folder-owncloud": (
        "Nextcloud", "#e7fcff",
        "M13 16A8 8 0 0 1 27 16H29A6 6 0 1 1 29 23H27A8 8 0 0 1 13 23H11A6 6 0 1 1 11 16Z "
        "M24 19.5A4 4 0 1 1 16 19.5A4 4 0 1 1 24 19.5Z M8 19.5A2 2 0 1 1 4 19.5A2 2 0 1 1 8 19.5Z "
        "M36 19.5A2 2 0 1 1 32 19.5A2 2 0 1 1 36 19.5Z"),
    "folder-gdrive folder-google-drive": (
        "Google Drive", "#b7ff99",
        "M14 4H26L40 27L34 36H6L0 27Z M14 24H26L20 14Z"),
    "folder-dropbox": (
        "Dropbox", "#eef9ff",
        "M0 10L10 3L20 10L10 17Z M20 10L30 3L40 10L30 17Z M0 24L10 17L20 24L10 31Z "
        "M20 24L30 17L40 24L30 31Z M11 33L20 27L29 33L20 39Z"),
    "folder-onedrive": (
        "OneDrive", "#a8e8ff",
        "M2 21Q3 13 11 13Q20 0 31 11L19 18L11 14Z M3 25L11 18L20 23L33 15Q40 16 39 24Q39 31 31 32H9Q1 32 3 25Z"),
    "folder-stash": (
        "Selección temporal", "#ffce45",
        "M2 6H17V11H7V30H17V35H2Z M38 6H23V11H33V30H23V35H38Z M10 21L14 17L18 21L27 12L31 16L18 29Z"),
    "folder-temp folder-temporary": (
        "Temporales", "#ffde8a",
        "M7 3H33V8H30V14L24 20L30 26V32H33V37H7V32H10V26L16 20L10 14V8H7Z M15 8V12L20 17L25 12V8Z M15 28V32H25V28L20 23Z"),
    "folder-saved-search folder-saved-search-symbolic folder-search": (
        "Búsquedas guardadas", "#ddf7ff",
        "M25 29A15 15 0 1 1 30 24L39 33L34 38Z M26 16A9 9 0 1 0 8 16A9 9 0 1 0 26 16Z"),
    "folder-root": (
        "Raíz", "#ffd45c",
        "M10 2H16L15 10H25L26 2H32L31 10H38V16H30L29 24H36V30H28L27 38H21L22 30H12L11 38H5L6 30H1V24H7L8 16H3V10H9Z "
        "M14 16L13 24H23L24 16Z"),
    "folder-decrypted folder-unlocked": (
        "Sin cifrar", "#9dffbd",
        "M5 36V17H10V12A10 10 0 0 1 30 12H25A5 5 0 0 0 15 12V17H35V36Z M18 32H22V28A3.5 3.5 0 1 0 18 28Z"),
    "folder-important folder-red": (
        "Importante", "#ff9286",
        "M18 3Q20 0 22 3L39 33Q40 36 37 36H3Q0 36 1 33Z M17 12H23L22 24H18Z M23 30A3 3 0 1 0 17 30A3 3 0 1 0 23 30Z"),
    "folder-trash": (
        "Papelera", "#ffd9b0",
        "M5 8H14V3H26V8H35V13H5Z M8 16H32L30 37H10Z M14 19L15 33H18V19Z M22 19V33H25L26 19Z"),
    "folder-html folder_html": (
        "Web", "#aafcff",
        "M38 20A18 18 0 1 1 2 20A18 18 0 1 1 38 20Z M7 18H12L14 9Q9 11 7 18Z M7 22Q9 29 14 31L12 22Z "
        "M17 18H23Q22 10 20 7Q18 10 17 18Z M17 22Q18 30 20 33Q22 30 23 22Z M28 18H33Q31 11 26 9Z M28 22L26 31Q31 29 33 22Z"),
    "folder-package folder-flatpak folder-appimage folder-snap folder-rpm folder-deb": (
        "Paquetes", "#f7c28a",
        "M3 11L20 3L37 11L20 19Z M3 16L18 23V38L3 30Z M22 23L37 16V30L22 38Z"),
    "folder-games": (
        "Juegos", "#e3c2ff",
        "M4 13Q7 5 16 10H24Q33 5 36 13L40 30Q39 38 30 31L26 27H14L10 31Q1 38 0 30Z "
        "M10 13V17H6V21H10V25H14V21H18V17H14V13Z M29 20A2.5 2.5 0 1 1 24 20A2.5 2.5 0 1 1 29 20Z "
        "M34 16A2.5 2.5 0 1 1 29 16A2.5 2.5 0 1 1 34 16Z"),
    "folder-activities": (
        "Actividades", "#b9f4ff",
        "M3 3H18V18H3Z M22 3H37V18H22Z M3 22H18V37H3Z M22 22H37V37H22Z"),
    "folder-android": (
        "Android", "#a8fa60",
        "M2 29Q2 19 9 14L5 7L9 5L13 12Q20 9 27 12L31 5L35 7L31 14Q38 19 38 29Z "
        "M15 21A2.5 2.5 0 1 1 10 21A2.5 2.5 0 1 1 15 21Z M30 21A2.5 2.5 0 1 1 25 21A2.5 2.5 0 1 1 30 21Z"),
}
FOLDERS = {names: (accent, path) for names, (_, accent, path) in _FOLDER_ROWS.items()}


def line(d, width=2.8):
    return f'<path d="{d}" fill="none" stroke-width="{width}" stroke="#fff"/>'


def solid(d):
    return f'<path d="{d}" fill-rule="evenodd" fill="#fff"/>'


def dot(x, y, radius=1.6):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="#fff"/>'


# VCS indicators are also requested by Nextcloud and ownCloud overlays. Do
# not use colour as the sole distinction between additions and removals.
CHECK = line("M6 12.5l4 4 8-9", 3.2)
ALERT = line("M12 6.8v6", 3.2) + dot(12, 17.4, 1.8)
PENCIL = solid("M6 18l1-5L15 5l4 4L11 17Z M7.6 16.4l2.4-.5-2-2Z")
SYNC = line("M5.8 10a6.6 6.6 0 0 1 11.6-2l.5 1.5M18 6.8V10h-3.6 M18.2 14a6.6 6.6 0 0 1-11.6 2l-.5-1.5M6 17.2V14h3.6", 2.3)
PADLOCK = solid("M6 10H18V17Q18 19 16 19H8Q6 19 6 17Z M11 12.5H13V16.5H11Z")
LOCKED = PADLOCK + line("M8.2 11V8a3.8 3.8 0 0 1 7.6 0v3", 2.5)
UNLOCKED = PADLOCK + line("M8.2 11V8a3.8 3.8 0 0 1 7.6 0", 2.5)
LINK = solid("M5 18Q5 9 13 9V5L20 12L13 19V15Q8 15 5 19Z")
_EMBLEM_ROWS = {
    "emblem-added": ("Añadir a la selección", "green", "round", line("M12 6v12M6 12h12", 3.2)),
    "emblem-remove": ("Quitar de la selección", "red", "round", line("M6 12h12", 3.2)),
    "emblem-shared": ("Compartido", "blue", "round", dot(6.7, 12, 2.6) + dot(16, 7, 2.6) +
                      dot(16, 17, 2.6) + line("M7 12L16 7M7 12l9 5", 2.2)),
    "emblem-symbolic-link emblem-symbolic-link-symbolic emblem-link": ("Enlace simbólico", "blue", "tile", LINK),
    "emblem-locked emblem-encrypted-locked": ("Bloqueado", "orange", "round", LOCKED),
    "emblem-unlocked emblem-encrypted-unlocked": ("Desbloqueado", "teal", "round", UNLOCKED),
    "emblem-readonly emblem-read-only": ("Solo lectura", "navy", "round",
                                        line("M4.6 12Q12 2.4 19.4 12Q12 21.6 4.6 12Z", 2.3) + dot(12, 12, 2.4)),
    "emblem-important": ("Importante", "orange", "round", ALERT),
    "emblem-warning": ("Advertencia", "orange", "tile", ALERT),
    "emblem-error emblem-unreadable": ("Error", "red", "round", line("M8 8l8 8M8 16l8-8", 3.2)),
    "emblem-unavailable": ("No disponible", "navy", "round", line("M7 17L17 7", 3.2)),
    "emblem-information": ("Información", "blue", "round", dot(12, 7, 1.8) + line("M10 11h2v6M10 17h4", 2.6)),
    "emblem-question": ("Desconocido", "purple", "round", line("M8.5 8Q9 5.5 12 5.5Q16 5.5 16 8.5Q16 11 12 12.5V13.3", 2.6)
                        + dot(12, 17.7, 1.8)),
    "emblem-pause": ("En pausa", "orange", "round", line("M9.5 7.5v9M14.5 7.5v9", 3.2)),
    "emblem-mounted": ("Montado", "teal", "tile", line("M12 5v10M8 11l4 4 4-4M6.5 19h11", 2.5)),
    "emblem-unmounted": ("Desmontado", "navy", "tile", solid("M4.5 14L12 5L19.5 14ZM6 16H18V19H6Z")),
    "vcs-normal emblem-success emblem-synchronized": ("Al día", "green", "round", CHECK),
    "vcs-added": ("Añadido al repositorio", "green", "tile", line("M12 6.5v11M6.5 12h11", 3.4)),
    "vcs-removed": ("Eliminado del repositorio", "red", "tile", line("M6.5 12h11", 3.4)),
    "vcs-locally-modified": ("Modificado", "orange", "round", PENCIL),
    "vcs-locally-modified-unstaged": ("Cambios sin preparar", "purple", "tile", PENCIL + line("M14 18.5h5", 2.3)),
    "vcs-conflicting": ("Conflicto", "red", "diamond", ALERT),
    "vcs-update-required emblem-synchronizing emblem-sync": ("Sincronización pendiente", "blue", "round", SYNC),
    "vcs-unversioned vcs-untracked": ("Sin seguimiento", "navy", "tile", dot(7, 12) + dot(12, 12) + dot(17, 12)),
    "vcs-ignored": ("Ignorado", "navy", "tile", line("M7 7l10 10M7 17L17 7", 2.6)),
}
EMBLEMS = {names: (tone, border, mark) for names, (_, tone, border, mark) in _EMBLEM_ROWS.items()}
ACTIONS = run_path(str(Path(__file__).with_name("actions.py")))["DOLPHIN_ITEMS"]
LABELS = {names.split()[0]: entry[0] for source in (_FOLDER_ROWS, _EMBLEM_ROWS, ACTIONS)
          for names, entry in source.items()}

PALETTE = {
    "green": ("#038459", "#088357"), "red": ("#c82742", "#d6324b"),
    "blue": ("#075fbf", "#176dc5"), "orange": ("#bb5604", "#bf5504"),
    "purple": ("#7b46b9", "#8854c9"), "navy": ("#354658", "#46566f"),
    "teal": ("#057474", "#027e79"),
}
BADGES = {
    "round": '<circle cx="12" cy="12" r="10.6"/>',
    "tile": '<rect x="1.5" y="1.5" width="21" height="21" rx="5.5"/>',
    "diamond": '<path d="M10 2.5Q12 .5 14 2.5L21.5 10Q23.5 12 21.5 14L14 21.5Q12 23.5 10 21.5L2.5 14Q.5 12 2.5 10Z"/>',
}


def files():
    for dark, theme in enumerate(("Beryllium", "BerylliumDark")):
        for aliases, (tone, border, mark) in EMBLEMS.items():
            body = f'''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24">
  <g stroke-linecap="round" stroke-linejoin="round">
    <g fill="{PALETTE[tone][dark]}" stroke="#ffffff" stroke-width="1.7">{BADGES[border]}</g>
    {mark}
  </g>
</svg>
'''
            for alias in aliases.split():
                yield Path(theme) / "emblems/scalable" / (alias + ".svg"), body
