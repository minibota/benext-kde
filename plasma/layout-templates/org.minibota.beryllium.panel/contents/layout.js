// Both variants, the manual template and the installer share one layout.
var berylliumBars = {
    bottom: {
        height: 54,
        widgets: [
            ["org.kde.plasma.kickoff", {icon: "benext-launcher", menuLabel: ""}],
            ["org.kde.plasma.taskmanager", {
                maxStripes: 1, maxTextLines: 1, fill: true, interactiveMute: true,
                onlyGroupWhenFull: true, showOnlyCurrentDesktop: true, launchers: []
            }],
            ["org.kde.plasma.marginsseparator", {}],
            ["org.kde.plasma.systemtray", {}],
            ["org.kde.plasma.digitalclock", {
                showDate: false, use24hFormat: 2, showSeconds: 0,
                autoFontAndSize: false, fontSize: 48, fontWeight: 500, italicText: false,
                fontStyleName: "Condensed Medium",
                fontFamily: typeof berylliumClockFamily === "string" ? berylliumClockFamily : "Noto Sans"
            }]
        ]
    },
    top: {
        height: 40,
        widgets: [
            ["org.minibota.beryllium.workspaces", {}],
            ["org.kde.plasma.panelspacer", {expanding: true}],
            ["org.minibota.beryllium.pulse", {}]
        ]
    }
}

function berylliumOwner(panel) {
    panel.currentConfigGroup = ["Beryllium"]
    return panel.readConfig("Owner", "")
}

function berylliumWidgetIds(panel) {
    return panel.widgets().map(function (w) { return w.id }).sort()
}

function berylliumCheck(reuse) {
    if (locked) throw new Error("Plasma widgets are locked.")
    var available = knownWidgetTypes
    var required = berylliumBars.top.widgets
    if (!reuse) required = required.concat(berylliumBars.bottom.widgets)
    required.forEach(function (item) {
        if (Array.prototype.indexOf.call(available, item[0]) === -1)
            throw new Error("Plasma could not find " + item[0] +
                ". If you just installed the widgets, log out, sign back in and run --layout again.")
    })
}

// Return the ID of an existing task panel to preserve, or null if both edges are free.
function berylliumPlan() {
    var primary = panels().filter(function (p) { return p.screen === 0 })
    if (primary.some(berylliumOwner)) throw new Error("A BeNext panel already exists on the primary display.")
    if (primary.some(function (p) { return p.location === "top" }))
        throw new Error("A panel already occupies the top edge. No panels have changed. " +
            "If you have both panels, run python3 install.py --layout --merge-panels.")
    var bottom = primary.filter(function (p) { return p.location === "bottom" })
    if (bottom.length) {
        var items = bottom[0].widgets().map(function (w) { return w.type })
        if (bottom.length > 1 || bottom[0].type !== "org.kde.panel" ||
            (items.indexOf("org.kde.plasma.taskmanager") < 0 && items.indexOf("org.kde.plasma.icontasks") < 0) ||
            items.indexOf("org.kde.plasma.systemtray") < 0)
            throw new Error("The bottom edge must be empty or have a panel with a task manager and system tray.")
    }
    var reuse = bottom.length ? bottom[0].id : null
    berylliumCheck(reuse)
    return reuse
}

function berylliumBuild(panel, edge, owner) {
    var spec = berylliumBars[edge]
    panel.currentConfigGroup = ["Beryllium"]
    panel.writeConfig("Owner", owner)
    if (berylliumOwner(panel) !== owner) throw new Error("Could not identify the panel.")
    if (panel.screen !== 0) panel.screen = 0
    panel.location = edge
    panel.height = spec.height
    panel.floating = false
    panel.opacity = "opaque"
    panel.hiding = "none"
    panel.lengthMode = "fill"

    spec.widgets.forEach(function (item) {
        var widget = panel.addWidget(item[0])
        if (!widget || !widget.id || widget.type !== item[0])
            throw new Error("Could not add " + item[0])
        widget.currentConfigGroup = ["General"]
        Object.keys(item[1]).forEach(function (key) {
            widget.writeConfig(key, item[1][key])
        })
    })
    var ids = berylliumWidgetIds(panel)
    if (panel.screen !== 0 || panel.location !== edge || ids.length !== spec.widgets.length)
        throw new Error("Plasma did not confirm the BeNext panel.")
    return {id: panel.id, edge: edge, widgets: ids}
}

function berylliumCreate(reuse, owner) {
    var added = []
    var edges = reuse ? ["top"] : ["bottom", "top"]
    try {
        return edges.map(function (edge) {
            var panel = new Panel()
            if (!panel || !panel.id) throw new Error("Could not create the panel.")
            added.push(panel)
            return berylliumBuild(panel, edge, owner)
        })
    } catch (e) {
        // Only roll back temporary objects constructed by this invocation.
        added.reverse().forEach(function (fresh) { fresh.remove() })
        throw e
    }
}

if (typeof berylliumInstaller === "undefined") {
    try {
        berylliumCreate(berylliumPlan(), "manual")
    } catch (error) {
        // A global theme reset may leave no panel if only part of the theme was copied.
        if (!locked && !panels().some(function (p) { return p.screen === 0 }))
            loadTemplate("org.kde.plasma.desktop.defaultPanel")
        print(String(error))
    }
}
