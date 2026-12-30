"""Vector actions for Qt and KDE, on a shared 24-unit grid.

Groups contain equivalent lookup names, with the most common key first. Keep
the foreground on ColorScheme-Text so selected and disabled controls can recolor it.
"""
from pathlib import Path


def stroke(d, width=2):
    return f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{width}"/>'


def fill(d):
    return f'<path d="{d}" fill="currentColor" fill-rule="evenodd"/>'


def circle(x, y, radius, solid=False):
    style = 'fill="currentColor"' if solid else 'fill="none" stroke="currentColor" stroke-width="2"'
    return f'<circle cx="{x}" cy="{y}" r="{radius}" {style}/>'


def box(x, y, w, h, r=1.5, solid=False):
    style = 'fill="currentColor"' if solid else 'fill="none" stroke="currentColor" stroke-width="2"'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" {style}/>'


def rotate(body, a):
    return f'<g transform="rotate({a} 12 12)">{body}</g>'


def mirror(body):
    return f'<g transform="translate(24 0) scale(-1 1)">{body}</g>'


def dots(points, radius=1.5):
    return "".join(circle(x, y, radius, True) for x, y in points)


def text_lines(*lengths):
    return stroke("".join(f"M4 {3+row*6}h{length}" for row, length in enumerate(lengths)))


# Numeric suffixes in input aliases are part of the Linux icon name.
BACK = stroke("M21 12H3M11 4l-8 8 8 8")
FIRST = stroke("M4 4v16M19 5l-8 7 8 7")
JUMP = stroke("M4 18v-3q0-7 7-7h9m-5-5 5 5-5 5")
REFRESH = stroke("M20 9a8.6 8.6 0 1 0 .1 5.7M20 3.5V9h-5.5")
UNDO = stroke("M3 9h10q7 0 7 6v3M9 3 3 9l6 6")
MORE = dots([(5, 12), (12, 12), (19, 12)], 1.8)
NAVIGATION = {
    "go-previous go-previous-view go-previous-view-page go-previous-context go-next-rtl": BACK,
    "go-next go-next-view go-next-view-page go-next-context go-previous-rtl": mirror(BACK),
    "go-up go-parent-folder": rotate(BACK, 90),
    "go-down": rotate(BACK, -90),
    "go-first go-first-view go-first-view-page go-last-rtl": FIRST,
    "go-last go-last-view go-last-view-page go-first-rtl": mirror(FIRST),
    "go-top go-up-skip": rotate(FIRST, 90),
    "go-bottom go-down-skip": rotate(FIRST, -90),
    "go-home go-home-large": stroke("M2 11 12 3l10 8M5 10v11h5v-6h4v6h5V10"),
    "go-jump go-jump-locationbar": JUMP,
    "go-jump-rtl": mirror(JUMP),
    "pan-start arrow-left": stroke("M15 5l-7 7 7 7", 2.4),
    "pan-end arrow-right": stroke("M9 5l7 7-7 7", 2.4),
    "pan-up arrow-up go-up-search": stroke("M5 15l7-7 7 7", 2.4),
    "pan-down arrow-down go-down-search": stroke("M5 9l7 7 7-7", 2.4),
    "view-refresh reload document-revert-rtl": REFRESH,
    "document-revert view-refresh-rtl": mirror(REFRESH),
    "view-history edit-undo-history": stroke("M3 10a9 9 0 1 1 1 7M3 4v6h6M12 7v5l3 2"),
    "application-menu open-menu show-menu": stroke("M3 5h18M3 12h18M3 19h18", 2.3),
    "view-more-horizontal more-horizontal": MORE,
    "view-more more-vertical": rotate(MORE, 90),
}

PAGE = "M5 2.5h9l5 5V21.5H5Z M14 3v5h5"
LENS = circle(10, 10, 7) + stroke("M15 15l6 6", 2.4)
CLIP = stroke("M16 5h3v16H5V5h3") + box(8, 2, 8, 5)
TRASH = stroke("M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7m4-7v7")
NEW_FOLDER = stroke("M10 20H3V5h6l2 3h10v3M3 10h8M17 13v8m-4-4h8")
PENCIL = stroke("M3 21l1-5L17 3q1-1 2 0l2 2q1 1 0 2L8 20ZM14 6l4 4")
CHAIN = stroke("M9.5 7.5l3.5-3.4a4.9 4.9 0 0 1 7 7l-3.5 3.4M14.5 16.5l-3.5 3.4a4.9 4.9 0 0 1-7-7l3.5-3.4M8 16l8-8")
SELECT = stroke("M7 3H3v4m14-4h4v4M3 17v4h4m10 0h4v-4M3 11v2m18-2v2M11 3h2m-2 18h2")
SAVE = stroke("M3 3h13l5 5v13H3ZM7 3v6h8V3M7 21v-7h10v7")
CLEAR = stroke("M10 5h11v14H10l-8-7Z M12 10l4 4m0-4-4 4")
SHARE = (circle(5, 12, 2.8) + circle(18, 5, 2.8) + circle(18, 19, 2.8)
         + stroke("M8 11l7-4M8 13l7 4"))
