import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

import "../styles" as Styles

Rectangle {
    id: root

    property url imageUrl: ""
    property string toolbarMode: "view"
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

    // Закрытие просмотра или выход из режима обрезки

    function dismiss() {
        if (root.toolbarMode === "crop") {
            root.cropCancelled()
        } else {
            root.closed()
        }
    }

    // Затемнённая область

    MouseArea {
        anchors.fill: parent

        hoverEnabled: true
        propagateComposedEvents: false

        onClicked: root.dismiss()
    }

    // Фотография и панель управления

    ColumnLayout {
        id: centerGroup

        anchors.centerIn: parent

        width: Math.min(
            root.width - 80,
            Math.max(320, root.height * 0.65)
        )

        height: Math.min(
            root.height - 110,
            Math.max(320, root.height * 0.78)
        )

        spacing: 16

        // Контейнер изображения

        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true

            MouseArea {
                anchors.fill: parent

                hoverEnabled: true
                propagateComposedEvents: false

                onClicked: {}
            }

            Image {
                id: fullImage

                anchors.centerIn: parent

                width: root.fitToScreen
                    ? Math.min(
                        parent.width,
                        implicitWidth > 0
                            ? parent.width
                            : 460
                    )
                    : Math.min(
                        parent.width,
                        implicitWidth > 0
                            ? implicitWidth
                            : 460
                    )

                height: root.fitToScreen
                    ? Math.min(
                        parent.height,
                        implicitHeight > 0
                            ? parent.height
                            : 520
                    )
                    : Math.min(
                        parent.height,
                        implicitHeight > 0
                            ? implicitHeight
                            : 520
                    )

                source: root.imageUrl

                fillMode: Image.PreserveAspectFit

                asynchronous: true
                cache: false
            }

            // Рамка режима обрезки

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

        // Панель управления фотографией

        PhotoActionToolbar {
            id: actionToolbar

            Layout.alignment: Qt.AlignHCenter

            mode: root.toolbarMode

            onCropClicked: {
                root.cropRequested()
            }

            onFitClicked: {
                root.dismiss()
            }

            onDeleteClicked: {
                root.deleteRequested(root.imageUrl)
            }

            onConfirmCropClicked: {
                root.cropConfirmed(root.imageUrl)
            }

            onCancelCropClicked: {
                root.cropCancelled()
            }
        }
    }
}