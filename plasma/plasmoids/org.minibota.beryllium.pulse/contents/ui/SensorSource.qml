import QtQuick
import org.kde.ksysguard.sensors 1.0 as Sensors
import "Pulse.js" as Pulse

Item {
    id: source
    visible: false
    property var readings: Pulse.fromSensors({})
    property var history: []

    Timer {
        interval: 1000
        repeat: true
        running: samples.sensors.length > 0
        onTriggered: source.history = Pulse.record(source.history, source.readings, Math.floor(Date.now() / 1000))
    }

    function collect(ids, parentIndex) {
        const rows = parentIndex ? tree.rowCount(parentIndex) : tree.rowCount()
        for (let i = 0; i < rows; ++i) {
            const item = parentIndex ? tree.index(i, 0, parentIndex) : tree.index(i, 0)
            if (tree.rowCount(item)) {
                collect(ids, item)
            } else {
                const id = tree.data(item, Sensors.SensorTreeModel.SensorId)
                if (id) ids.push(id)
            }
        }
    }

    // One discovery pass per topology change, including hot-plug events.
    Sensors.SensorTreeModel {
        id: tree
        onModelReset: discover.restart()
        onRowsInserted: discover.restart()
        onRowsRemoved: discover.restart()
    }
    Timer {
        id: discover
        interval: 150
        running: true
        onTriggered: {
            const ids = []
            source.collect(ids)
            samples.sensors = Pulse.subscriptions(ids)
        }
    }

    // A single subscription for the entire widget. Coalesce individual
    // change signals before updating the two views.
    Sensors.SensorDataModel {
        id: samples
        updateRateLimit: 900
        onDataChanged: snapshot.start()
        onColumnsInserted: snapshot.start()
        onColumnsRemoved: snapshot.start()
        onModelReset: snapshot.start()
    }
    Timer {
        id: snapshot
        interval: 80
        onTriggered: {
            const data = {}
            for (let i = 0; i < samples.columnCount(); ++i) {
                const item = samples.index(0, i)
                const id = samples.data(item, Sensors.SensorDataModel.SensorId)
                const value = samples.data(item, Sensors.SensorDataModel.Value)
                if (id && value !== undefined && value !== null) {
                    data[id] = id.endsWith("/name") ? String(value) : Number(value)
                }
            }
            source.readings = Pulse.fromSensors(data)
        }
    }
}
