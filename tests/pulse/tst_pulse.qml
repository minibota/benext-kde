import QtQuick
import QtTest
import "../../plasma/plasmoids/org.minibota.beryllium.pulse/contents/ui" as Pulse
import "../../plasma/plasmoids/org.minibota.beryllium.pulse/contents/ui/Pulse.js" as Logic

Item {
    id: screen
    width: 360
    height: 500
    property bool night: false
    property var sample: ({cpu:38, cores:[33,46,65,41,18,27,24,50], temperature:58,
        usedRam:12*1073741824, totalRam:32*1073741824, read:24e6, write:8e6,
        volumes:[{name:"Sistema",free:184e9,total:512e9},{name:"Datos",free:78e9,total:1000e9}]})
    Pulse.Compact { id: compact; readings: screen.sample; night: screen.night; width: 320; height: 34 }
    Pulse.Details { id: details; readings: screen.sample; night: screen.night; y: 36; width: 360; height: 464 }
    TestCase {
        name: "Pulse"
        when: windowShown
        function test_views() {
            for (const mode of ["Light","Dark"]) {
                screen.night = mode === "Dark"
                wait(80)
                compare(compact.volume.name, "Datos")
                verify(compact.low)
                const panel = grabImage(compact)
                const popup = grabImage(details)
                compare(panel.width, 320)
                compare(popup.height, 464)
                compare(popup.pixel(1,1), details.color)
            }
            screen.sample = Logic.fromSensors({})
            wait(40)
            verify(!compact.low)
            compare(compact.volume, null)
        }
        function test_model() {
            const ids = Logic.subscriptions(["disk/.*/free","disk/all/free","disk/A/free","disk/A/name",
                "disk/A/total","cpu/cpu4/usage","cpu/.*/usage","disk/all/write"])
            compare(ids, ["cpu/cpu4/usage","disk/A/free","disk/A/name","disk/A/total","disk/all/write"])
            const snapshot = Logic.fromSensors({"disk/A/total":1000,"disk/A/free":0,"disk/A/name":"Datos",
                "disk/B/free":7,"disk/C/total":20,"disk/all/free":9,"disk/all/total":100,"cpu/cpu11/usage":4,
                "cpu/cpu1/usage":81, "cpu/all/maximumTemperature":0})
            compare(snapshot.volumes.length, 1)
            verify(Logic.critical(snapshot.volumes[0]))
            verify(!Logic.critical({free:10, total:100}))
            compare(Logic.levels(snapshot, 2), [81,4])
            compare(Logic.levels(snapshot, 1), [42.5])
            compare(snapshot.temperature, undefined)
            compare(Logic.rate(undefined), "s/d")
            compare(Logic.rate(0), "0 B/s")
        }
    }
}
