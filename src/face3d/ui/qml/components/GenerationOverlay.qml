import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

import "../styles" as Styles

Rectangle {
    id: root

    property url animationSource: Qt.resolvedUrl("../assets/animations/generation.gif")
    property int progress: -1
    property string stage: ""
    property bool cancelling: false

    readonly property bool showProgress:
        !cancelling && progress >= 0 && progress < 100

    signal cancelRequested()

    color: Qt.rgba(0, 0, 0, 0.45)

    onVisibleChanged: {
        cancelling = false
        if (visible)
            cancelButton.forceActiveFocus()
    }

    // Клик по затемнению не отменяет задачу.
    MouseArea {
        anchors.fill: parent
        acceptedButtons: Qt.AllButtons
        hoverEnabled: true
        onWheel: function(wheel) { wheel.accepted = true }
    }

    Rectangle {
        anchors.centerIn: parent
        width: Math.min(396, root.width - 40)
        height: content.implicitHeight + 48
        radius: 24
        color: Styles.Colors.white

        ColumnLayout {
            id: content

            anchors.centerIn: parent
            width: parent.width - 56
            spacing: 16

            Item {
                Layout.alignment: Qt.AlignHCenter
                Layout.preferredWidth: Math.min(240, root.height * 0.34)
                Layout.preferredHeight: Layout.preferredWidth

                AnimatedImage {
                    id: animation

                    anchors.fill: parent
                    source: root.visible ? root.animationSource : ""
                    playing: root.visible
                    visible: status === Image.Ready
                    fillMode: Image.PreserveAspectFit
                    asynchronous: true
                    cache: false
                }

                BusyIndicator {
                    anchors.centerIn: parent
                    width: 64
                    height: 64
                    running: root.visible && animation.status !== Image.Ready
                    visible: running
                }
            }

            // Место под статус зарезервировано, чтобы кнопка не смещалась.
            Item {
                Layout.fillWidth: true
                Layout.preferredHeight: 78

                ColumnLayout {
                    anchors.centerIn: parent
                    width: parent.width
                    spacing: 9

                    Text {
                        Layout.fillWidth: true
                        text: root.cancelling ? "Отмена генерации…" : "Генерация 3D-модели"
                        color: "#182444"
                        font.pixelSize: 22
                        font.weight: Font.DemiBold
                        horizontalAlignment: Text.AlignHCenter
                    }

                    Text {
                        visible: !root.cancelling && (root.showProgress || root.stage.length > 0)
                        Layout.fillWidth: true
                        text: root.showProgress
                            ? root.stage + "   " + root.progress + "%"
                            : root.stage
                        color: "#475579"
                        font.pixelSize: 15
                        horizontalAlignment: Text.AlignHCenter
                        elide: Text.ElideRight
                    }

                    ProgressBar {
                        id: progressBar

                        visible: root.showProgress
                        Layout.fillWidth: true
                        Layout.preferredHeight: 8

                        from: 0
                        to: 100
                        value: root.showProgress ? root.progress : 0
                        padding: 0

                        background: Rectangle {
                            radius: height / 2
                            color: Styles.Colors.secondary
                        }

                        contentItem: Item {
                            Rectangle {
                                width: parent.width * progressBar.visualPosition
                                height: parent.height
                                radius: height / 2
                                color: Styles.Colors.primary
                            }
                        }
                    }
                }
            }

            ActButton {
                id: cancelButton

                Layout.alignment: Qt.AlignHCenter
                Layout.preferredWidth: 190
                Layout.preferredHeight: 56

                text: "Отменить"
                variant: "secondary"
                iconName: "x"
                // У SVG уже есть цвет кнопки. Не требуем эффектов GPU.
                iconColor: "transparent"
                enabled: !root.cancelling

                background: Rectangle {
                    radius: 16
                    color: cancelButton.down
                        ? Qt.darker(Styles.Colors.secondary, 1.08)
                        : cancelButton.hovered
                            ? Qt.lighter(Styles.Colors.secondary, 1.04)
                            : Styles.Colors.secondary
                }

                onClicked: {
                    root.cancelling = true
                    root.cancelRequested()
                }
            }
        }
    }
}