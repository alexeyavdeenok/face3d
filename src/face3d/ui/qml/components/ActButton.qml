import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Effects

import "../styles" as Styles

Button {
    id: root

    property string variant: "primary"

    property string iconName: ""
    property url iconSource: ""
    property string iconText: ""

    property bool iconOnRight: false
    property int iconSize: 24
    property int iconSpacing: 8

    property color iconColor: foregroundColor

    readonly property url resolvedIconSource:
        iconSource.toString().length > 0
            ? iconSource
            : iconName.length > 0
                ? Qt.resolvedUrl(
                    "../assets/icons/" + iconName + ".svg"
                )
                : ""

    readonly property bool hasImageIcon:
        resolvedIconSource.toString().length > 0

    readonly property bool hasIcon:
        hasImageIcon || iconText.length > 0

    implicitWidth: contentRow.implicitWidth + 36

    implicitHeight: Math.max(
        48,
        Math.min(
            64,
            Math.round(contentRow.implicitHeight + 24)
        )
    )

    readonly property color backgroundColor:
        variant === "primary"
            ? Styles.Colors.primary
            : Styles.Colors.secondary

    readonly property color foregroundColor:
        variant === "primary"
            ? Styles.Colors.secondary
            : Styles.Colors.primary

    font.pixelSize: 14
    font.weight: Font.DemiBold

    background: Rectangle {
        id: buttonBackground

        radius: 16

        color: root.down
            ? Qt.darker(root.backgroundColor, 1.08)
            : root.hovered
                ? Qt.lighter(root.backgroundColor, 1.04)
                : root.backgroundColor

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

        Behavior on color {
            ColorAnimation {
                duration: 120
            }
        }
    }

    contentItem: RowLayout {
        id: contentRow

        spacing: root.iconSpacing

        // Иконка слева

        Item {
            visible: !root.iconOnRight && root.hasIcon

            Layout.preferredWidth: root.iconSize
            Layout.preferredHeight: root.iconSize
            Layout.alignment: Qt.AlignVCenter

            Icon {
                anchors.fill: parent

                source: root.resolvedIconSource
                size: root.iconSize
                color: root.iconColor

                visible: root.hasImageIcon
            }

            Text {
                anchors.centerIn: parent

                text: root.iconText
                color: root.foregroundColor
                font.pixelSize: root.iconSize

                visible: !root.hasImageIcon
                         && root.iconText.length > 0
            }
        }

        // Текст кнопки

        Text {
            text: root.text
            color: root.foregroundColor
            font: root.font

            Layout.fillWidth: true

            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter

            elide: Text.ElideRight
        }

        // Иконка справа

        Item {
            visible: root.iconOnRight && root.hasIcon

            Layout.preferredWidth: root.iconSize
            Layout.preferredHeight: root.iconSize
            Layout.alignment: Qt.AlignVCenter

            Icon {
                anchors.fill: parent

                source: root.resolvedIconSource
                size: root.iconSize
                color: root.iconColor

                visible: root.hasImageIcon
            }

            Text {
                anchors.centerIn: parent

                text: root.iconText
                color: root.foregroundColor
                font.pixelSize: root.iconSize

                visible: !root.hasImageIcon
                         && root.iconText.length > 0
            }
        }
    }

    opacity: enabled ? 1.0 : 0.5
}