DOWNLOAD = stroke("M12 3v12M6 9l6 6 6-6M3 16v5h18v-5")
FOLDER = stroke("M3 17V5h6l3 3h7v3M3 20l3-9h16l-3 9Z")
PRINT = stroke("M6 17H3V8h18v9h-3M7 8V3h10v5M7 14h10v7H7Z") + circle(17.5, 11, 1, True)
FILE = {
    "document-new file-new": stroke(PAGE+"M9 14h6m-3-3v6"),
    "document-single file": stroke(PAGE),
    "document-open document-open-folder file-open": FOLDER,
    "document-open-recent folder-open-recent": stroke("M10 19H3V5h6l3 3h8v2M3 10h6") + circle(16.5, 16.5, 5.5) + stroke("M16.5 13.8v3l2 1", 1.6),
    "document-open-remote": stroke("M7 18H6a4 4 0 1 1 0-8A6 6 0 0 1 18 9a4.5 4.5 0 0 1 0 9h-1M12 13v8m-3-3 3 3 3-3"),
    "folder-new new-folder": NEW_FOLDER,
    "folder-sync": stroke("M9 19H3V5h6l3 3h8v2M3 10h6M12 16q3-6 9-2m0-3v3h-3M21 18q-3 5-9 1m0 3v-3h3"),
    "document-save file-save": SAVE,
    "document-page-setup": stroke(PAGE+"M9 10V7h2M9 15v2h3M15 14v3h-2",1.6),
    "document-save-as": stroke("M9 21H3V3h13l4 4v3M7 3v6h8V3M12 21l1-3 6.5-6.5 2.8 2.8-6.5 6.5ZM18 13l2.8 2.8"),
    "document-save-all": stroke("M6 3h11l4 4v10H6ZM10 3v5h6V3M10 17v-5h7v5M2 7v14h15"),
    "document-print document-print-direct": PRINT,
    "document-properties properties dialog-object-properties": box(3, 3, 18, 18, 2.5) + stroke("M8 8h8M8 12h8M8 16h4"),
    "document-import": stroke("M3 4h11v4l6 0v13H3V4ZM14 4l6 4M6 14h10m-3-3 3 3-3 3"),
    "document-export": stroke("M19 13v8H3V5h7M10 14 21 3M14 3h7v7"),
    "document-send mail-send mail-sent send-to": stroke("M2 10 22 3l-7 18-3-8Zm10 3 10-10"),
    "document-share share": SHARE,
    "document-duplicate document-multiple edit-duplicate edit-clone": box(7, 7, 14, 14) + stroke("M3 16V3h13M10 14h8m-4-4v8"),
    "edit-find system-search file-search search find tools-search": LENS,
    "edit-find-replace": circle(8.5, 8.5, 5.5) + stroke("M12.5 12.5 16 16M5 19h15m-3-3 3 3-3 3"),
    "edit-copy copy": box(8, 8, 13, 13) + stroke("M5 16H3V3h13v2"),
    "edit-copy-path copy-link edit-link insert-link link": CHAIN,
    "edit-cut cut": circle(6, 6, 3) + circle(6, 18, 3) + stroke("M8 8l13 12M8 16 21 4"),
    "password-copy": CLIP + dots([(8.5, 14), (12, 14), (15.5, 14)], 1.15),
    "edit-paste paste edit-paste-in-place": CLIP + stroke("M9 12h6M9 16h4"),
    "edit-rename rename": PENCIL,
    "document-edit open-for-editing edit-entry": stroke("M10 21H4V3h13v5M8 8h5M8 12h2M12 21l1-3 6-6 3 3-6 6Z"),
    "user-trash edit-trash delete-to-trash trash-empty": TRASH,
    "user-trash-full": stroke("M3 7l17-4M8 5 7.5 3l6-1 .5 2M5 10h14l-1 11H6ZM10 13v5m4-5v5"),
    "edit-delete edit-delete-remove delete": circle(12, 12, 9) + stroke("M9 9l6 6m-6 0 6-6"),
    "edit-clear edit-clear-locationbar-ltr clear": CLEAR,
    "edit-clear-rtl edit-clear-locationbar-rtl": mirror(CLEAR),
    "edit-select-all select-all": SELECT + stroke("M7.5 12l3 3 6-6"),
    "edit-select-none select-none edit-none": SELECT,
    "edit-select-invert": SELECT + fill("M7 7h10v10Z"),
    "edit-undo edit-redo-rtl undo": UNDO,
    "edit-redo edit-undo-rtl redo": mirror(UNDO),
    "edit-download download cloud-download": DOWNLOAD,
    "upload cloud-upload": stroke("M12 16V3M6 9l6-6 6 6M3 16v5h18v-5"),
    "insert-image picture": box(3, 4, 18, 16) + circle(8, 9, 2, True) + stroke("M3 17l5-4 4 3 4-6 5 7"),
    "insert-table": box(3, 4, 18, 16) + stroke("M3 9h18M3 14.5h18M9 9v11M15 9v11", 1.7),
    "insert-text": stroke("M4 7V4h16v3M12 4v16M8 20h8"),
    "mail-attachment attach": stroke("M9 12l6-6a2.1 2.1 0 0 1 3 3l-8 8a4.2 4.2 0 0 1-6-6l7-7a6.4 6.4 0 0 1 9 9l-8 8"),
}

