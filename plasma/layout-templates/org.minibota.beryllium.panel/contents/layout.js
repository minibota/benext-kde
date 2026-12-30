// One template for the installer, Global Theme and Add Panel.
var workspaces = "org.minibota.beryllium.workspaces"
var pulse = "org.minibota.beryllium.pulse"
var kickoff = "org.kde.plasma.kickoff"
var tasks = "org.kde.plasma.taskmanager"
var tray = "org.kde.plasma.systemtray"
var clock = "org.kde.plasma.digitalclock"
var layoutItems = [
    [kickoff, {icon: "benext-launcher", menuLabel: ""}],
    [workspaces, {compact: true}],
    [tasks, {
        maxStripes: 1, maxTextLines: 1, fill: true, interactiveMute: true,
        onlyGroupWhenFull: true, showOnlyCurrentDesktop: true, launchers: []
    }],
    ["org.kde.plasma.marginsseparator", {}],
    [pulse, {}],
    [tray, {}],
    [clock, {
        showDate: false, use24hFormat: 2, showSeconds: 0,
        autoFontAndSize: false, fontSize: 48, fontWeight: 500, italicText: false,
        fontStyleName: "Condensed Medium",
        fontFamily: typeof berylliumClockFamily === "string" ? berylliumClockFamily : "Noto Sans"
    }]
]

function berylliumOwner(item) {
    item.currentConfigGroup = ["Beryllium"]
    return item.readConfig("Owner", "")
}

function markOwned(item, owner) {
    item.currentConfigGroup = ["Beryllium"]
    item.writeConfig("Owner", owner)
    if (berylliumOwner(item) !== owner) throw new Error("Could not identify the new component.")
}

function berylliumWidgetIds(panel) {
    return panel.widgets().map(function (w) { return w.id }).sort()
}

function findWidget(container, type) {
    return container && container.widgets().filter(function (w) { return w.type === type })[0]
}

function launcher(panel) {
    return findWidget(panel, kickoff) || findWidget(panel, "org.kde.plasma.kicker") ||
        findWidget(panel, "org.kde.plasma.kickerdash")
}

function taskManager(panel) {
    return findWidget(panel, tasks) || findWidget(panel, "org.kde.plasma.icontasks")
}

function defaultLauncher(panel) {
    var menu = launcher(panel)
    if (!menu || menu.type !== kickoff || menu.locked) return null
    menu.currentConfigGroup = ["General"]
    var icon = menu.readConfig("icon", "start-here-kde-symbolic")
    var label = menu.readConfig("menuLabel", "")
    if (["start-here-kde-symbolic", "start-here-kde", ""].indexOf(icon) < 0 ||
            ["", "Menu", "Men\u00fa"].indexOf(label) < 0) return null
    return {id: menu.id, icon: icon, label: label}
}

function setLauncher(panel, settings) {
    var menu = launcher(panel)
    menu.currentConfigGroup = ["General"]
    menu.writeConfig("icon", settings.icon)
    menu.writeConfig("menuLabel", settings.label)
    if (typeof menu.reloadConfig === "function") menu.reloadConfig()
}

function berylliumPlan() {
    if (locked) throw new Error("Plasma widgets are locked.")
    var bottom = panels().filter(function (p) { return p.screen === 0 && p.location === "bottom" })
    var bar = bottom[0]
    if (bar && (bottom.length !== 1 || bar.locked || bar.type !== "org.kde.panel" ||
            !taskManager(bar) || !findWidget(bar, tray)))
        throw new Error("The bottom edge must be empty or have one unlocked Plasma task panel with a system tray.")
    var desktop = desktopForScreen(0)
    if (!desktop || !desktop.id || desktop.locked)
        throw new Error("An unlocked desktop on the primary display is required.")
    var missing = layoutItems.filter(function (item) {
        if (!bar) return true
        // Never replace a user's task manager, pins, tray or clock.
        if (item[0] === kickoff) return !launcher(bar)
        return [workspaces, pulse, clock].indexOf(item[0]) >= 0 && !findWidget(bar, item[0])
    })
    var available = knownWidgetTypes
    missing.concat([[pulse]]).forEach(function (item) {
        if (Array.prototype.indexOf.call(available, item[0]) < 0)
            throw new Error("Plasma could not find " + item[0] +
                ". If you just installed the widgets, log out, sign back in and retry the installer.")
    })
    return {bar: bar, desktop: desktop, missing: missing,
            plan: {reuse: bar ? bar.id : null, desktop: desktop.id, menu: defaultLauncher(bar),
                   monitor: !findWidget(desktop, pulse),
                   missing: missing.map(function (item) { return item[0] })}}
}

