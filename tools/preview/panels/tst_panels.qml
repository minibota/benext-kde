pragma ComponentBehavior: Bound
import QtQuick
import QtTest
import org.kde.ksvg as KSvg
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3

// Static sample data. The layout lives only in this preview, never in the applets.
Item {
    id: screen
    width: 400
    height: 530
    readonly property bool night: PlasmaCore.Theme.themeName === "BerylliumDark"
    readonly property string variant: night ? "Dark" : "Light"
    readonly property string icons: "share/icons/Beryllium" + (night ? "Dark/" : "/")
    readonly property color ink: night ? "#e7ecf2" : "#202630"
    readonly property color muted: night ? "#b9c6d6" : "#526071"
    readonly property color accent: night ? "#86beff" : "#145ab3"

    component Caption: Text {
        color: screen.ink
        font.family: "Noto Sans"
        font.pixelSize: 15
        textFormat: Text.PlainText
        verticalAlignment: Text.AlignVCenter
        renderType: Text.NativeRendering
    }
    property string missingImage: ""
    component Icon: Image {
        onStatusChanged: if (status === Image.Error) screen.missingImage = source
        width: 22
        height: width
        sourceSize: Qt.size(width, height)
    }
    component ActionIcon: Icon {
        required property string name
        source: "breeze" + (screen.night ? "-dark" : "") + "/" + name + ".svg"
    }
    component Surface: KSvg.FrameSvgItem {
        width: screen.width
        imagePath: "dialogs/background"
    }
    component Heading: KSvg.FrameSvgItem {
        width: screen.width
        height: 47
        imagePath: "widgets/plasmoidheading"
        prefix: "header"
    }
    component ActionButton: PC3.Button {
        id: action
        height: 34
        contentItem: Caption {
            text: action.text
            horizontalAlignment: Text.AlignHCenter
            font.pixelSize: 14
            font.weight: Font.Medium
        }
    }
    component Tab: PC3.TabButton {
        id: tab
        height: 36
        contentItem: Caption {
            text: tab.text
            horizontalAlignment: Text.AlignHCenter
            font.pixelSize: 14
            font.weight: tab.checked ? Font.DemiBold : Font.Medium
        }
    }
    component Device: Item {
        id: device
        required property string label
        required property string name
        required property string iconName
        required property real level
        x: 18
        width: screen.width - 36
        height: 98
        Caption {
            id: section
            text: device.label
            font.weight: Font.DemiBold
            font.pixelSize: 14
            height: 22
            color: screen.accent
        }
        KSvg.SvgItem {
            x: section.width + 12
            y: 11
            width: parent.width - x
            height: 1
            imagePath: "widgets/line"
            elementId: "horizontal-line"
        }
        Caption {
            y: 29
            height: 24
            text: device.name
            font.weight: Font.Medium
        }
        Caption {
            anchors.right: parent.right
            y: 29
            height: 24
            text: device.level + " %"
            font.weight: Font.DemiBold
        }
        Icon {
            y: 64
            width: 24
            source: screen.icons + "status/symbolic/" + device.iconName + ".svg"
        }
        PC3.Slider {
            x: 37
            y: 64
            width: parent.width - x
            height: 24
            from: 0
            to: 100
            stepSize: 1
            value: device.level
        }
    }

    Surface {
        id: notification
        height: 180
        Heading {
            Icon {
                x: 16
                y: 10
                width: 28
                source: screen.icons + "apps/compact/google-chat.svg"
            }
            Caption {
                x: 53
                height: 47
                text: "Google Chat"
                font.weight: Font.DemiBold
            }
            Caption {
                x: 303
                height: 47
                text: "ahora"
                font.pixelSize: 13
                color: screen.muted
            }
            ActionIcon { x: 362; y: 13; name: "window-close" }
        }
        Caption {
            x: 18
            y: 60
            text: "Equipo de diseño"
            font.weight: Font.Bold
            font.pixelSize: 16
        }
        Caption { x: 18; y: 86; text: "Ya están listos los nuevos iconos." }
        ActionButton { x: 110; y: 128; width: 154; text: "Marcar como leído" }
        ActionButton { x: 274; y: 128; width: 108; text: "Responder" }
    }
    Surface {
        id: mixer
        y: notification.height
        height: 350
        Heading {
            Caption {
                x: 18
                height: 47
                text: "Volumen de audio"
                font.pixelSize: 16
                font.weight: Font.DemiBold
            }
            ActionIcon { x: 326; y: 13; name: "configure" }
            ActionIcon { x: 362; y: 13; name: "window-pin" }
        }
        PC3.TabBar {
            x: 16
            y: 59
            width: 368
            height: 36
            Tab { text: "Dispositivos" }
            Tab { text: "Aplicaciones" }
        }
        Device {
            y: 112
            label: "Salida"
            name: "Auriculares USB"
            iconName: "audio-volume-medium"
            level: 72
        }
        Device {
            y: 237
            label: "Entrada"
            name: "Micrófono integrado"
            iconName: "microphone-sensitivity-medium"
            level: 46
        }
    }
    TestCase {
        name: "BerylliumPanels"
        when: windowShown
        function test_render() {
            verify(PlasmaCore.Theme.themeName === "Beryllium" + screen.variant)
            verify(mixer.fromCurrentImageSet && notification.fromCurrentImageSet)
            wait(250)
            compare(screen.missingImage, "")
            let saved = 0
            function capture(item, stem) {
                verify(item.grabToImage(result => {
                    if (result.saveToFile(stem + "-" + screen.variant + ".png"))
                        ++saved
                }))
            }
            capture(notification, "notification")
            capture(mixer, "mixer")
            tryVerify(() => saved === 2)
        }
    }
}
