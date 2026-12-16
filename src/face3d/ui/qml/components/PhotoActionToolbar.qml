import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Effects

import "../styles" as Styles

Rectangle {
    id: root

    // "view" | "crop"
    property string mode: "view"

    // Иконки/символы (при желании можно заменить на иконки или SVG/Image)
    property string cropIcon: "⤢"
    property string fitIcon: "↙↗"
    property string deleteIcon: "🗑"
    property string confirmIcon: "✓"
    property string cancelIcon: "✕"

    property int cornerRadius: 12
    property int buttonSize: 40

    signal cropClicked()
    signal fitClicked()
    signal deleteClicked()
    signal confirmCropClicked()
    signal cancelCropClicked()

    readonly property bool isCropMode: mode === "crop"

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

        // Режим просмотра: Обрезать / Вписать / Удалить
        Repeater {
            model: root.isCropMode ? [] : [
                { key: "crop", text: root.cropIcon, danger: false },
                { key: "fit", text: root.fitIcon, danger: false },
                { key: "delete", text: root.deleteIcon, danger: true }
            ]

            delegate: ToolButton {
                id: actionBtn
                Layout.preferredWidth: root.buttonSize
                Layout.preferredHeight: root.buttonSize
                hoverEnabled: true

                background: Rectangle {
                    radius: 8
                    color: actionBtn.down
                           ? Qt.rgba(Styles.Colors.primary.r, Styles.Colors.primary.g, Styles.Colors.primary.b, 0.14)
                           : (actionBtn.hovered
                              ? Qt.rgba(Styles.Colors.primary.r, Styles.Colors.primary.g, Styles.Colors.primary.b, 0.07)
                              : "transparent")
                }

                contentItem: Text {
                    text: modelData.text
                    color: modelData.danger ? Styles.Colors.danger : Styles.Colors.primary
                    font.pixelSize: modelData.key === "fit" ? 13 : 18
                    font.bold: modelData.key === "crop"
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }

                onClicked: {
                    if (modelData.key === "crop") {
                        root.cropClicked()
                    } else if (modelData.key === "fit") {
                        root.fitClicked()
                    } else if (modelData.key === "delete") {
                        root.deleteClicked()
                    }
                }
            }
        }

        // Режим обрезки: Крестик (отмена) и Галочка (применить)
        Repeater {
            model: root.isCropMode ? [
                { key: "cancel", text: root.cancelIcon, accent: Styles.Colors.danger },
                { key: "confirm", text: root.confirmIcon, accent: Styles.Colors.primary }
            ] : []

            delegate: ToolButton {
                id: cropBtn
                Layout.preferredWidth: root.buttonSize
                Layout.preferredHeight: root.buttonSize
                hoverEnabled: true

                background: Rectangle {
                    radius: 8
                    color: cropBtn.down
                           ? Qt.rgba(modelData.accent.r, modelData.accent.g, modelData.accent.b, 0.16)
                           : (cropBtn.hovered
                              ? Qt.rgba(modelData.accent.r, modelData.accent.g, modelData.accent.b, 0.08)
                              : "transparent")
                }

                contentItem: Text {
                    text: modelData.text
                    color: modelData.accent
                    font.pixelSize: 18
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }

                onClicked: {
                    if (modelData.key === "cancel") {
                        root.cancelCropClicked()
                    } else if (modelData.key === "confirm") {
                        root.confirmCropClicked()
                    }
                }
            }
        }
    }
}
