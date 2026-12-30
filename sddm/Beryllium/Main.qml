import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Rectangle {
    id: root
    readonly property bool dark: config.Mode === "Dark"
    readonly property color panel: dark ? "#262d38" : "#eef0f4"
    readonly property color surface: dark ? "#191f28" : "#ffffff"
    readonly property color outline: dark ? "#667489" : "#8894a5"
    readonly property color ink: dark ? "#edf2fa" : "#202630"
    readonly property color focusRing: dark ? "#86beff" : "#075abf"
    readonly property color accent: "#1463c5"
    readonly property bool hasPower: sddm.canSuspend || sddm.canReboot || sddm.canPowerOff
    property bool busy: false
    property string errorMessage: ""

    color: dark ? "#0a2249" : "#33699a"
    Image {
        objectName: "wallpaper"
        anchors.fill: parent
        source: config.Background || ""
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
        cache: false
    }

    function submit() {
        if (busy || session.currentIndex < 0 || !session.count)
            return
        if (!account.text.trim()) {
            account.forceActiveFocus()
            return
        }
        errorMessage = ""
        busy = true
        sddm.login(account.text.trim(), password.text, session.currentIndex)
        password.clear()
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.busy = false
            root.errorMessage = qsTr("No se pudo iniciar sesión. Inténtalo de nuevo.")
            password.clear()
            password.forceActiveFocus()
        }
        function onLoginSucceeded() {
            password.clear()
        }
    }

    Component.onCompleted: {
        if (account.text.length)
            password.forceActiveFocus()
        else
            account.forceActiveFocus()
    }

    component Caption: Text {
        color: root.ink
        font.pixelSize: 14
        font.weight: Font.Medium
        textFormat: Text.PlainText
    }

    component Field: TextField {
        id: field
        Layout.fillWidth: true
        implicitHeight: 38
        leftPadding: 11
        rightPadding: 11
        enabled: !root.busy
        color: root.ink
        selectionColor: root.accent
        selectedTextColor: "white"
        font.pixelSize: 16
        background: Rectangle {
            radius: 4
            color: root.surface
            border.width: field.activeFocus ? 2 : 1
            border.color: field.activeFocus ? root.focusRing : root.outline
        }
    }

    component Picker: ComboBox {
        id: picker
        Layout.fillWidth: true
        Layout.preferredWidth: 1
        implicitHeight: 36
        enabled: !root.busy && count > 0
        font.pixelSize: 14
        palette.text: root.ink
        palette.windowText: root.ink
        palette.buttonText: root.ink
        palette.window: root.surface
        palette.highlight: root.accent
        palette.highlightedText: "white"
        palette.light: root.panel
        palette.midlight: root.surface
        palette.dark: root.ink
        palette.mid: root.outline
        background: Rectangle {
            color: root.surface
            radius: 4
            border.color: picker.activeFocus || picker.hovered ? root.focusRing : root.outline
            border.width: picker.activeFocus ? 2 : 1
        }
    }

    component ActionButton: Button {
        id: action
        property bool primary: false
        implicitHeight: 37
        leftPadding: 16
        rightPadding: 16
        enabled: !root.busy
        font.pixelSize: 14
        font.weight: Font.DemiBold
        palette.buttonText: primary ? "white" : root.ink
        background: Rectangle {
            radius: 4
            color: action.primary ? (action.down ? "#09478f" : action.hovered ? "#0b55b9" : root.accent)
                                  : action.down ? root.panel : root.surface
            border.width: action.visualFocus ? 2 : 1
            border.color: action.visualFocus ? (action.primary ? "#ffcd36" : root.focusRing)
                                           : action.primary ? "#0b52ad" : root.outline
        }
    }

    Flickable {
        anchors.fill: parent
        contentWidth: width
        contentHeight: Math.max(height, card.height + 60)
        boundsBehavior: Flickable.StopAtBounds
        clip: true

        Rectangle {
            id: card
            width: Math.min(422, parent.width - 24)
            height: form.implicitHeight + 44
            x: Math.round((parent.width - width) / 2)
            y: Math.round((parent.height - height + title.height) / 2)
            color: root.panel
            radius: 5
            border.color: root.dark ? "#a5b1c2" : "#273547"

            Rectangle {
                id: title
                anchors.bottom: parent.top
                anchors.bottomMargin: -1
                width: brandLabel.x + brandLabel.implicitWidth + 18
                height: 33
                radius: 4
                border.color: "#252319"
                gradient: Gradient {
                    GradientStop { position: 0; color: "#ffe66e" }
                    GradientStop { position: 1; color: "#ffc521" }
                }
                // A fixed lock glyph, independent of the installed icon theme.
                Rectangle {
                    x: 17; y: 8
                    width: 10; height: 12; radius: 5
                    color: "transparent"
                    border.width: 2
                    border.color: "#252319"
                }
                Rectangle {
                    x: 15; y: 15
                    width: 14; height: 10; radius: 2
                    color: "#252319"
                    Rectangle { anchors.centerIn: parent; width: 2; height: 5; color: "#ffcd36" }
                }
                Text {
                    id: brandLabel
                    objectName: "brandLabel"
                    anchors.verticalCenter: parent.verticalCenter
                    x: 42
                    text: "BeNext"
                    font.pixelSize: 17
                    font.weight: Font.Bold
                    color: "#151619"
                }
            }

            ColumnLayout {
                id: form
                anchors.centerIn: parent
                width: parent.width - 44
                spacing: 6

                Caption { id: accountLabel; text: qsTr("Usuario") }
                Field {
                    id: account
                    objectName: "account"
                    Accessible.name: accountLabel.text
                    text: userModel.lastUser || ""
                    onAccepted: password.forceActiveFocus()
                }

                RowLayout {
                    Layout.topMargin: 6
                    Caption { id: passwordLabel; text: qsTr("Contraseña") }
                    Item { Layout.fillWidth: true }
                    Caption {
                        visible: keyboard.capsLock
                        color: root.dark ? "#ffcd36" : "#894800"
                        text: qsTr("Bloq Mayús activo")
                    }
                }
                Field {
                    id: password
                    objectName: "password"
                    Accessible.name: passwordLabel.text
                    echoMode: TextInput.Password
                    passwordMaskDelay: 0
                    inputMethodHints: Qt.ImhHiddenText | Qt.ImhSensitiveData | Qt.ImhNoPredictiveText
                    onAccepted: root.submit()
                    onTextEdited: root.errorMessage = ""
                    Keys.onEscapePressed: clear()
                }

                GridLayout {
                    Layout.fillWidth: true
                    Layout.topMargin: 6
                    columns: layoutPicker.visible ? 2 : 1
                    columnSpacing: 12
                    rowSpacing: 6
                    Caption { id: sessionLabel; text: qsTr("Sesión") }
                    Caption { id: layoutLabel; text: qsTr("Teclado"); visible: layoutPicker.visible }
                    Picker {
                        id: session
                        objectName: "session"
                        Accessible.name: sessionLabel.text
                        model: sessionModel
                        textRole: "name"
                        currentIndex: count ? Math.max(0, Math.min(count - 1, sessionModel.lastIndex)) : -1
                    }
                    Picker {
                        id: layoutPicker
                        objectName: "keyboardLayout"
                        Accessible.name: layoutLabel.text
                        visible: keyboard.enabled && count > 0
                        model: keyboard.layouts
                        textRole: "longName"
                        currentIndex: keyboard.currentLayout
                        onActivated: index => keyboard.currentLayout = index
                    }
                }

                Caption {
                    objectName: "errorMessage"
                    Layout.fillWidth: true
                    Layout.topMargin: 6
                    wrapMode: Text.Wrap
                    visible: text.length > 0
                    color: root.dark ? "#ffacac" : "#a22539"
                    text: session.count ? root.errorMessage : qsTr("No hay sesiones disponibles.")
                    Accessible.role: Accessible.AlertMessage
                }
                Rectangle {
                    Layout.fillWidth: true
                    Layout.topMargin: 12
                    Layout.bottomMargin: 9
                    implicitHeight: 1
                    color: root.outline
                    opacity: 0.45
                }
                RowLayout {
                    ActionButton {
                        id: power
                        objectName: "powerButton"
                        text: qsTr("Energía")
                        visible: root.hasPower
                        onClicked: powerMenu.open()
                        Menu {
                            id: powerMenu
                            y: -height - 4
                            palette.window: root.surface
                            palette.light: root.dark ? "#304866" : "#cfe5ff"
                            palette.midlight: root.panel
                            palette.dark: root.outline
                            palette.windowText: root.ink
                            palette.text: root.ink
                            palette.highlight: root.accent
                            palette.highlightedText: "white"
                            MenuItem { text: qsTr("Suspender"); enabled: sddm.canSuspend; onTriggered: sddm.suspend() }
                            MenuItem { text: qsTr("Reiniciar"); enabled: sddm.canReboot; onTriggered: sddm.reboot() }
                            MenuItem { text: qsTr("Apagar"); enabled: sddm.canPowerOff; onTriggered: sddm.powerOff() }
                        }
                    }
                    Item { Layout.fillWidth: true }
                    ActionButton {
                        objectName: "loginButton"
                        primary: true
                        enabled: !root.busy && session.count > 0 && !!account.text.trim()
                        opacity: enabled ? 1 : 0.65
                        text: root.busy ? qsTr("Iniciando…") : qsTr("Iniciar sesión")
                        onClicked: root.submit()
                    }
                }
            }
        }
    }
}
