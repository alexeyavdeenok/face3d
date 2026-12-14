import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Effects

import "../styles" as Styles

Button {
    id: root

    // "primary" (как "Сгенерировать") или "secondary" (как "История")
    property string variant: "primary"

    // Опциональная иконка (например, путь к SVG/PNG или символ)
    property url iconSource: ""
    property string iconText: ""
    property bool iconOnRight: false
    property int iconSize: 18
    property int iconSpacing: 8

    // Адаптивные размеры по умолчанию
    implicitWidth: contentRow.implicitWidth + 36
    implicitHeight: Math.max(48, Math.min(64, Math.round(contentRow.implicitHeight + 24)))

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
               : (root.hovered
                  ? Qt.lighter(root.backgroundColor, 1.04)
                  : root.backgroundColor)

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
            ColorAnimation { duration: 120 }
        }
    }

    contentItem: RowLayout {
        id: contentRow
        spacing: root.iconSpacing

        // Иконка слева (если iconOnRight === false)
        Item {
            visible: !root.iconOnRight && (root.iconSource.toString().length > 0 || root.iconText.length > 0)
            Layout.preferredWidth: root.iconSize
            Layout.preferredHeight: root.iconSize
            Layout.alignment: Qt.AlignVCenter

            Image {
                anchors.fill: parent
                source: root.iconSource
                fillMode: Image.PreserveAspectFit
                visible: root.iconSource.toString().length > 0
            }

            Text {
                anchors.centerIn: parent
                text: root.iconText
                color: root.foregroundColor
                font.pixelSize: root.iconSize
                visible: root.iconSource.toString().length === 0 && root.iconText.length > 0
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

        // Иконка справа (если iconOnRight === true, например стрелка/плей у "Сгенерировать")
        Item {
            visible: root.iconOnRight && (root.iconSource.toString().length > 0 || root.iconText.length > 0)
            Layout.preferredWidth: root.iconSize
            Layout.preferredHeight: root.iconSize
            Layout.alignment: Qt.AlignVCenter

            Image {
                anchors.fill: parent
                source: root.iconSource
                fillMode: Image.PreserveAspectFit
                visible: root.iconSource.toString().length > 0
            }

            Text {
                anchors.centerIn: parent
                text: root.iconText
                color: root.foregroundColor
                font.pixelSize: root.iconSize
                visible: root.iconSource.toString().length === 0 && root.iconText.length > 0
            }
        }
    }

    opacity: enabled ? 1.0 : 0.5
}