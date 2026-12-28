import QtQuick
import QtTest
import org.kde.ksysguard.sensors 1.0 as Sensors
import "../../plasma/plasmoids/org.minibota.beryllium.pulse/contents/ui" as Pulse

Item {
    Pulse.SensorSource { id: source }
    TestCase {
        name: "PulseSensors"
        when: windowShown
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
