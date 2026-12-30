// The 0.x installer either built panels (v2) or added individually marked
// applets to a user's panel (v3). Keep the original ownership boundaries.
function legacyBottom(previous) {
    if (!previous || !previous.created || previous.version === 3 || previous.reuse) return null
    return previous.version === 2 ? previous.created[0] : previous.created
}

function checkBottom(previous, bar) {
    if (!previous) return
    var owned = legacyBottom(previous)
    var id = owned ? owned.id : previous.reuse || previous.bottom
    if (bar && id && bar.id !== id)
        throw new Error("The original bottom panel has been replaced. Check your panel backup.")
    if (owned && bar && berylliumOwner(bar) !== previous.owner)
        throw new Error("The original BeNext bottom panel has lost its ownership marker.")
}

function checkPanel(bar, edge) {
    if (bar.type !== "org.kde.panel" || bar.screen !== 0 || bar.location !== edge || bar.locked)
        throw new Error("A saved " + edge + " panel has moved or is locked.")
}

function markedItems(container, owner, records) {
    var items = container.widgets()
    var marked = items.filter(function (w) { return berylliumOwner(w) === owner })
    records.forEach(function (record) {
        var match = items.filter(function (w) { return w.id === record.id })[0]
        if (match && (match.locked || match.type !== record.type || berylliumOwner(match) !== owner))
            throw new Error("A BeNext widget has changed. Check its type, lock and ownership.")
    })
    if (marked.some(function (w) {
        return !records.some(function (r) { return r.id === w.id && r.type === w.type })
    })) throw new Error("Unexpected BeNext widget. Check the original panel.")
    return marked
}

// Validate every removal up front. Run it only once all additions succeeded.
function oldTop(previous, migrating) {
    if (!previous || !previous.version) return null
    var merge = previous.version === 3
    if (!previous.created && !merge) throw new Error("Unconfirmed layout. Check your panels.")
    var record = merge ? null : previous.created[previous.created.length - 1]
    var id = merge ? previous.target : record.id
    var top = panels().filter(function (p) { return p.id === id })[0]
    if (!top) return null
    checkPanel(top, "top")
    var items = top.widgets(), owned
    if (merge) {
        var records = previous.created
        if (!records) {
            var names = []
            records = items.filter(function (w) { return berylliumOwner(w) === previous.owner }).map(function (w) {
                if (previous.plugins.indexOf(w.type) < 0 || names.indexOf(w.type) >= 0)
                    throw new Error("Unexpected widget in an unconfirmed layout.")
                names.push(w.type)
                return {id: w.id, type: w.type}
            })
        }
        owned = markedItems(top, previous.owner, records)
    } else {
        if (berylliumOwner(top) !== previous.owner)
            throw new Error("The BeNext top panel has lost its ownership marker.")
        owned = items.filter(function (w) {
            return record.widgets.indexOf(w.id) >= 0 &&
                [workspaces, "org.kde.plasma.panelspacer", pulse].indexOf(w.type) >= 0
        })
        if (owned.some(function (w) { return w.locked })) throw new Error("Unlock the BeNext widgets first.")
    }
    // A v3 merge only added a spacer to a previously empty top panel.
    var complete = !merge || previous.plugins.indexOf("org.kde.plasma.panelspacer") >= 0
    return function () {
        if (migrating && complete && owned.length === items.length && (!merge || owned.length))
            top.remove()
        else
            owned.forEach(function (w) { w.remove() })
    }
}

function samePlan(current, plan) {
    var a = current.menu, b = plan.menu
    return current.reuse === plan.reuse && current.desktop === plan.desktop &&
        current.monitor === plan.monitor && current.missing.join() === plan.missing.join() &&
        ((!a && !b) || (a && b && a.id === b.id && a.icon === b.icon && a.label === b.label))
}

