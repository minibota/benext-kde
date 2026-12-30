.pragma library

// SensorTreeModel also contains virtual groups, e.g. disk/.*/free.
// Only subscribe to actual devices, never to the regular expressions.
function subscriptions(ids) {
    const fixed = ["cpu/all/usage", "cpu/all/maximumTemperature", "memory/physical/used",
                   "memory/physical/total", "disk/all/read", "disk/all/write",
                   "network/all/download", "network/all/upload"]
    return ids.filter(id => fixed.includes(id) || /^cpu\/cpu\d+\/usage$/.test(id)
        || /^disk\/(?!all\/)[^/*]+\/(free|total|name)$/.test(id)).sort()
}

function valid(value) {
    return typeof value === "number" && Number.isFinite(value) && value >= 0
}

function fromSensors(data) {
    const cores = [], volumes = []
    const ids = Object.keys(data)
    for (const id of ids) {
        const match = /^cpu\/cpu(\d+)\/usage$/.exec(id)
        if (match && valid(data[id])) {
            cores.push({id: Number(match[1]), value: data[id]})
        } else if (id.startsWith("disk/") && id.endsWith("/free")) {
            const prefix = id.slice(0, -4)
            const total = data[prefix + "total"]
            const free = data[id]
            // Missing readings are not zero, nor should an aggregate be
            // displayed alongside its constituents or mistaken for root.
            if (prefix !== "disk/all/" && valid(total) && total > 0 && valid(free) && free <= total) {
                volumes.push({name: String(data[prefix + "name"] || "Disk " + (volumes.length + 1)), free, total})
            }
        }
    }
    const temp = data["cpu/all/maximumTemperature"]
    return {
        cpu: data["cpu/all/usage"],
        cores: cores.sort((a,b) => a.id - b.id).map(c => c.value),
        temperature: temp > 0 ? temp : undefined,
        usedRam: data["memory/physical/used"], totalRam: data["memory/physical/total"],
        read: data["disk/all/read"], write: data["disk/all/write"], volumes,
        download: data["network/all/download"], upload: data["network/all/upload"]
    }
}

function critical(v) {
    return v && v.free < v.total * .10
}

function priority(volumes) {
    return volumes.reduce((lowest, v) => !lowest || v.free / v.total < lowest.free / lowest.total ? v : lowest, null)
}

function percent(v) {
    return valid(v) && v <= 100 ? Math.round(v) + " %" : "N/A"
}

function size(bytes, binary) {
    if (!valid(bytes)) return "N/A"
    const k = binary ? 1024 : 1000
    const units = binary ? ["B","KiB","MiB","GiB","TiB","PiB"] : ["B","kB","MB","GB","TB","PB"]
    let n = 0
    while (bytes >= k && n < units.length - 1) { bytes /= k; ++n }
    return bytes.toLocaleString(Qt.locale(), "f", n > 0 && bytes < 10 && !Number.isInteger(bytes) ? 1 : 0)
        + " " + units[n]
}

function rate(bytes) {
    return valid(bytes) ? size(bytes, false) + "/s" : "N/A"
}

function levels(readings, limit) {
    const values = readings.cores.length ? readings.cores : valid(readings.cpu) ? [readings.cpu] : []
    if (values.length <= limit) return values
    const groups = []
    // Bound the bar count on large machines without dropping CPUs.
    for (let i=0; i<limit; ++i) {
        const slice = values.slice(Math.floor(i*values.length/limit), Math.floor((i+1)*values.length/limit))
        groups.push(slice.reduce((sum,v) => sum + v, 0) / slice.length)
    }
    return groups
}

function ramPercent(r) {
    return valid(r.usedRam) && valid(r.totalRam) && r.totalRam > 0 && r.usedRam <= r.totalRam
        ? r.usedRam / r.totalRam * 100 : -1
}

// Keep one minute in memory. A gap (e.g. suspend) must not look like
// continuous activity or allocate an unbounded array of missing samples.
function record(history, r, second) {
    const last = history[history.length - 1]
    const elapsed = last ? second - last.second : 1
    const next = elapsed < 0 || elapsed >= 60 ? [] : history.slice(-60)
    if (elapsed === 0) next.pop()
    if (elapsed > 1 && elapsed < 60) {
        for (let i = 1; i < elapsed; ++i) next.push({})
    }
    next.push({second, cpu: r.cpu, ram: ramPercent(r), read: r.read, write: r.write,
               download: r.download, upload: r.upload})
    return next.slice(-60)
}
