pragma ComponentBehavior: Bound

import QtQuick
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
    signal cropConfirmed(var cropRect)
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
                autoTransform: true

                fillMode: Image.PreserveAspectFit

                asynchronous: true
                cache: false
            }

            // Размер и положение хранятся относительно видимой части Image.
            // Поля при PreserveAspectFit в координаты обрезки не входят.
            Item {
                id: cropLayer

                anchors.centerIn: fullImage
                width: fullImage.paintedWidth
                height: fullImage.paintedHeight
                visible: root.toolbarMode === "crop"
                         && fullImage.status === Image.Ready
                         && width > 0 && height > 0

                readonly property real limit: Math.min(width, height)
                readonly property color shade: Qt.rgba(0, 0, 0, 0.52)

                // Квадрат соответствует входу модели 512 × 512.
                property real sizeRatio: 0.85
                property real centerX: 0.5
                property real centerY: 0.5

                function resetSelection() {
                    sizeRatio = 0.85
                    centerX = 0.5
                    centerY = 0.5
                }

                onVisibleChanged: {
                    if (visible)
                        resetSelection()
                }

                function clamp(value, lower, upper) {
                    return Math.max(lower, Math.min(value, upper))
                }

                function place(left, top, size) {
                    sizeRatio = size / limit
                    centerX = (clamp(left, 0, width - size) + size / 2) / width
                    centerY = (clamp(top, 0, height - size) + size / 2) / height
                }

                function selection() {
                    return {
                        x: frame.x / width,
                        y: frame.y / height,
                        width: frame.width / width,
                        height: frame.height / height
                    }
                }

                Rectangle {
                    width: parent.width
                    height: frame.y
                    color: cropLayer.shade
                }
                Rectangle {
                    y: frame.y + frame.height
                    width: parent.width
                    height: Math.max(0, parent.height - y)
                    color: cropLayer.shade
                }
                Rectangle {
                    y: frame.y
                    width: frame.x
                    height: frame.height
                    color: cropLayer.shade
                }
                Rectangle {
                    x: frame.x + frame.width
                    y: frame.y
                    width: Math.max(0, parent.width - x)
                    height: frame.height
                    color: cropLayer.shade
                }

                Rectangle {
                    id: frame

                    width: cropLayer.limit * cropLayer.sizeRatio
                    height: width
                    x: cropLayer.clamp(cropLayer.centerX * parent.width - width / 2,
                                       0, parent.width - width)
                    y: cropLayer.clamp(cropLayer.centerY * parent.height - height / 2,
                                       0, parent.height - height)

                    color: "transparent"
                    border.width: 2
                    border.color: Styles.Colors.white

                    Repeater {
                        model: 2

                        delegate: Item {
                            required property int index
                            anchors.fill: parent

                            Rectangle {
                                x: parent.width * (parent.index + 1) / 3
                                width: 1
                                height: parent.height
                                color: "#80ffffff"
                            }
                            Rectangle {
                                y: parent.height * (parent.index + 1) / 3
                                width: parent.width
                                height: 1
                                color: "#80ffffff"
                            }
                        }
                    }

                    MouseArea {
                        anchors.fill: parent
                        cursorShape: pressed ? Qt.ClosedHandCursor : Qt.OpenHandCursor
                        preventStealing: true

                        property point offset

                        onPressed: function(mouse) {
                            offset = Qt.point(mouse.x, mouse.y)
                        }

                        onPositionChanged: function(mouse) {
                            if (!pressed)
                                return
                            const p = mapToItem(cropLayer, mouse.x, mouse.y)
                            cropLayer.place(p.x - offset.x, p.y - offset.y, frame.width)
                        }
                    }

                    Repeater {
                        model: 4

                        delegate: MouseArea {
                            required property int index

                            readonly property bool rightSide: index % 2 === 1
                            readonly property bool bottomSide: index >= 2
                            property point fixedCorner
                            property point offset

                            width: Math.min(32, frame.width / 2)
                            height: width
                            x: (rightSide ? frame.width : 0) - width / 2
                            y: (bottomSide ? frame.height : 0) - height / 2
                            cursorShape: rightSide === bottomSide
                                         ? Qt.SizeFDiagCursor : Qt.SizeBDiagCursor
                            preventStealing: true

                            Rectangle {
                                anchors.centerIn: parent
                                width: Math.min(14, parent.width)
                                height: width
                                radius: width / 2
                                color: Styles.Colors.primary
                                border.width: 2
                                border.color: Styles.Colors.white
                            }

                            onPressed: function(mouse) {
                                offset = Qt.point(mouse.x - width / 2, mouse.y - height / 2)
                                fixedCorner = Qt.point(
                                    rightSide ? frame.x : frame.x + frame.width,
                                    bottomSide ? frame.y : frame.y + frame.height
                                )
                            }

                            onPositionChanged: function(mouse) {
                                if (!pressed)
                                    return
                                const p = mapToItem(cropLayer, mouse.x, mouse.y)
                                const dx = (p.x - offset.x - fixedCorner.x) * (rightSide ? 1 : -1)
                                const dy = (p.y - offset.y - fixedCorner.y) * (bottomSide ? 1 : -1)
                                const maxSize = Math.min(
                                    rightSide ? cropLayer.width - fixedCorner.x : fixedCorner.x,
                                    bottomSide ? cropLayer.height - fixedCorner.y : fixedCorner.y
                                )
                                const size = cropLayer.clamp(
                                    (dx + dy) / 2, Math.min(44, maxSize), maxSize
                                )
                                cropLayer.place(
                                    rightSide ? fixedCorner.x : fixedCorner.x - size,
                                    bottomSide ? fixedCorner.y : fixedCorner.y - size,
                                    size
                                )
                            }
                        }
                    }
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
                if (cropLayer.visible)
                    root.cropConfirmed(cropLayer.selection())
            }

            onCancelCropClicked: {
                root.cropCancelled()
            }
        }
    }
}