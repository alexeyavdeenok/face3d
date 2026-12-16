import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

import "../styles" as Styles

Rectangle {
    id: root

    property url imageUrl: ""
    property string toolbarMode: "view" // "view" | "crop"
    property bool fitToScreen: true

    signal closed()
    signal cropRequested()
    signal fitRequested()
    signal deleteRequested(url targetUrl)
    signal cropConfirmed(url targetUrl)
    signal cropCancelled()

    visible: imageUrl.toString().length > 0
    anchors.fill: parent
    z: 100
    color: Qt.rgba(0, 0, 0, 0.45)

    // Перехватываем события мыши, чтобы не кликать по экрану под оверлеем
    MouseArea {
        anchors.fill: parent
        onClicked: {
            if (root.toolbarMode === "crop") {
                root.toolbarMode = "view"
                root.cropCancelled()
            } else {
                root.closed()
            }
        }
    }

    ColumnLayout {
        id: centerGroup
        anchors.centerIn: parent
        width: Math.min(root.width - 80, Math.max(320, root.height * 0.65))
        height: Math.min(root.height - 110, Math.max(320, root.height * 0.78))
        spacing: 16

        // Контейнер изображения + рамка режима обрезки
        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true

            MouseArea {
                anchors.fill: parent
                onClicked: {} // поглощаем клик по самой картинке
            }

            Image {
                id: fullImage
                anchors.centerIn: parent
                width: root.fitToScreen
                       ? Math.min(parent.width, implicitWidth > 0 ? parent.width : 460)
                       : Math.min(parent.width, implicitWidth > 0 ? implicitWidth : 460)
                height: root.fitToScreen
                        ? Math.min(parent.height, implicitHeight > 0 ? parent.height : 520)
                        : Math.min(parent.height, implicitHeight > 0 ? implicitHeight : 520)
                source: root.imageUrl
                fillMode: Image.PreserveAspectFit
                asynchronous: true
                cache: false
            }

            // Визуальная рамка активного режима обрезки поверх изображения
            Rectangle {
                visible: root.toolbarMode === "crop"
                anchors.fill: fullImage
                anchors.margins: 24
                color: "transparent"
                border.width: 2
                border.color: Styles.Colors.white

                Rectangle {
                    anchors.fill: parent
                    color: "transparent"
                    border.width: 1
                    border.color: Styles.Colors.primary
                }
            }
        }

        // Тулбар под изображением по центру
        PhotoActionToolbar {
            id: actionToolbar
            Layout.alignment: Qt.AlignHCenter
            mode: root.toolbarMode

            onCropClicked: {
                root.toolbarMode = "crop"
                root.cropRequested()
            }

            onFitClicked: {
                root.fitToScreen = !root.fitToScreen
                root.fitRequested()
            }

            onDeleteClicked: {
                var current = root.imageUrl
                root.toolbarMode = "view"
                root.imageUrl = ""
                root.deleteRequested(current)
            }

            onConfirmCropClicked: {
                var current = root.imageUrl
                root.toolbarMode = "view"
                root.cropConfirmed(current)
            }

            onCancelCropClicked: {
                root.toolbarMode = "view"
                root.cropCancelled()
            }
        }
    }
}
