// Shared by Plasma's Add Panel action, both global themes and the installer.
var berylliumWidgets = [
    ["org.kde.plasma.kickoff", {menuLabel: "Menú", icon: "start-here-kde-symbolic"}],
    ["org.kde.plasma.taskmanager", {
        maxStripes: 1, maxTextLines: 1, fill: true, interactiveMute: true,
        onlyGroupWhenFull: true, launchers: []
    }],
    ["org.kde.plasma.marginsseparator", {}],
    ["org.kde.plasma.systemtray", {}],
    ["org.kde.plasma.digitalclock", {showDate: false, use24hFormat: 2, showSeconds: 0}]
]

function berylliumOwner(panel) {
    panel.currentConfigGroup = ["Beryllium"]
    return panel.readConfig("Owner", "")
}

function berylliumCheck() {
    if (locked) throw new Error("Plasma tiene los elementos gráficos bloqueados.")
    var available = knownWidgetTypes
    berylliumWidgets.forEach(function (item) {
        if (Array.prototype.indexOf.call(available, item[0]) === -1)
            throw new Error("Falta el componente " + item[0])
    })
}

function berylliumBuild(panel, edge, owner) {
    panel.currentConfigGroup = ["Beryllium"]
    panel.writeConfig("Owner", owner)
    if (berylliumOwner(panel) !== owner) throw new Error("No se pudo identificar el panel.")
    if (panel.screen !== 0) panel.screen = 0
    panel.location = edge
    panel.height = 54
    panel.floating = false
    panel.opacity = "opaque"
    panel.hiding = "none"
    panel.lengthMode = "fill"

    berylliumWidgets.forEach(function (item) {
        var widget = panel.addWidget(item[0])
        if (!widget || !widget.id || widget.type !== item[0])
            throw new Error("No se pudo añadir " + item[0])
        widget.currentConfigGroup = ["General"]
        Object.keys(item[1]).forEach(function (key) {
            widget.writeConfig(key, item[1][key])
        })
    })
}

// When invoked from Plasma, only use a free horizontal edge. Never move a panel.
if (typeof berylliumInstaller === "undefined") {
    var primary = panels().filter(function (p) { return p.screen === 0 })
    var edges = primary.map(function (p) { return p.location })
    var edge = edges.indexOf("bottom") < 0 ? "bottom" : "top"
    if (edges.indexOf(edge) < 0 && !primary.some(berylliumOwner)) {
        berylliumCheck()
        berylliumBuild(new Panel(), edge, "manual")
    }
}