// Plasma 6 ignores Widget.index. Supply the actual position at insertion time.
function addToBar(bar, type, fresh) {
    if (fresh || type === clock) return bar.addWidget(type)
    var anchor = type === pulse ? findWidget(bar, tray) : launcher(bar)
    var rect = anchor && anchor.geometry
    var x = 0
    if (rect && rect.width > 0) {
        x = rect.x + rect.width * (type === pulse ? 0.2 : 0.8)
    } else if (type === pulse) {
        return bar.addWidget(type)
    }
    return bar.addWidget(type, Math.max(0, Math.round(x)), 0, 1, 1)
}

function addDesktopPulse(desktop) {
    var screen = screenGeometry(0)
    var w = Math.min(380, screen.width - 32)
    var h = Math.min(520, screen.height - 96)
    if (w < 1 || h < 1) return desktop.addWidget(pulse)
    return desktop.addWidget(pulse, screen.width - w - 16, 16, w, h)
}

function berylliumCreate(live, owner) {
    var bar = live.bar, added = [], monitor = null
    var original = bar ? berylliumWidgetIds(bar) : []
    try {
        if (!bar) {
            bar = new Panel()
            if (!bar || !bar.id) throw new Error("Could not create the bottom panel.")
            markOwned(bar, owner)
            if (bar.screen !== 0) bar.screen = 0
            bar.location = "bottom"
            bar.height = 54
            bar.floating = false
            bar.opacity = "opaque"
            bar.hiding = "none"
            bar.lengthMode = "fill"
        }
        live.missing.forEach(function (item) {
            var widget = addToBar(bar, item[0], !live.bar)
            if (!widget || !widget.id || original.indexOf(widget.id) >= 0)
                throw new Error("Could not add " + item[0])
            added.push(widget)
            if (widget.type !== item[0]) throw new Error("Unexpected widget type for " + item[0])
            markOwned(widget, owner)
            widget.currentConfigGroup = ["General"]
            Object.keys(item[1]).forEach(function (key) { widget.writeConfig(key, item[1][key]) })
        })
        var ids = berylliumWidgetIds(bar)
        if (bar.screen !== 0 || bar.location !== "bottom" || ids.length !== original.length + added.length ||
                added.some(function (w) { return ids.indexOf(w.id) < 0 }))
            throw new Error("Plasma did not confirm the BeNext panel.")
        if (live.plan.monitor) {
            monitor = addDesktopPulse(live.desktop)
            if (!monitor || !monitor.id || monitor.type !== pulse ||
                    berylliumWidgetIds(live.desktop).indexOf(monitor.id) < 0)
                throw new Error("Could not add Pulse to the desktop.")
            markOwned(monitor, owner)
        }
        if (live.plan.menu) setLauncher(bar, {icon: layoutItems[0][1].icon, label: ""})
        return {id: bar.id, pulse: monitor ? monitor.id : null,
                widgets: added.map(function (w) { return {id: w.id, type: w.type} })}
    } catch (e) {
        if (live.plan.menu) setLauncher(bar, live.plan.menu)
        if (monitor && monitor.id) monitor.remove()
        if (live.bar) added.reverse().forEach(function (w) { w.remove() })
        else if (bar && bar.id) bar.remove()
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