// A missing D-Bus reply does not say whether Plasma applied the transaction.
// Accept only a completely unchanged plan or a fully identifiable installation.
function recoverSingle(state) {
    var live = berylliumPlan(), plan = state.plan
    function additions(container) {
        if (!container) return []
        return container.widgets().filter(function (w) { return berylliumOwner(w) === state.owner })
    }
    var items = additions(live.bar), monitors = additions(live.desktop)
    var taggedBars = panels().filter(function (p) { return berylliumOwner(p) === state.owner })
    if (!items.length && !monitors.length && !taggedBars.length && samePlan(live.plan, plan))
        return {retry: true}
    if (!live.bar || live.plan.desktop !== plan.desktop || live.plan.monitor || live.missing.length ||
            (plan.reuse ? live.bar.id !== plan.reuse || taggedBars.length :
                taggedBars.length !== 1 || taggedBars[0].id !== live.bar.id) ||
            monitors.length !== (plan.monitor ? 1 : 0) || (monitors.length && monitors[0].type !== pulse) ||
            items.map(function (w) { return w.type }).sort().join() !== plan.missing.slice().sort().join())
        throw new Error("Unconfirmed layout. Inspect the panel and desktop before changing the backup.")
    if (plan.reuse) checkBottom(state.previous, live.bar)
    var retire = oldTop(state.previous, true)
    if (retire) retire()
    return {created: {id: live.bar.id, pulse: monitors.length ? monitors[0].id : null,
            widgets: items.map(function (w) { return {id: w.id, type: w.type} })}}
}

function installSingle(state) {
    var retire, created
    try {
        var live = berylliumPlan()
        if (!samePlan(live.plan, state.plan))
            throw new Error("The panel layout changed during setup.")
        checkBottom(state.previous, live.bar)
        retire = oldTop(state.previous, true)
        created = berylliumCreate(live, state.owner)
    } catch (e) {
        // A validation failure or rolled-back creation can be retried. Never
        // discard the tracking record for an interrupted or lost D-Bus reply.
        return {rolledBack: e.message || String(e)}
    }
    if (retire) retire()
    return {created: created}
}

function restoreSingle(state) {
    var all = panels(), previous = state.previous, created = state.created
    var bar = all.filter(function (p) { return p.id === created.id })[0]
    var desktop = desktopById(state.plan.desktop)
    var monitor = null
    if (desktop && created.pulse) {
        monitor = markedItems(desktop, state.owner, [{id: created.pulse, type: pulse}])[0]
        if (monitor && desktop.locked) throw new Error("Unlock the desktop first.")
    }
    var old = state.plan.reuse && legacyBottom(previous)
    var whole = !state.plan.reuse || old
    var token = old ? previous.owner : state.owner
    // A v2 top panel with later user additions intentionally survives migration.
    var retainedTop = old && previous.version === 2 ? previous.created[1].id : null
    if (whole && all.some(function (p) {
        return p.id !== created.id && p.id !== retainedTop && berylliumOwner(p) === token
    }))
        throw new Error("Duplicate BeNext panel. Resolve it before restoring.")
    var additions = [], resetMenu = false
    if (bar) {
        checkPanel(bar, "bottom")
        additions = markedItems(bar, state.owner, created.widgets)
        if (whole) {
            var expected = created.widgets.map(function (entry) { return entry.id })
            if (old) expected = expected.concat(old.widgets)
            if (berylliumOwner(bar) !== token ||
                    JSON.stringify(berylliumWidgetIds(bar)) !== JSON.stringify(expected.sort()))
                throw new Error("Panel ownership or membership changed. Check your widgets before restoring.")
        } else if (state.plan.menu) {
            var menu = launcher(bar)
            if (menu && menu.id === state.plan.menu.id && !menu.locked) {
                menu.currentConfigGroup = ["General"]
                resetMenu = menu.readConfig("icon", "") === layoutItems[0][1].icon &&
                    menu.readConfig("menuLabel", "") === ""
            }
        }
    }
    if (previous && !previous.version) restoreLegacy(all, previous.old, bar)
    if (bar && whole) bar.remove()
    else {
        if (resetMenu) setLauncher(bar, state.plan.menu)
        additions.forEach(function (w) { w.remove() })
    }
    if (monitor) monitor.remove()
    return {restored: true}
}
