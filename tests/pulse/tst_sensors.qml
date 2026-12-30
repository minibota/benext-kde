import QtQuick
import QtTest
import org.kde.ksysguard.sensors 1.0 as Sensors
import "../../plasma/plasmoids/org.minibota.beryllium.pulse/contents/ui" as Pulse

Item {
    width: 380
    height: 520
    Pulse.SensorSource { id: source }
    Pulse.Details { id: details; readings: source.readings; history: source.history }
    TestCase {
        name: "PulseSensors"
        when: windowShown
        function test_processes() {
            const toggle = findChild(details, "topCpu")
            const processes = findChild(details, "processes")
            verify(!processes.active)
            mouseClick(toggle)
            tryCompare(processes, "status", Loader.Ready)
            verify(processes.item.leaders.length <= 3)
            details.showing = false
            verify(!toggle.checked)
            verify(!processes.active)
            details.showing = true
            verify(!processes.active)
        }
        function test_backend() {
            verify(Sensors.SensorDataModel.Value > 0)
            verify(Sensors.SensorTreeModel.SensorId > 0)
            wait(500)
            const ids = []
            source.collect(ids)
            const readings = source.readings
            if (ids.length === 0) {
                compare(readings.volumes.length, 0)
                compare(readings.cpu, undefined)
                compare(readings.usedRam, undefined)
            }
            for (const volume of readings.volumes) {
                verify(volume.total > 0)
                verify(volume.free >= 0 && volume.free <= volume.total)
            }
        }
    }
}