EYE = stroke("M2 12Q12-2 22 12 12 26 2 12Z") + circle(12, 12, 3.3, True)
NO_EYE = stroke("M4 3l16 18M3 10l-1 2q6 8 13 6M9 6q7-2 13 6l-3 3")
SORT = stroke("M6 4v16m-3-3 3 3 3-3M11 5h10M11 10h7M11 15h4")
GRID = "".join(box(x, y, 7, 7, 1.3) for y in (3, 14) for x in (3, 14))
SPLIT = box(2.5, 4, 19, 16) + stroke("M12 4v16")
FULL = stroke("M9 3H3v6M15 3h6v6M3 15v6h6m6 0h6v-6")
PREVIEW = stroke("M4 19V3h15v5M8 8h4") + circle(13, 14, 5) + stroke("M17 18l4 4")
ROTATE = stroke("M4 11a8 8 0 1 1 2 7M4 5v6h6") + box(9, 9, 6, 6, 1, True)
VIEWS = {
    "view-list-icons view-grid view-app-grid view-icon": GRID,
    "view-list-details view-list-text view-list": dots([(4, 5), (4, 12), (4, 19)], 1.7) + stroke("M9 5h12M9 12h12M9 19h12"),
    "view-list-tree view-sidetree": stroke("M4 5v14h6M4 12h6") + box(2, 3, 9, 4, 1, True) + box(10, 10, 11, 4, 1, True) + box(10, 17, 11, 4, 1, True),
    "view-file-columns view-compact": stroke("M3 5h6M3 12h6M3 19h6M15 5h6M15 12h6M15 19h6", 2.5),
    "view-visible object-visible password-show password-show-on": EYE,
    "view-hidden object-hidden password-hide password-show-off": NO_EYE,
    "view-preview document-preview document-print-preview document-preview-archive": PREVIEW,
    "view-filter filter": stroke("M2 4h20l-8 9v6l-4 2v-8Z"),
    "view-sort sort": stroke("M7 20V4m-4 4 4-4 4 4m6-4v16m-4-4 4 4 4-4"),
    "view-sort-descending sort-descending view-sort-descending-name": SORT,
    "view-sort-ascending sort-ascending view-sort-ascending-name": stroke("M6 4v16m-3-3 3 3 3-3M11 5h4M11 10h7M11 15h10"),
    "view-split-left-right view-dual view-split-effect": SPLIT,
    "view-split-top-bottom": box(2.5, 4, 19, 16) + stroke("M3 12h18"),
    "view-unsplit-effect": box(2.5, 4, 19, 16) + stroke("M6 12h4m-2-2 2 2-2 2M18 12h-4m2 2-2-2 2-2",1.6),
    "sidebar-show sidebar-left view-left-new": box(2.5, 4, 19, 16) + box(5, 6.5, 4, 11, .8, True),
    "sidebar-right view-right-new": box(2.5, 4, 19, 16) + box(15, 6.5, 4, 11, .8, True),
    "view-fullscreen fullscreen": FULL,
    "view-restore unfullscreen": stroke("M3 9h6V3M21 9h-6V3M3 15h6v6m12-6h-6v6"),
    "zoom-in zoom-in-large view-zoom-in file-zoom-in": LENS + stroke("M7 10h6m-3-3v6"),
    "zoom-out zoom-out-large view-zoom-out file-zoom-out": LENS + stroke("M7 10h6"),
    "zoom-fit-best zoom-fit-width zoom-fit-page view-zoom-fit": FULL + stroke("M6 12h12m-9-3-3 3 3 3m6-6 3 3-3 3",1.75),
    "zoom-original view-zoom-original": LENS + stroke("M8.5 8.5 10.5 7v6",1.7),
    "object-rotate-left rotate-left": ROTATE,
    "object-rotate-right rotate-right": mirror(ROTATE),
    "view-calendar view-calendar-month": box(3, 5, 18, 16) + stroke("M3 10h18M8 3v4m8-4v4") + dots([(8, 15), (13, 15)], 1.4),
    "view-statistics office-chart-bar": stroke("M3 21h18") + fill("M4 12h4v6H4ZM10 4h4v14h-4ZM16 8h4v10h-4Z"),
}

