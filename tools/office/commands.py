"""LibreOffice UNO command names and original Beryllium toolbar artwork.

The first name of each group is also the PNG filename used in OpenOffice.
Extra names address toolbar-specific aliases used by Writer, Calc and Impress.
"""
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[2]
ACTIONS = runpy.run_path(str(ROOT / "tools/icons/actions.py"))["ACTIONS"]
KDE = {keys.split()[0]: shape for keys, shape in ACTIONS.items()}


def line(d, color="currentColor", width=2.1):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"/>'


def dot(x, y, radius=1.6, color="currentColor"):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}"/>'


def box(x, y, w, h, color="currentColor", radius=1.5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>'


# Colour keys are materialized by the generator for each background.
PAGE = line("M4 20V3h10l5 5v4M13 3v6h6")
SLIDE = line("M3 4H21V16H3ZM12 16V21M8 21H16")
A = line("M4 17L10 4l6 13M7 12h6")
LINK = line("M10 15l4-6M9 10l-4 4c-4 5 1 10 6 6l3-3M15 14l4-4c4-5-1-10-6-6l-3 3")
CHECK = line("M5 11l4 4 9-9", "green", 2.8)
PERCENT = line("M6 19L18 5", width=2.5) + dot(6.5, 6, 2.6) + dot(17.5, 18, 2.6)
FX = line("M4 20q4 2 5-6l1-7q1-5 5-3M6 10h8", "blue", 2.5) + line("M14 13l7 7M14 20l7-7")
PLUS = line("M13 17h8m-4-4v8", "blue", 2.5)
CROSS = line("M13 13l7 7M13 20l7-7", "red", 2.5)
EDITOR = line("M3 20h5L21 7l-4-4L4 16ZM14 6l4 4")
PALETTE = line("M11 3a9 9 0 1 0 0 18q3 0 2-3t3-3h2q3 0 3-3a9 9 0 0 0-10-9Z")
PALETTE += dot(7, 11, 1.8, "red") + dot(12, 7.5, 1.8, "blue") + dot(16.5, 10.5, 1.8, "gold")
OUTLINE = line("M4 3H20V21H4ZM4 9H20M11 3V21M4 15H20")
BRUSH = line("M5 3h14v11H5ZM9 14v4q0 4 3 4t3-4v-4") + box(6, 4, 12, 6, 'blue', 0)
SIGMA = line("M19 6V3H5l8 9-8 9h14v-3", "blue", 2.8)
PICTURE = KDE["insert-image"]
TABLE = KDE["insert-table"]
UNDO = KDE["edit-undo"]
REDO = KDE["edit-redo"]
DOCUMENTS = {
    "adddirect newdoc": KDE["document-new"],
    "open openurl openfromwriter openfromcalc": KDE["document-open"],
    "openremote": KDE["document-open-remote"],
    "save savesimple": KDE["document-save"],
    "saveas saveasremote saveacopy": KDE["document-save-as"],
    "saveall": KDE["document-save-all"],
    "sendmail": KDE["mail-message"],
    "editdoc": EDITOR,
    "readonlydoc openreadonly": KDE["system-lock-screen"],
    "exportdirecttopdf exporttopdf": PAGE + box(7, 12, 15, 10, "red", 2) + line("M10 19l3-4 2 3 4-2", "#ffffff", 1.5),
    "exportdirecttoepub exporttoepub": PAGE + box(7, 12, 15, 10, "green", 2) + line("M11 17l3 2 4-4", "#ffffff", 1.7),
    "exportdialog exportasmenu exportto": KDE["document-export"],
    "print printdefault": KDE["document-print"],
    "printpreview printpagepreview": PAGE + line("M16 19l5 3M17 16a5 5 0 1 1-10 0a5 5 0 1 1 10 0", "blue"),
    "pagesetup printersetup": KDE["document-page-setup"],
    "setdocumentproperties": KDE["document-properties"],
    "newwindow": KDE["window-new"],
    "closewin closedoc": KDE["window-close"],
    "quit": KDE["application-exit"],
    "cut": KDE["edit-cut"],
    "copy copyobjects": KDE["edit-copy"],
    "paste": KDE["edit-paste"],
    "pastespecial pastespecialmenu insertcontents": line("M7 5H4v16h5M17 5h3v5M8 3h8v4H8Z") + PLUS,
    "delete": KDE["user-trash"],
    "undo": UNDO,
    "redo": REDO,
    "selectall tableselectall": KDE["edit-select-all"],
    "findbar findtext findall": KDE["edit-find"],
    "searchdialog": KDE["edit-find-replace"],
    "upsearch": KDE["go-up"],
    "downsearch": KDE["go-down"],
    "navigator": line("M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0Z") + line("M8 16l2-6 6-2-2 6Z", "blue"),
    "zoom zoommode zoomtoolbox": KDE["edit-find"],
    "zoomin zoomplus": KDE["zoom-in"],
    "zoomout zoomminus": KDE["zoom-out"],
    "zoomoptimal zoompage zoompagewidth": KDE["zoom-fit-best"],
    "zoom100percent": KDE["zoom-original"],
    "sidebar sidebarmenu": KDE["sidebar-right"],
    "fullscreen": KDE["view-fullscreen"],
    "helpindex extendedhelp": KDE["help-contents"],
    "about": KDE["help-about"],
    "config optionstreedialog": KDE["configure"],
    "spelling spellingandgrammardialog spelldialog": A + line("M12 18l3 3 6-8", "green", 2.8),
    "spellonline": line("M5 14L10 3l5 11M7 10h6") + line("M3 19q2-3 5 0t5 0t5 0t4 0", "red"),
    "hyperlinkdialog inserthyperlink": LINK,
    "insertbookmark": KDE["bookmark-new"],
    "insertannotation shownote": KDE["view-conversation-balloon"],
    "showannotations showallnotes": line("M3 4h15v11H9l-5 4v-4H3ZM8 8h6M8 12h4M21 8v11h-8"),
    "trackchanges trackchangesbar": line("M4 4h10M4 10h5M4 16h3") + line("M10 20l1-4 8-8 3 3-8 8Z", "red"),
    "showtrackedchanges showchanges": KDE["view-visible"],
    "accepttrackedchange accepttrackedchanges": CHECK,
    "resetattributes setdefault": line("M3 14L14 3l7 7-10 10H9ZM7 10l7 7M10 20H21"),
    "formatpaintbrush": BRUSH,
    "styleapply designerdialog": PALETTE,
    "editstyle": KDE["document-edit"],
}
TEXT_TOOLS = {
    "bold": KDE["format-text-bold"],
    "italic": KDE["format-text-italic"],
    "underline": KDE["format-text-underline"],
    "underlinedouble": line("M6 3v6a6 6 0 0 0 12 0V3M4 18h16M4 22h16"),
    "strikeout": KDE["format-text-strikethrough"],
    "overline": line("M6 8v6a6 6 0 0 0 12 0V8M4 3h16"),
    "grow": A + line("M18 10V3l-3 3M18 3l3 3", "blue"),
    "shrink": A + line("M18 3v7l-3-3M18 10l3-3", "blue"),
    "superscript": line("M3 8l10 12M3 20L13 8M16 5q0-3 3-2t-1 5l-2 2h5"),
    "subscript": line("M3 5l10 12M3 17L13 5M16 16q0-3 3-2t-1 5l-2 2h5"),
    "fontdialog charfontname fontheight": A,
    "fontcolor color": A + box(3, 19, 18, 3, "red"),
    "charbackcolor": line("M5 15L15 3l6 5-10 10H5ZM5 15l2 3") + box(2, 19, 20, 3, "gold"),
    "backgroundcolor tablecellbackgroundcolor fillcolor fillstyle": line("M3 11l7-7 9 8-8 6ZM6 3l6 6") + box(3, 19, 18, 3, "blue"),
    "alignleft startpara objectalignleft commonalignleft": KDE["format-justify-left"],
    "alignhorizontalcenter centerpara commonalignhorizontalcenter aligncenter": KDE["format-justify-center"],
    "alignright endpara objectalignright commonalignright": KDE["format-justify-right"],
    "alignblock justifypara commonalignjustified": KDE["format-justify-fill"],
    "defaultbullet": KDE["format-list-unordered"],
    "defaultnumbering": KDE["format-list-ordered"],
    "incrementindent": KDE["format-indent-more"],
    "decrementindent": KDE["format-indent-less"],
    "linespacing spacing": line("M11 5h10M11 12h10M11 19h10M5 4v16M2 7l3-3 3 3M2 17l3 3 3-3"),
    "controlcodes paragraphdialog": line("M19 4H9a5 5 0 0 0 0 10h2M11 4v17M16 4v17") + box(4,4,7,10),
    "wraptext": line("M3 5h17M3 11h13q6 0 5 5t-10 2l3-3M11 18l3 3M3 18h3"),
    "insertgraphic": PICTURE,
    "inserttable addtable": TABLE,
    "insertobjectchart drawchart chartmenu": KDE["view-statistics"],
    "insertobjectstarmath insertmath": SIGMA,
    "insertavmedia": KDE["media-playback-start"],
    "text drawtext addtextbox": KDE["insert-text"],
    "verticaltext": line("M5 4h14M12 4v12M8 12l4 4 4-4M7 21h10"),
    "insertpagebreak insertbreak": line("M5 8V3h14v5M5 16v5h14v-5M2 12h4M10 12h4M18 12h4", width=2.3),
    "insertfootnote insertendnote": line("M3 5h17M3 10h14M3 17h6M16 16l2-2v7M16 21h4"),
    "charmapcontrol insertsymbol": line("M4 17v3h6v-3a7 7 0 1 1 4 0v3h6v-3"),
    "gallery": KDE["view-list-icons"],
    "insertindexesentry": KDE["insert-table-of-contents"],
    "line": line("M4 20L20 4", width=2.6),
    "linestyle xlinestyle": line("M3 5h18M3 12h8M15 12h6M3 19h2M10 19h3M18 19h3"),
    "linewidth": line("M3 5h18") + box(2, 10, 20, 3) + box(2, 17, 20, 5),
    "framelinecolor xlinecolor": line("M4 15L16 3l4 4-11 11H4Z") + box(2, 19, 20, 3, "blue"),
    "selectobject drawselect": line("M5 3l15 10-7 1-3 7ZM13 14l5 7"),
    "basicshapes insertdraw shapesmenu": line("M3 3h11v11H3Z") + dot(16, 16, 6, "blue"),
    "symbolshapes": line("M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0ZM8 15q4 4 8 0") + dot(9,9) + dot(15,9),
    "starshapes": KDE["non-starred"],
    "arrowshapes linearrowend": line("M3 12h17M13 5l7 7-7 7", width=2.8),
    "calloutshapes drawcaption": KDE["view-conversation-balloon"],
    "crop": line("M6 2v16h16M2 6h16v16"),
    "toggleobjectrotatemode": KDE["object-rotate-right"],
    "transformdialog": line("M6 4h12M6 20h12M4 6v12M20 6v12") + "".join(box(x,y,5,5,"blue",1) for x in (2,17) for y in (2,17)),
}
SHEETS = {
    "autosum": SIGMA,
    "functiondialog functionbox insertformula": FX,
    "calculate": line("M5 8h14M5 16h14", "blue", 3.2),
    "datasort tablesort sortdialog": KDE["view-sort"],
    "sortascending sortup": KDE["view-sort-ascending"],
    "sortdescending sortdown": KDE["view-sort-descending"],
    "datafilterautofilter autofilter datafilterstandardfilter datafilterspecialfilter": KDE["view-filter"],
    "datadatapilotrun datapilotmenu": line("M4 4h16v16H4ZM4 10h16M10 4v16") + box(12,12,6,6,"blue"),
    "dataarearefresh dataproviderrefresh": KDE["view-refresh"],
    "freezepanes freezepanesfirstcolumn freezepanesfirstrow": line("M4 4h16v16H4Z") + line("M4 10h16M10 4v16", "blue", 3),
    "splitwindow": KDE["view-split-left-right"],
    "togglesheetgrid gridvisible griduse": OUTLINE,
    "togglemergecells mergecells mergecellsmenu": line("M3 6h18v12H3Z") + line("M5 12h5m-2-2 2 2-2 2M19 12h-5m2-2-2 2 2 2", "blue", 1.8),
    "splitcell": line("M3 6h18v12H3ZM12 6v12", "blue"),
    "setborderstyle": line("M4 4h16v16H4ZM4 12h16M12 4v16", width=2.2),
    "numberformatpercent": PERCENT,
    "numberformatcurrency numberformatcurrencysimple": line("M18 5a8 9 0 1 0 0 14M3 10h12M3 14h10", "green", 2.4),
    "numberformatdate insertcurrentdate": KDE["view-calendar"],
    "numberformattime insertcurrenttime": KDE["view-history"],
    "numberformatdecimal": dot(6, 17, 2) + line("M12 9a4 4 0 0 1 8 0v6a4 4 0 0 1-8 0Z"),
    "numberformatincdecimals": dot(3, 17) + line("M7 8v8a2 2 0 0 0 4 0V8a2 2 0 0 0-4 0ZM15 12h7M18.5 8v8"),
    "numberformatdecdecimals": dot(3, 17) + line("M7 8v8a2 2 0 0 0 4 0V8a2 2 0 0 0-4 0ZM15 12h7"),
    "formatcelldialog": line("M3 4h18v15H3ZM3 10h18M10 4v15") + box(12, 12, 7, 5, "gold", 1),
    "conditionalformatmenu": box(3, 4, 18, 4, "green") + box(3, 10, 13, 4, "gold") + box(3, 16, 8, 4, "red"),
    "viewdatasourcebrowser": line("M4 6c0-5 16-5 16 0s-16 5-16 0v12c0 5 16 5 16 0V6M4 12c0 5 16 5 16 0"),
    "presentation": SLIDE + line("M10 8l4 2-4 2Z", "blue", 2.5),
    "presentationcurrentslide": SLIDE + line("M8 8h8M8 12h5", "blue"),
    "slidesetup": line("M3 4h18v16H3ZM7 8h10M7 12h3M7 16h4"),
    "slidemasterpage presentationlayout": line("M3 4h18v16H3ZM3 9h18M12 9v11") + box(5, 5, 14, 3, "blue"),
    "insertpage insertslide": line("M8 19H3V5H21V9") + PLUS,
    "deletepage deleteslide": line("M8 19H3V5H21V9") + CROSS,
    "duplicatepage duplicateslide duplicatesheet": KDE["document-duplicate"],
    "animationeffects customanimation": line("M3 4h11M3 9h6M3 15h4M11 11l9 5-9 5Z"),
    "displaymode": line("M3 3h18v18H3ZM3 8h18M9 8v13"),
}
for direction, names in enumerate(("aligntop cellverttop alignup", "alignverticalcenter cellvertcenter alignvcenter alignmiddle", "alignbottom cellvertbottom aligndown")):
    y = (8, 10, 12)[direction]
    SHEETS[names] = line(f"M3 {3+direction*9}h18M7 {y}h10M7 {y+4}h10")
for axis, orientation in (("columns", ""), ("rows", ' transform="rotate(90 12 12)"')):
    for edge, x in (("before", 15), ("after", 2)):
        y = 13 if x == 2 else 3
        shape = line(f"M{x} 4h7v16h-7Z") + line(f"M{y} 12h8m-4-4v8", "blue", 2.5)
        SHEETS["insert"+axis+edge] = f'<g{orientation}>{shape}</g>'
    SHEETS["delete"+axis] = f'<g{orientation}>' + line("M3 4h7v16H3Z") + CROSS + "</g>"

COMMANDS = {**DOCUMENTS, **TEXT_TOOLS, **SHEETS}
