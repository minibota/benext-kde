import QtQuick
import QtTest

Item {
    id: screen
    width: 1280
    height: 720

    // Only synthetic models are provided. No SDDM process or credentials are used.
    ListModel {
        id: sessions
        property int lastIndex: 0
        ListElement { name: "Plasma (Wayland)" }
        ListElement { name: "Plasma (X11)" }
    }
    QtObject {
        id: proxy
        property int requests: 0
        property int lastSession: -1
        property bool canSuspend: true
        property bool canReboot: true
        property bool canPowerOff: true
        signal loginFailed()
        signal loginSucceeded()
        function login(user, secret, session) {
            requests++
            lastSession = session
        }
    }

    Loader {
        id: loader
        anchors.fill: parent
        property var sddm: proxy
        property var userModel: ({ lastUser: "demo" })
        property var sessionModel: sessions
        property QtObject keyboard: QtObject {
            property bool enabled: true
            property bool capsLock: false
            property int currentLayout: 0
            property var layouts: [{longName: "English (US)"}, {longName: "English (UK)"}]
        }
        property string mode: "Light"
        property var config: ({
            Mode: mode,
            Background: Qt.resolvedUrl("../../wallpapers/Beryllium" + mode + "/contents/images/3840x2160.jpg")
        })
        source: "../../sddm/Beryllium/Main.qml"
    }
    TestCase {
        name: "BeNextLogin"
        when: windowShown
        function test_login() {
            compare(loader.status, Loader.Ready)
            const page = loader.item
            compare(findChild(page, "brandLabel").text, "BeNext")
            const account = findChild(page, "account")
            const password = findChild(page, "password")
            const submit = findChild(page, "loginButton")
            const session = findChild(page, "session")
            compare(account.text, "demo")
            compare(password.echoMode, TextInput.Password)
            compare(session.currentText, "Plasma (Wayland)")
            for (const mode of ["Light", "Dark"]) {
                loader.mode = mode
                tryCompare(findChild(page, "wallpaper"), "status", Image.Ready)
                waitForRendering(page)
                grabImage(screen).save("sddm-" + mode + ".png")
            }
            const layouts = findChild(page, "keyboardLayout")
            compare(layouts.currentText, "English (US)")
            layouts.activated(1)
            compare(loader.keyboard.currentLayout, 1)
            loader.keyboard.enabled = false
            verify(!layouts.visible)
            session.currentIndex = 1
            password.text = "synthetic"
            password.forceActiveFocus()
            keyClick(Qt.Key_Return)
            compare(proxy.requests, 1)
            compare(proxy.lastSession, 1)
            compare(password.text, "")
            verify(!submit.enabled)
            page.submit()
            compare(proxy.requests, 1)
            proxy.loginFailed()
            verify(submit.enabled)
            verify(findChild(page, "errorMessage").visible)
            account.text = ""
            verify(!submit.enabled)
            account.text = "demo"
            verify(submit.enabled)
            proxy.canSuspend = proxy.canReboot = proxy.canPowerOff = false
            verify(!findChild(page, "powerButton").visible)
            sessions.clear()
            verify(!submit.enabled)
        }
    }
}