EXIT = stroke("M12 4H4v16h8M10 12h11m-5-5 5 5-5 5")
CLOSE = stroke("M5 5l14 14m0-14L5 19", 2.4)
PIN = stroke("M12 3l9 9M14 5l-6 4-4-1 12 12-1-4 4-6M10 14l-7 7")
LOCK = box(4, 10, 16, 11) + stroke("M7 10V7a5 5 0 0 1 10 0v3M12 14v3")
TOOL = stroke("M14 3a6 6 0 0 0-5 8L3 17a2.8 2.8 0 0 0 4 4l6-6a6 6 0 0 0 8-7l-4 4-5-5 3-3Z")
SLIDERS = stroke("M3 7h3m6 0h9M3 17h9m6 0h3") + circle(9, 7, 2.6) + circle(15, 17, 2.6)
NEXT_WINDOW = box(3, 4, 18, 16) + stroke("M7 12h10M13 8l4 4-4 4")
PERSON = circle(12, 7, 4) + stroke("M4 21q0-7 8-7t8 7Z")
SYSTEM = {
    "window-close tab-close document-close dialog-close dialog-cancel view-close close": CLOSE,
    "window-minimize": stroke("M4 18h16", 2.4),
    "window-maximize": box(4, 4, 16, 16),
    "window-restore window-duplicate window-list": box(3, 8, 13, 13) + stroke("M8 5V3h13v13h-2"),
    "window-pin pin": PIN,
    "window-unpin unpin": stroke("M9 5V3h6v2M10 5v5L6 15h12l-4-5V5M12 15v7"),
    "window-keep-above window-shade arrow-up-double": stroke("M5 12l7-7 7 7M5 19l7-7 7 7"),
    "window-keep-below window-unshade arrow-down-double": stroke("M5 5l7 7 7-7M5 12l7 7 7-7"),
    "window-next": NEXT_WINDOW,
    "window-previous": mirror(NEXT_WINDOW),
    "window-new": box(3, 4, 18, 16) + stroke("M3 9h18M9 14.5h6M12 12v5"),
    "tab-duplicate": stroke("M6 20h16M8 20V9h12v11M3 15V4h12v1"),
    "tab-new tab-new-background": stroke("M2 19h20M4 19l1-14h14l1 14M9 12h6m-3-3v6"),
    "tab-detach open-link external-link": stroke("M18 15v6H3V6h6M12 12l9-9M14 3h7v7"),
    "key-enter keyboard-enter": stroke("M20 5v10H4m5-5-5 5 5 5"),
    "dialog-ok dialog-ok-apply checkmark emblem-checked": stroke("M3 12l6 6L21 6", 2.5),
    "list-add add plus": stroke("M4 12h16M12 4v16", 2.4),
    "list-remove remove minus": stroke("M4 12h16", 2.4),
    "checkbox": box(3, 3, 18, 18, 3),
    "checkbox-checked": box(3, 3, 18, 18, 3) + stroke("M7 12l3.5 3.5L17 9"),
    "list-add-user user-new": circle(8.5, 7, 3.5) + stroke("M2 20q0-6 6.5-6 3.5 0 4.5 2M18 9v8m-4-4h8"),
    "avatar-default system-user-prompt": PERSON,
    "system-users system-user-list user-group": circle(8, 7, 3.5) + stroke("M2 20q0-6 6-6t6 6ZM15 4q6 3 0 7m1 3q6 0 6 6h-4"),
    "configure settings-configure preferences-system": SLIDERS,
    "configure-toolbars": box(2.5, 4, 19, 16) + stroke("M3 11h18") + dots([(6, 7.5), (10, 7.5), (14, 7.5)], 1.15),
    "configure-shortcuts help-keybord-shortcuts": box(2, 5, 20, 14) + dots([(x, y) for x in (6, 10, 14, 18) for y in (9, 12)], 1) + stroke("M8 15.5h8"),
    "tools preferences-other": TOOL,
    "system-run run-exec": box(2, 4, 20, 16) + stroke("M6 9l3 3-3 3M12 15h5"),
    "application-exit system-log-out quit": EXIT,
    "system-log-out-rtl": mirror(EXIT),
    "system-lock-screen lock object-locked document-encrypt": LOCK,
    "unlock object-unlocked document-decrypt": box(4, 10, 16, 11) + stroke("M7 10V7a5 5 0 0 1 10-1M12 14v3"),
    "system-shutdown": stroke("M12 2v10M6.5 5.5a8.6 8.6 0 1 0 11 0",2.3),
    "system-reboot": stroke("M12 4a8.5 8.5 0 1 1-7.5 4M10 1.8 13 4l-3 3",2.2),
    "system-suspend weather-clear-night": stroke("M20.5 14.5A9 9 0 0 1 9.5 3.5a9 9 0 1 0 11 11Z"),
    "system-hibernate": stroke("M3 12h7l-7 9h7M13 3h8l-8 9h8"),
    "help-about dialog-information": circle(12, 12, 9) + stroke("M11 11h1v5h1.5") + circle(12, 7.5, 1.3, True),
    "help-contents help-contextual help-whatsthis help-browser dialog-question": circle(12, 12, 9) + stroke("M9 9a3 2.6 0 1 1 5 2l-2 2v.6") + circle(12, 17, 1.2, True),
    "drag-handle": dots([(x,y) for y in (5,12,19) for x in (8,16)],1.65),
}

