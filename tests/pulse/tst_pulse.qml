import QtQuick
import QtTest
import "../../plasma/plasmoids/org.minibota.beryllium.pulse/contents/ui" as Pulse
import "../../plasma/plasmoids/org.minibota.beryllium.pulse/contents/ui/Pulse.js" as Logic

Item {
    id: screen
    width: 380
    height: 560
    property bool night: false
    property var sample: ({cpu:38, cores:[33,46,65,41,18,27,24,50], temperature:58,
        usedRam:12*1073741824, totalRam:32*1073741824, read:24e6, write:8e6, download:3.9e6, upload:450e3,
        volumes:[{name:"System",free:184e9,total:512e9},{name:"Data",free:78e9,total:1000e9}]})
    Pulse.Compact { id: compact; readings: screen.sample; night: screen.night }
    Pulse.Details {
        id: details
        readings: screen.sample
        night: screen.night
        y: 40
        history: Array.from({length: 60}, (_, i) => ({
            cpu: 35 + 20 * Math.sin(i / 4), ram: 36 + i / 8,
            read: 24e6 * (1 + Math.cos(i / 6)), write: 8e6 * (1 + Math.sin(i / 5)),
            download: 3.9e6 * (1 + Math.sin(i / 5)), upload: 450e3 * (1 + Math.cos(i / 5))
        }))
    }
    SignalSpy { id: monitor; target: details; signalName: "openMonitor" }
    TestCase {
        name: "Pulse"
        when: windowShown
        function test_views() {
            for (const mode of ["Light","Dark"]) {
                screen.night = mode === "Dark"
                wait(80)
                compare(compact.volume.name, "Data")
                verify(compact.low)
                const panel = grabImage(compact)
                const popup = grabImage(details)
                compare(panel.width, 106)
                compare(popup.height, 520)
                compare(findChild(compact, "cpu").text, "38%")
                compare(findChild(compact, "ram").text, "38%")
                verify(findChild(compact, "diskAlarm").visible)
                compare(popup.pixel(1,1), details.color)
            }
            compact.quiet = true
            verify(findChild(compact, "focusLabel").visible)
            verify(!findChild(compact, "cpu").visible)
            verify(!findChild(compact, "ram").visible)
            verify(findChild(compact, "diskAlarm").visible)
            compact.quiet = false
            mouseClick(findChild(details, "monitor"))
            compare(monitor.count, 1)
            verify(!findChild(details, "processes").active)
            screen.sample = Logic.fromSensors({})
            wait(40)
            verify(!compact.low)
            compare(compact.volume, null)
            compare(findChild(compact, "ram").text, "N/A")
            verify(!findChild(compact, "diskAlarm").visible)
        }
        function test_history() {
            const r = Logic.fromSensors({"network/all/download": 31, "network/all/upload": 25,
                "memory/physical/used": 50, "memory/physical/total": 200})
            compare(Logic.subscriptions(["network/all/download", "network/all/upload", "network/all/uploadBits"]),
                ["network/all/download", "network/all/upload"])
            compare(Logic.ramPercent(r), 25)
            compare(Logic.ramPercent({usedRam: 1, totalRam: 0}), -1)
            let history = []
            for (let second = 0; second < 70; ++second) history = Logic.record(history, r, second)
            compare(history.length, 60)
            compare(history[0].second, 10)
            compare(history[59].download, 31)
            compare(history[59].upload, 25)
            compare(history[59].ram, 25)
            history = Logic.record(history, {cpu: 27}, 69)
            compare(history[59].cpu, 27)
            compare(history[58].second, 68)
            history = Logic.record(history, r, 72)
            compare(history[58].cpu, undefined)
            compare(Logic.record(history, r, 2000).length, 1)
            compare(Logic.record(history, r, 0).length, 1)
        }
        function test_model() {
            const ids = Logic.subscriptions(["disk/.*/free","disk/all/free","disk/A/free","disk/A/name",
                "disk/A/total","cpu/cpu4/usage","cpu/.*/usage","disk/all/write"])
            compare(ids, ["cpu/cpu4/usage","disk/A/free","disk/A/name","disk/A/total","disk/all/write"])
            const snapshot = Logic.fromSensors({"disk/A/total":1000,"disk/A/free":0,"disk/A/name":"Data",
                "disk/B/free":7,"disk/C/total":20,"disk/all/free":9,"disk/all/total":100,"cpu/cpu11/usage":4,
                "cpu/cpu1/usage":81, "cpu/all/maximumTemperature":0})
            compare(snapshot.volumes.length, 1)
            verify(Logic.critical(snapshot.volumes[0]))
            verify(!Logic.critical({free:10, total:100}))
            compare(Logic.levels(snapshot, 2), [81,4])
            compare(Logic.levels(snapshot, 1), [42.5])
            compare(snapshot.temperature, undefined)
            compare(Logic.rate(undefined), "N/A")
            compare(Logic.rate(0), "0 B/s")
        }
    }
}
