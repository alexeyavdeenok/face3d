import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Effects

import "../styles" as Styles

Rectangle {
    id: root

    // "view" | "crop"
    property string mode: "view"

    property string cropIcon: "crop"
    property string fitIcon: "minimize"
    property string deleteIcon: "trash"
    property string confirmIcon: "check"
    property string cancelIcon: "x"

    property int cornerRadius: 12
    property int buttonSize: 40
    property int iconSize: 28

    signal cropClicked()
    signal fitClicked()
    signal deleteClicked()
    signal confirmCropClicked()
    signal cancelCropClicked()

    readonly property bool isCropMode:
        mode === "crop"

    implicitWidth: actionsRow.implicitWidth + 24
    implicitHeight: actionsRow.implicitHeight + 12

    radius: root.cornerRadius
    color: Styles.Colors.white

    layer.enabled: true

    layer.effect: MultiEffect {
        shadowEnabled: true
        shadowColor: Styles.Colors.shadow
        shadowHorizontalOffset: 0
        shadowVerticalOffset: 4
        shadowBlur: 0.35
        shadowOpacity: 1.0
    }

    RowLayout {
        id: actionsRow

        anchors.centerIn: parent

        spacing: 14

        Repeater {
            model: root.isCropMode
                ? [
                    {
                        key: "cancel",
                        iconName: root.cancelIcon,
                        title: "Отменить обрезку"
                    },
                    {
                        key: "confirm",
                        iconName: root.confirmIcon,
                        title: "Применить обрезку"
                    }
                ]
                : [
                    {
                        key: "crop",
                        iconName: root.cropIcon,
                        title: "Обрезать"
                    },
                    {
                        key: "fit",
                        iconName: root.fitIcon,
                        title: "Вписать фотографию"
                    },
                    {
                        key: "delete",
                        iconName: root.deleteIcon,
                        title: "Удалить фотографию"
                    }
                ]

            delegate: ToolButton {
                id: actionButton

                required property var modelData

                Layout.preferredWidth: root.buttonSize
                Layout.preferredHeight: root.buttonSize

                hoverEnabled: true

                Accessible.name: modelData.title

                ToolTip.visible: hovered
                ToolTip.text: modelData.title
                ToolTip.delay: 600

                background: Rectangle {
                    radius: 8

                    color: actionButton.down
                        ? Qt.rgba(
                            Styles.Colors.primary.r,
                            Styles.Colors.primary.g,
                            Styles.Colors.primary.b,
                            0.14
                        )
                        : actionButton.hovered
                            ? Qt.rgba(
                                Styles.Colors.primary.r,
                                Styles.Colors.primary.g,
                                Styles.Colors.primary.b,
                                0.07
                            )
                            : "transparent"

                    Behavior on color {
                        ColorAnimation {
                            duration: 100
                        }
                    }
                }

                contentItem: Item {
                    Icon {
                        anchors.centerIn: parent

                        name: actionButton.modelData.iconName
                        size: root.iconSize
                    }
                }

                onClicked: {
                    switch (modelData.key) {
                    case "crop":
                        root.cropClicked()
                        break

                    case "fit":
                        root.fitClicked()
                        break

                    case "delete":
                        root.deleteClicked()
                        break

                    case "cancel":
                        root.cancelCropClicked()
                        break

                    case "confirm":
                        root.confirmCropClicked()
                        break
                    }
                }
            }
        }
    }
}