STAR = "M12 2.5l3 6.1 6.8 1-5 4.8 1.2 6.9-6-3.3-6 3.3 1.2-6.9-5-4.8 6.8-1Z"
BOOK = "M5 3h14v18l-7-5-7 5Z"
HEART = "M12 21C9 18 2 14 2 8a5.5 5.5 0 0 1 10-2A5.5 5.5 0 0 1 22 8c0 6-7 10-10 13Z"
REPLY = stroke("M11 4 2 12l9 8v-5q8 0 10 5 1-11-10-11Z")
MAIL = box(2.5, 5, 19, 14) + stroke("M3 6l9 7 9-7")
TAG = stroke("M3 12V3h9l10 10-9 9Z") + circle(7.5, 7.5, 1.6, True)
ORGANIZATION = {
    "bookmark-new bookmark-add": stroke("M12 3H5v18l7-5 7 5v-8M18 3v7m-3.5-3.5h7"),
    "bookmark-remove": stroke("M12 3H5v18l7-5 7 5V11M15 6h7"),
    "bookmarks bookmark": stroke(BOOK),
    "bookmarks-bookmarked bookmark-bookmarked": fill(BOOK),
    "starred rating-rated": fill(STAR),
    "non-starred rating-unrated": stroke(STAR),
    "favorite emblem-favorite": stroke(HEART),
    "favorite-favorited view-media-favorite": fill(HEART),
    "tag tag-new mail-tagged": TAG,
    "mail-message mail-unread mail-mark-unread": MAIL,
    "mail-read mail-mark-read": stroke("M3 9 12 3l9 6v11H3ZM3 10l9 5 9-5"),
    "mail-message-new mail-unread-new": stroke("M12 5H3v14h18v-6M3 7l9 6 3-2M19 3v7m-3.5-3.5h7"),
    "mail-reply-sender mail-reply-author mail-replied": REPLY,
    "mail-forward mail-forwarded": mirror(REPLY),
    "mail-inbox": stroke("M2 14 6 5h12l4 9v6H2ZM2 14h6l2 3h4l2-3h6"),
    "mail-mark-important mail-flag flag": stroke("M5 21V4q4-2 8 0t7 0v10q-4 2-8 0t-7 0"),
    "view-conversation-balloon edit-comment comment": stroke("M3 4h18v13H10l-6 4v-4H3Z") + dots([(8,10.5), (12,10.5), (16,10.5)],1.1),
    "archive-extract": stroke("M12 10V2M8 6l4-4 4 4M3 12h18v9H3ZM9 16h6"),
    "archive-insert": stroke("M12 2v8M8 6l4 4 4-4M3 12h18v9H3ZM9 16h6"),
}

