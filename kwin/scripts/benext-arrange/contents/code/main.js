// SPDX-License-Identifier: GPL-3.0-or-later
// Explicit, one-shot arrangements only. Leave KWin's normal placement and
// interactive move/resize paths alone. No titles or geometry go to disk.
"use strict";

const gap = 8;
const pulseWidth = 410;
const originals = Object.create(null);

function eligible(w, output, desktop) {
    return w && !w.deleted && w.managed && w.normalWindow && w.output === output && w.moveable && w.resizeable &&
        !w.hidden && !w.minimized && !w.shade && !w.fullScreen && !w.maximizeMode &&
        !w.tile && !w.keepAbove && !w.keepBelow && !w.skipTaskbar && !w.specialWindow &&
        !w.move && !w.resize && !w.modal && !w.transient && !w.onAllDesktops &&
        w.desktops.length === 1 && w.desktops[0] === desktop &&
        (!w.activities.length || w.activities.indexOf(workspace.currentActivity) !== -1);
}

function copyRect(r) {
    return { x: r.x, y: r.y, width: r.width, height: r.height };
}

// Size hints apply to client space, while frameGeometry includes borders.
function fit(w, r) {
    const dx = Math.max(0, w.frameGeometry.width - w.clientGeometry.width);
    const dy = Math.max(0, w.frameGeometry.height - w.clientGeometry.height);
    if (r.width < dx + Math.max(1, w.minSize.width) || r.height < dy + Math.max(1, w.minSize.height))
        return false;
    if (w.maxSize.width > 0)
        r.width = Math.min(r.width, w.maxSize.width + dx);
    if (w.maxSize.height > 0)
        r.height = Math.min(r.height, w.maxSize.height + dy);
    return true;
}

function grid(area, count, columns) {
    const rows = Math.ceil(count / columns);
    const frames = [];
    for (let i = 0; i < count; ++i) {
        const row = Math.floor(i / columns);
        const col = i % columns;
        const across = Math.min(columns, count - row * columns);
        const x = Math.floor(col * (area.width + gap) / across);
        const y = Math.floor(row * (area.height + gap) / rows);
        frames.push({
            x: area.x + x, y: area.y + y,
            width: Math.floor((col + 1) * (area.width + gap) / across) - x - gap,
            height: Math.floor((row + 1) * (area.height + gap) / rows) - y - gap
        });
    }
    return frames;
}

function plan(windows, area, stack) {
    const count = windows.length;
    const fits = frames => windows.every((w, i) => fit(w, frames[i]));
    if (stack) {
        // Physically expose titles. Transparent decoration pixels can still intercept input.
        let step = 40;
        for (const w of windows)
            step = Math.max(step, Math.ceil(w.clientGeometry.y - w.frameGeometry.y) + 4);
        const frames = windows.map((w, i) => ({
            x: area.x + 12 * i, y: area.y + step * i,
            width: area.width - 12 * (count - 1), height: area.height - step * (count - 1)
        }));
        return fits(frames) ? frames : null;
    }
    const ideal = Math.round(Math.sqrt(count * area.width / (1.45 * area.height)));
    const columns = windows.map((w, i) => i + 1);
    columns.sort((a, b) => Math.abs(a - ideal) - Math.abs(b - ideal));
    for (const n of columns) {
        const frames = grid(area, count, n);
        if (fits(frames))
            return frames;
    }
    return null;
}

function arrange(mode) {
    const output = workspace.activeScreen;
    const desktop = typeof workspace.currentDesktopForScreen === "function"
        ? workspace.currentDesktopForScreen(output) : workspace.currentDesktop;
    const work = workspace.clientArea(KWin.MaximizeArea, output, desktop);
    const windows = [];
    for (const w of workspace.stackingOrder) {
        if (!eligible(w, output, desktop))
            continue;
        const id = String(w.internalId);
        const old = originals[id];
        const sameScreen = old && old.output === output && old.desktop === desktop;
        if (mode === "restore") {
            if (!sameScreen)
                continue;
            const r = copyRect(old.frame);
            r.width = Math.min(r.width, work.width);
            r.height = Math.min(r.height, work.height);
            if (fit(w, r)) {
                r.x = Math.max(work.x, Math.min(r.x, work.x + work.width - r.width));
                r.y = Math.max(work.y, Math.min(r.y, work.y + work.height - r.height));
                w.frameGeometry = r;
                delete originals[id];
            }
        } else if (mode !== "cycle" || (sameScreen && old.stacked)) {
            windows.push(w);
        }
    }
    const stack = mode === "stack" || mode === "cycle";
    if (windows.length < (stack ? 2 : 1))
        return;
    const area = {
        x: work.x + gap, y: work.y + gap,
        width: work.width - 2 * gap - (mode === "dashboard" ? pulseWidth : 0),
        height: work.height - 2 * gap
    };
    if (area.width <= 0 || area.height <= 0)
        return;
    if (mode === "cycle")
        windows.push(windows.shift());
    const frames = plan(windows, area, stack);
    if (!frames)
        return; // A partial layout could hide another window.
    windows.forEach((w, i) => {
        const id = String(w.internalId);
        if (!originals[id] || originals[id].output !== output || originals[id].desktop !== desktop)
            originals[id] = { frame: copyRect(w.frameGeometry), output, desktop };
        originals[id].stacked = stack;
        w.frameGeometry = frames[i];
    });
    if (mode === "cycle")
        workspace.activeWindow = windows[windows.length - 1];
}

workspace.windowRemoved.connect(w => { delete originals[String(w.internalId)]; });
function shortcut(mode, label, key) {
    registerShortcut("BeNext-" + mode, "BeNext: " + label, "Meta+Ctrl+Alt+" + key, () => arrange(mode));
}
shortcut("tile", "Tile windows", "T");
shortcut("dashboard", "Leave room for Pulse", "D");
shortcut("stack", "Stack windows", "S");
shortcut("cycle", "Cycle the stack", "N");
shortcut("restore", "Restore window positions", "R");
registerShortcut("BeNext-focus", "BeNext: Toggle focus mode", "Meta+Ctrl+Alt+F", () => {
    callDBus("org.kde.KWin", "/org/minibota/BeNext", "org.minibota.BeNext", "toggleFocus");
});
