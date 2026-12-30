// The installer injects this script alongside the shared layout template.
// In merge mode we own individual applets. Never claim or remove a panel.
function mergePlan() {
    var primary = panels().filter(function (p) { return p.screen === 0 })
    function one(edge) {
        var list = primary.filter(function (p) { return p.location === edge })
        if (list.length !== 1 || list[0].type !== "org.kde.panel")
            throw new Error("Merging requires one top and one bottom Plasma panel on the primary display.")
        return list[0]
    }
    var upper = one("top"), lower = one("bottom")
    if (upper.locked) throw new Error("The top panel is locked.")
    var current = upper.widgets().map(function (w) { return w.type })
    var available = knownWidgetTypes
    var plugins = []
    berylliumBars.top.widgets.forEach(function (item) {
        var type = item[0]
        if (current.indexOf(type) !== -1) return
        if (current.length && type === "org.kde.plasma.panelspacer") return
        if (Array.prototype.indexOf.call(available, type) === -1)
            throw new Error("Plasma could not find " + type + ". Sign out, sign back in and retry the merge.")
        plugins.push(type)
    })
    return {panel: upper, plan: {target: upper.id, bottom: lower.id, plugins: plugins}}
}

function mergePanels(state) {
    var live = mergePlan()
    var panel = live.panel
    if (live.plan.target !== state.target || live.plan.bottom !== state.bottom ||
        JSON.stringify(live.plan.plugins) !== JSON.stringify(state.plugins))
        throw new Error("The panel layout changed during setup.")
    var added = []
    var original = berylliumWidgetIds(panel)
    try {
        state.plugins.forEach(function (type) {
            // The first item receives a position hint. The others append.
            var widget = type === "org.minibota.beryllium.workspaces"
                ? panel.addWidget(type, 0, 0, 1, 1) : panel.addWidget(type)
            if (!widget || !(widget.id > 0) || original.indexOf(widget.id) !== -1)
                throw new Error("Could not add " + type)
            added.push(widget)
            if (widget.type !== type) throw new Error("Unexpected widget type for " + type)
            if (type === "org.kde.plasma.panelspacer") {
                widget.currentConfigGroup = ["General"]
                widget.writeConfig("expanding", true)
            }
            widget.currentConfigGroup = ["Beryllium"]
            widget.writeConfig("Owner", state.owner)
            if (berylliumOwner(widget) !== state.owner)
                throw new Error("Could not identify the new " + type + " widget.")
        })
        var ids = berylliumWidgetIds(panel)
        return {created: added.map(function (w) {
            if (ids.indexOf(w.id) === -1) throw new Error("Plasma did not confirm the new widgets.")
            return {id: w.id, type: w.type}
        })}
    } catch (e) {
        added.reverse().forEach(function (w) { w.remove() })
        throw e
    }
}

function restoreMerge(state) {
    var panel = panels().filter(function (p) { return p.id === state.target })[0]
    if (!panel || panel.screen !== 0 || panel.location !== "top" ||
        panel.type !== "org.kde.panel" || panel.locked)
        throw new Error("The original top panel is missing, moved or locked. Check your panels.")
    var widgets = panel.widgets()
    var owned = widgets.filter(function (w) { return berylliumOwner(w) === state.owner })
    // If the previous D-Bus reply was lost, only the unique owner and the
    // planned plugin types can be used to identify our additions.
    var seen = []
    owned.forEach(function (w) {
        if (state.plugins.indexOf(w.type) < 0 || seen.indexOf(w.type) >= 0 ||
            (state.created && !state.created.some(function (entry) {
                return entry.id === w.id && entry.type === w.type
            }))) throw new Error("Unexpected BeNext widget. The panel was left unchanged.")
        seen.push(w.type)
    })
    if (state.created) state.created.forEach(function (entry) {
        var widget = widgets.filter(function (w) { return w.id === entry.id })[0]
        if (widget && (widget.type !== entry.type || berylliumOwner(widget) !== state.owner))
            throw new Error("A BeNext widget has changed. Check your panel before restoring.")
    })
    owned.forEach(function (w) { w.remove() })
    return {restored: true}
}