PLAY = fill("M6 3 21 12 6 21Z")
SEEK = fill("M2 5l10 7V5l10 7-10 7v-7L2 19Z")
SKIP = fill("M4 4l12 8-12 8ZM17 4h3v16h-3Z")
LOOP = stroke("M3 12V9q0-3 3-3h12m-3-3 3 3-3 3M21 12v3q0 3-3 3H6m3 3-3-3 3-3")
MEDIA = {
    "media-playback-start media-playlist-play player-play": PLAY,
    "media-playback-pause player-pause": box(5, 4, 5, 16, 1, True) + box(14, 4, 5, 16, 1, True),
    "media-playback-stop player-stop stop-process": box(4, 4, 16, 16, 2, True),
    "media-record player-record": circle(12, 12, 8, True),
    "media-skip-forward player-end": SKIP,
    "media-skip-backward player-start": mirror(SKIP),
    "media-seek-forward player-fwd": SEEK,
    "media-seek-backward player-rew": mirror(SEEK),
    "media-eject eject": fill("M2 15 12 4l10 11ZM3 18h18v3H3Z"),
    "media-playlist-repeat media-repeat-all": LOOP,
    "media-playlist-repeat-song media-repeat-single": LOOP + stroke("M10 11l2-2v6",1.7),
    "media-playlist-shuffle": stroke("M3 6h2q3 0 7 6t7 6h2m-3-3 3 3-3 3M3 18h2q2 0 4-3M15 9q2-3 4-3h2m-3-3 3 3-3 3"),
    "view-media-playlist": stroke("M3 5h18M3 11h8M3 17h6") + fill("M14 10l8 5.5-8 5.5Z"),
    "view-media-equalizer": stroke("M4 10v4M8 6v12m4-15v18m4-14v10m4-7v4", 2.4),
    "media-view-subtitles": box(2, 4, 20, 16) + stroke("M6 12h2m4 0h6M6 16h6m4 0h2"),
}

INDENT = stroke("M3 4h18M3 20h18M12 9h9m-9 6h9") + fill("M3 8l6 4-6 4Z")
BUG = (box(6, 7, 12, 14, 5) + stroke("M9 7V6a3 3 0 0 1 6 0v1M6 10 3 7M6 14H2m4 3-3 3M18 10l3-3m-3 7h4m-4 3 3 3M12 12v8"))
NODES = circle(6, 5, 2.5) + circle(6, 19, 2.5) + circle(18, 6, 2.5)
DEVELOPMENT = {
    "format-text-code code-block source-code": stroke("M7 7l-5 5 5 5M17 7l5 5-5 5M14 4l-4 16"),
    "format-text-bold": stroke("M6 4h7.5a4 4 0 0 1 0 8H6ZM6 12h8a4 4 0 0 1 0 8H6Z", 3),
    "format-text-italic": stroke("M11 4h8M5 20h8M15 4 9 20", 2.5),
    "format-text-underline": stroke("M6 3v7a6 6 0 0 0 12 0V3M4 21h16", 2.2),
    "format-text-strikethrough": stroke("M17 6c-3-4-12-3-10 2M7 18c4 5 13 1 9-3M3 12h18", 2.3),
    "format-justify-left": text_lines(16, 10, 16, 12),
    "format-justify-right": mirror(text_lines(16, 10, 16, 12)),
    "format-justify-center": stroke("M4 3h16M7 9h10M4 15h16M6 21h12"),
    "format-justify-fill": text_lines(16, 16, 16, 16),
    "format-indent-more format-indent-less-rtl": INDENT,
    "format-indent-less format-indent-more-rtl": mirror(INDENT),
    "format-list-unordered": stroke("M9 5h12M9 12h9M9 19h12") + fill("M2 3h4v4H2ZM2 10h4v4H2ZM2 17h4v4H2Z"),
    "format-list-ordered": stroke("M10 5h11M10 12h11M10 19h11") + stroke("M3 5l2-2v6M3 15q1-3 3-1t-3 6h4",1.7),
    "insert-horizontal-rule": stroke("M3 12h18"),
    "vcs-branch git-branch": NODES + stroke("M6 8v8M6 16c3-6 12-1 12-7"),
    "vcs-merge git-merge": NODES + stroke("M6 8v8M6 10c6 7 12 6 12-1"),
    "vcs-commit git-commit": circle(12, 12, 5) + stroke("M2 12h5m10 0h5"),
    "vcs-push git-push": box(3, 3, 18, 18) + stroke("M12 17V7M8 11l4-4 4 4"),
    "vcs-pull git-pull": box(3, 3, 18, 18) + stroke("M12 7v10M8 13l4 4 4-4"),
    "vcs-diff git-diff": box(3, 3, 18, 18) + stroke("M7 8h4m-2-2v4M13 16h4M7 17 17 7",1.6),
    "tools-report-bug debug-show-bug": BUG,
    "debug-run run-start": stroke("M4 3l16 9-16 9Z"),
    "debug-step-into": stroke("M12 3v10M7 8l5 5 5-5") + circle(12, 19, 2.5, True),
    "debug-step-out": stroke("M12 13V3M7 8l5-5 5 5") + circle(12, 19, 2.5, True),
    "debug-step-over": stroke("M3 12A9 9 0 0 1 21 12M16 12h5V7") + circle(12, 16, 2.5, True),
    "run-build project_rebuild": stroke("M10 12 3 19l2 2 7-7M5 7l4-4 12 12-4 4-3-3 1-2-5-5-2 1Z"),
    "run-build-clean edit-clear-all": stroke("M10 11l8-8M8 9l6 6-6 6H2v-6ZM13 21h8"),
    "insert-table-of-contents insert-tableofcontents": stroke("M3 4h13M3 12h9M3 20h13") + dots([(20, 4), (20, 12), (20, 20)], 1.4),
    "tools-wizard": stroke("M3 18 15 6l3 3L6 21ZM12 9l3 3M6 3v5M3.5 5.5h5M19 13v5m-2.5-2.5h5"),
}

