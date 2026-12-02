import QtQuick

Rectangle {
    id: root
    color: "#0e100f"

    property int stage

    onStageChanged: {
        if (stage === 2) {
            intro.start()
        }
        if (stage === 5) {
            outro.start()
        }
    }

    Image {
        id: wallpaper
        anchors.fill: parent
        source: "images/background.png"
        fillMode: Image.PreserveAspectCrop
        opacity: 0.55
    }

    Item {
        id: content
        anchors.centerIn: parent
        width: 360
        height: 280
        opacity: 0

        Image {
            id: logo
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: parent.top
            source: "images/logo.svg"
            sourceSize.width: 128
            sourceSize.height: 128

        }

        Text {
            id: title
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: logo.bottom
            anchors.topMargin: 24
            text: "VerdeNoche"
            color: "#e8ece9"
            font.pixelSize: 26
            font.weight: Font.Light
            font.letterSpacing: 4
        }

        Rectangle {
            id: track
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: title.bottom
            anchors.topMargin: 28
            width: 240
            height: 4
            radius: 2
            color: "#222623"

            Rectangle {
                height: parent.height
                radius: parent.radius
                width: parent.width * Math.min(root.stage, 6) / 6
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0.0; color: "#35b9ab" }
                    GradientStop { position: 1.0; color: "#73ba25" }
                }
                Behavior on width { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } }
            }
        }
    }

    OpacityAnimator {
        id: intro
        target: content
        from: 0; to: 1
        duration: 600
        easing.type: Easing.OutCubic
    }

    OpacityAnimator {
        id: outro
        target: content
        from: 1; to: 0
        duration: 500
    }
}
