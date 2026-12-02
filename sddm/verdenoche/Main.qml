import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#0e100f"

    readonly property color accent: config.accent || "#73ba25"
    readonly property color accent2: config.accent2 || "#35b9ab"
    readonly property color fg: "#e8ece9"
    readonly property color fgDim: "#96a099"
    readonly property color field: "#1a1d1b"

    property int sessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property int userIndex: userModel.lastIndex >= 0 ? userModel.lastIndex : 0

    Image {
        anchors.fill: parent
        source: config.background || "background.png"
        fillMode: Image.PreserveAspectCrop
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            password.text = ""
            message.text = "Login failed"
            shake.start()
            password.forceActiveFocus()
        }
        function onLoginSucceeded() {
            message.text = ""
        }
    }

    // Clock
    Column {
        anchors.top: parent.top
        anchors.topMargin: parent.height * 0.1
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 4
        Text {
            id: clock
            anchors.horizontalCenter: parent.horizontalCenter
            color: root.fg
            font.pixelSize: 96
            font.weight: Font.Light
            text: Qt.formatTime(new Date(), "hh:mm")
        }
        Text {
            id: date
            anchors.horizontalCenter: parent.horizontalCenter
            color: root.fgDim
            font.pixelSize: 22
            text: new Date().toLocaleDateString(Qt.locale(), "dddd, d MMMM")
        }
        Timer {
            interval: 1000; running: true; repeat: true
            onTriggered: {
                clock.text = Qt.formatTime(new Date(), "hh:mm")
                date.text = new Date().toLocaleDateString(Qt.locale(), "dddd, d MMMM")
            }
        }
    }

    // Login card
    Rectangle {
        id: card
        width: 380
        height: form.implicitHeight + 56
        anchors.centerIn: parent
        anchors.verticalCenterOffset: 60
        radius: 14
        color: Qt.rgba(0.07, 0.08, 0.075, 0.82)
        border.color: Qt.rgba(0.45, 0.73, 0.15, 0.35)
        border.width: 1

        SequentialAnimation {
            id: shake
            NumberAnimation { target: card; property: "anchors.horizontalCenterOffset"; to: -12; duration: 50 }
            NumberAnimation { target: card; property: "anchors.horizontalCenterOffset"; to: 12; duration: 80 }
            NumberAnimation { target: card; property: "anchors.horizontalCenterOffset"; to: -6; duration: 70 }
            NumberAnimation { target: card; property: "anchors.horizontalCenterOffset"; to: 0; duration: 50 }
        }

        ColumnLayout {
            id: form
            anchors.fill: parent
            anchors.margins: 28
            spacing: 14

            Image {
                Layout.alignment: Qt.AlignHCenter
                source: "logo.svg"
                sourceSize.width: 72
                sourceSize.height: 72
            }

            ComboBox {
                id: user
                Layout.fillWidth: true
                model: userModel
                textRole: "name"
                currentIndex: root.userIndex
                font.pixelSize: 16
                contentItem: Text {
                    leftPadding: 12
                    text: user.displayText
                    color: root.fg
                    font: user.font
                    verticalAlignment: Text.AlignVCenter
                }
                background: Rectangle {
                    implicitHeight: 42
                    radius: 8
                    color: root.field
                    border.color: user.activeFocus ? root.accent : "#2a2f2b"
                }
            }

            TextField {
                id: password
                Layout.fillWidth: true
                echoMode: TextInput.Password
                placeholderText: "Password"
                placeholderTextColor: root.fgDim
                color: root.fg
                font.pixelSize: 16
                leftPadding: 12
                focus: true
                background: Rectangle {
                    implicitHeight: 42
                    radius: 8
                    color: root.field
                    border.color: password.activeFocus ? root.accent : "#2a2f2b"
                }
                Keys.onReturnPressed: login.clicked()
                Keys.onEnterPressed: login.clicked()
            }

            Button {
                id: login
                Layout.fillWidth: true
                text: "Log in"
                font.pixelSize: 16
                contentItem: Text {
                    text: login.text
                    font: login.font
                    color: "#0e100f"
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
                background: Rectangle {
                    implicitHeight: 42
                    radius: 8
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0; color: login.down ? Qt.darker(root.accent2, 1.2) : root.accent2 }
                        GradientStop { position: 1; color: login.down ? Qt.darker(root.accent, 1.2) : root.accent }
                    }
                }
                onClicked: sddm.login(user.currentText, password.text, session.currentIndex)
            }

            Text {
                id: message
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                color: "#e84855"
                font.pixelSize: 14
                text: ""
            }
        }
    }

    // Bottom bar: session and power
    RowLayout {
        anchors.bottom: parent.bottom
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.margins: 24
        spacing: 12

        ComboBox {
            id: session
            model: sessionModel
            textRole: "name"
            currentIndex: root.sessionIndex
            implicitWidth: 240
            contentItem: Text {
                leftPadding: 10
                text: session.displayText
                color: root.fgDim
                verticalAlignment: Text.AlignVCenter
            }
            background: Rectangle { implicitHeight: 34; radius: 8; color: Qt.rgba(0.1, 0.11, 0.1, 0.7) }
        }

        Item { Layout.fillWidth: true }

        Repeater {
            model: [
                { label: "Suspend", action: function() { sddm.suspend() }, enabled: sddm.canSuspend },
                { label: "Restart", action: function() { sddm.reboot() }, enabled: sddm.canReboot },
                { label: "Shut down", action: function() { sddm.powerOff() }, enabled: sddm.canPowerOff }
            ]
            delegate: Button {
                required property var modelData
                visible: modelData.enabled
                text: modelData.label
                onClicked: modelData.action()
                contentItem: Text {
                    text: parent.text
                    color: parent.hovered ? root.accent : root.fgDim
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
                background: Rectangle { implicitHeight: 34; implicitWidth: 100; radius: 8; color: Qt.rgba(0.1, 0.11, 0.1, 0.7) }
            }
        }
    }

    Component.onCompleted: password.forceActiveFocus()
}