# Dolphin and KIO file views. Use line caps to keep small handles and corners
# visible when Plasma asks for a 16 px toolbar source.
CLOSE_PANE = (box(2.5, 4, 19, 16, 2.4) +
              stroke("M12.5 4v16M5.5 10l4 4m-4 0 4-4", 2.1))
DATE = box(3, 5, 18, 16, 2.5) + stroke("M3 10h18M8 3v4m8-4v4", 2.1)
WARNING = (stroke("M10.5 4q1.5-2.6 3 0L22 18q1 2-1.6 2H3.6Q1 20 2 18Z", 2.1) +
           stroke("M12 9v3", 2.4) + circle(12, 16, 1.3, True))
SHIELD = stroke("M12 2.5q4 2.5 8.5 3V11q0 6-8.5 10.5Q3.5 17 3.5 11V5.5Q8 5 12 2.5Z", 2.2)
DOLPHIN_ITEMS = {
    "view-choose": ("View mode", box(3, 3, 7, 7, 1.7) + stroke("M14 4h7M14 9h7M3 15h18M3 20h12", 2.2)),
    "view-group": ("Group", box(2.5, 3, 19, 7, 2) + box(2.5, 14, 19, 7, 2) +
                   stroke("M6 6.5h5M6 17.5h8", 2.1)),
    "view-left-close view-right-close-rtl": ("Close left pane", CLOSE_PANE),
    "view-right-close view-left-close-rtl": ("Close right pane", mirror(CLOSE_PANE)),
    "swap-panels": ("Swap panes", stroke("M3 7h17l-4-4M21 17H4l4 4", 2.5)),
    "go-jump-today": ("Today", DATE + circle(12, 15.5, 2.7, True)),
    "view-calendar-day": ("Day", DATE + box(7, 13, 10, 5.2, 1.3, True)),
    "view-calendar-week": ("Week", DATE + stroke("M7.5 14v3M12 14v3M16.5 14v3", 2.3)),
    "view-calendar-year": ("Year", DATE + stroke("M7 14h3m4 0h3M7 17.5h3m4 0h3", 1.9)),
    "change-date": ("Change date", stroke("M10 20H3V5h18v5M3 10h11M8 3v4m8-4v4") +
                    fill("M11 21l1-4 6-6 3.5 3.5-6 6Z")),
    "edit-clear-history": ("Clear history", stroke("M3 10a9 9 0 1 1 0 4M3 4v6h6M9 10l6 6M15 10l-6 6", 2.1)),
    "edit-reset": ("Reset", stroke("M4 10Q4 19 13 19a7 7 0 1 0 0-14H7M10 2 6 5l4 4", 2.3)),
    "edit-move file-move": ("Move", stroke("M11 20H4V4h10l4 4v1M14 4v5h4M10 15h11l-4-4M21 15l-4 4", 2.1)),
    "folder-add": ("Add to Places", stroke("M10 20H3V5h6l3 3h8v2M3 10h7") +
                   circle(17, 16.5, 5) + stroke("M17 14.5v4M15 16.5h4", 1.8)),
    "tab-close-other": ("Close other tabs", stroke("M2 19h20M4 19V6h7v13M15 8l6 6m-6 0 6-6", 2.1)),
    "process-stop": ("Stop", stroke("M9 3h6l6 6v6l-6 6H9l-6-6V9Z", 2.2) + box(9, 9, 6, 6, 1.2, True)),
    "dialog-warning data-warning": ("Warning", WARNING),
    "security-low": ("Low security", SHIELD + stroke("M9 9l6 6m-6 0 6-6", 2.4)),
    "security-medium": ("Medium security", SHIELD + stroke("M12 8v4", 2.4) + circle(12, 15.5, 1.3, True)),
    "security-high": ("High security", SHIELD + stroke("M8.5 11l2.8 3 4.7-5", 2.4)),
    "preferences-desktop-menu-edit": ("Edit menu", stroke("M3 5h17M3 11h8M3 17h4M12 21l1-4 6-6 3 3-6 6Z", 2.2)),
    "dialog-scripts": ("Scripts", box(3, 3, 18, 18, 3) + stroke("M7 8l4 4-4 4M13 16h4", 2.2)),
    "system-switch-user": ("Switch user", circle(8.5, 7.5, 3.5) +
                           stroke("M2.5 20q0-6 6-6t6 6M15 9h6l-3-3M21 9l-3 3", 2.1)),
    "character-set": ("Character set", stroke("M2 19l5.5-15L13 19M4 14h7M21 19v-8q0-4-5-2M21 13q-6-1-6 3t6 1", 2.1)),
    "media-mount": ("Mount drive", stroke("M3 14v5q0 2 2 2h14q2 0 2-2v-5M12 3v13l5-5M12 16l-5-5", 2.4)),
    "checkmark-partial": ("Partially selected", box(3, 3, 18, 18, 4) + stroke("M8 12h8", 3)),
    "user-others": ("Other users", circle(8, 8, 3.6) +
                    stroke("M2 20q0-6 6-6t6 6M15 5a3 3 0 0 1 0 6M16.8 14q4.7.4 4.7 5", 2.25)),
    "code-class": ("Class", stroke("M12 2.5 21 7v10l-9 4.5L3 17V7ZM3 7l9 5 9-5M12 12v9.5", 2.1)),
    "view-list-text-settings": ("Configure columns", stroke("M3 5h18M3 11h18M3 17h7M17 15v6M14 18h6", 2.3)),
    "edit-select select-rectangular": ("Selection mode", SELECT + box(8, 8, 8, 8, 1.6)),
    "edit-select-by-mask": ("Select by pattern", SELECT + stroke("M12 7v10M8 9.5l8 5M8 14.5l8-5", 2.15)),
    "image-missing": ("Preview unavailable", stroke("M3 8v11q0 2 2 2h12M9 3h10q2 0 2 2v10M4 3l17 18M6 16l3-3", 2.3) +
                      circle(15.7, 8, 1.8, True)),
}
DOLPHIN = {aliases: data[1] for aliases, data in DOLPHIN_ITEMS.items()}

