import QtQuick
import QtTest

Item {
    id: screen
    width: 1280
    height: 720

    Loader { id: loader; anchors.fill: parent }
    TestCase {
        name: "BeNextSplash"
        when: windowShown
        function test_stages_data() {
            return [{tag: "Light", night: false}, {tag: "Dark", night: true}]
        }
        function test_stages(data) {
            loader.source = "../../plasma/look-and-feel/org.minibota.beryllium."
                + data.tag.toLowerCase() + "/contents/splash/Splash.qml"
            tryCompare(loader, "status", Loader.Ready)
            const page = loader.item
            compare(findChild(page, "brandLabel").text, "BeNext")
            compare(page.night, data.night)
            compare(page.stage, 0)
            tryCompare(page.children[0], "status", Image.Ready)
            const panel = page.children[1]
            const bars = panel.children[1].children[0].children
            verify(!Qt.colorEqual(bars[0].color, bars[3].color))
            page.stage = 3
            tryCompare(bars[3], "color", bars[0].color)
            verify(!Qt.colorEqual(bars[3].color, bars[4].color))
            compare(panel.opacity, 1)
            grabImage(screen).save("splash-" + data.tag + ".png")
            page.stage = 6
            tryCompare(panel, "opacity", 0)
        }
    }
}
