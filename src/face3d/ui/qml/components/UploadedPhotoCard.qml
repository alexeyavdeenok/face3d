import QtQuick
import QtQuick.Effects

import "../styles" as Styles

Item {
    id: root

    property url source: ""
    property real aspectRatio: 4.0 / 3.0 // Стандартная альбомная ориентация (например, 4:3 или 16:9)
    property int cornerRadius: 16
    property int borderWidth: 3
    property bool selected: false
    property var fillMode: Image.PreserveAspectCrop

    signal clicked(url fileUrl)

    implicitWidth: 200
    implicitHeight: Math.round(implicitWidth / root.aspectRatio)

    Rectangle {
        id: frameRect
        anchors.fill: parent
        radius: root.cornerRadius
        color: Styles.Colors.secondary
        border.width: root.borderWidth
        border.color: root.selected ? Styles.Colors.primary : Styles.Colors.controlInactive

        layer.enabled: true
        layer.effect: MultiEffect {
            shadowEnabled: true
            shadowColor: Styles.Colors.shadow
            shadowHorizontalOffset: 2
            shadowVerticalOffset: 4
            shadowBlur: 0.25
            shadowOpacity: 1.0
            paddingRect: Qt.rect(8, 8, 8, 8)
        }

        // Внутренний контейнер со скруглением под рамку
        Rectangle {
            id: imageClipper
            anchors.fill: parent
            anchors.margins: root.borderWidth
            radius: Math.max(0, root.cornerRadius - root.borderWidth)
            color: Styles.Colors.secondary
            clip: true

            Rectangle {
                id: roundedMask
                anchors.fill: parent
                radius: imageClipper.radius
                color: "white"
                antialiasing: true
                visible: false
                layer.enabled: true
            }

            Image {
                id: photoImage
                anchors.fill: parent
                source: root.source
                fillMode: root.fillMode
                asynchronous: true
                cache: false

                layer.enabled: true
                layer.effect: MultiEffect {
                    maskEnabled: true
                    maskSource: roundedMask
                    autoPaddingEnabled: false
                }
            }
        }

        MouseArea {
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: root.clicked(root.source)
        }
    }
}