ACTIONS = {**NAVIGATION, **FILE, **VIEWS, **SYSTEM, **ORGANIZATION, **MEDIA, **DEVELOPMENT, **DOLPHIN}

# GTK paints symbolic SVG fills with the header foreground, even for
# fill="none". Strokes can keep their original color. Use closed silhouettes
# with real cutouts for client-side decorations, including Firefox on Linux.
WINDOW_SYMBOLS = {
    "window-minimize-symbolic": box(4.5, 15, 15, 3, 1.5, solid=True),
    "window-maximize-symbolic": fill(
        "M6 3.75H18Q20.25 3.75 20.25 6V18Q20.25 20.25 18 20.25H6"
        "Q3.75 20.25 3.75 18V6Q3.75 3.75 6 3.75Z M6 6V18H18V6Z"),
    "window-restore-symbolic": fill(
        "M9 3H19Q21 3 21 5V15Q21 17 19 17H17V19Q17 21 15 21H5Q3 21 3 19V9"
        "Q3 7 5 7H7V5Q7 3 9 3Z M9.25 5.25V7H15Q17 7 17 9V14.75H18.75V5.25Z"
        "M5.25 9.25V18.75H14.75V9.25Z"),
    "window-close-symbolic": fill(
        "M4.6 6.4A1.27 1.27 0 0 1 6.4 4.6L12 10.2 17.6 4.6"
        "A1.27 1.27 0 0 1 19.4 6.4L13.8 12 19.4 17.6"
        "A1.27 1.27 0 0 1 17.6 19.4L12 13.8 6.4 19.4"
        "A1.27 1.27 0 0 1 4.6 17.6L10.2 12Z"),
}


def names(aliases):
    for name in aliases.split():
        yield name
        if name.endswith("-rtl"):
            yield name[:-4] + "-symbolic-rtl"
        else:
            yield name + "-symbolic"


def files():
    for theme, ink in (("Beryllium", "#202630"), ("BerylliumDark", "#e7ecf2")):
        dest = Path(theme) / "actions/symbolic"
        for aliases, drawing in ACTIONS.items():
            for name in names(aliases):
                shape = WINDOW_SYMBOLS.get(name, drawing)
                body = f'''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24">
  <defs><style id="current-color-scheme" type="text/css">.ColorScheme-Text {{color:{ink};}}</style></defs>
  <g class="ColorScheme-Text" stroke-linecap="round" stroke-linejoin="round">{shape}</g>
</svg>
'''
                yield dest / (name + ".svg"), body
