import QtQuick
import QtTest
import org.kde.ksvg as KSvg
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3

// Use the slider type used by Plasma's mixer. No live audio devices required.
Item {
    id: page
    width: 360
    height: 128
    KSvg.Svg { id: artwork; imagePath: "widgets/slider" }

    PC3.Slider {
        id: output
        x: 16; y: 20
        width: 328
        from: 0; to: 150; stepSize: 1
        value: 72
    }
    PC3.Slider {
        id: input
        x: 16; y: 80
        width: 328
        from: 0; to: 100; stepSize: 1
        value: 43
    }

    TestCase {
        name: "BerylliumVolume"
        when: windowShown

        function initTestCase() {
            const theme = PlasmaCore.Theme.themeName
            verify(["BerylliumLight", "BerylliumDark"].includes(theme), "Use tests/volume/run.sh")
            verify(artwork.isValid())
            const marker = theme === "BerylliumLight" ? "beryllium-light" : "beryllium-dark"
            verify(artwork.hasElement(marker),
                   "Loaded a fallback slider instead of " + theme)
            verify(artwork.hasElement("groove-center"))
            verify(artwork.hasElement("groove-highlight-center"))
            verify(artwork.hasElement("horizontal-slider-handle"))
            tryVerify(() => output.handle.width > 0 && input.handle.width > 0)
        }

        function test_slider_data() {
            return [{tag: "output", control: output}, {tag: "input", control: input}]
        }
        function test_slider(data) {
            const control = data.control
            const other = control === output ? input : output
            const initial = control.value
            const untouched = other.value
            verify(control.background.height > 0)
            verify(control.handle.width > 0)
            verify(control.handle.height > 0)
            const image = grabImage(control)
            const y = Math.floor(image.height / 2)
            verify(!Qt.colorEqual(image.pixel(Math.floor(image.width / 4), y),
                                  image.pixel(Math.floor(3 * image.width / 4), y)),
                   "Filled and empty parts of the groove must be distinguishable")
            control.forceActiveFocus(Qt.TabFocusReason)
            tryCompare(control, "activeFocus", true)
            const x = control.handle.x
            keyClick(Qt.Key_Right)
            compare(control.value, initial + 1)
            verify(control.handle.x > x)
            keyClick(Qt.Key_Left)
            compare(control.value, initial)

            control.value = control.from
            keyClick(Qt.Key_Left)
            compare(control.value, control.from)
            verify(control.handle.x >= 0)
            control.value = control.to
            keyClick(Qt.Key_Right)
            compare(control.value, control.to)
            verify(control.handle.x + control.handle.width <= control.width)

            control.enabled = false
            mouseClick(control, control.width / 2, control.height / 2)
            compare(control.value, control.to)
            control.enabled = true
            mouseClick(control, control.width / 2, control.height / 2)
            compare(control.value, control.to / 2)
            compare(other.value, untouched)
            control.value = initial
        }
    }
}
