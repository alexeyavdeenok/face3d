import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Effects

import "../styles" as Styles

ColumnLayout {
    id: root

    property var record: null
    property url fallbackImageUrl: ""

    property string viewText: "Просмотр"
    property string exportText: "Экспорт"
    property string deleteText: "Удалить"

    property int previewRadius: 0
    property int buttonRadius: 14

    signal viewClicked(var itemData)
    signal exportClicked(var itemData)
    signal deleteClicked(var itemData)

    readonly property url resolvedImage: {
        if (root.record
                && root.record.imageUrl
                && String(root.record.imageUrl).length > 0) {
            return root.record.imageUrl
        }

        return root.fallbackImageUrl
    }

    spacing: 16

    // Превью выбранной записи

    Rectangle {
        id: previewFrame

        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.minimumHeight: 240

        radius: root.previewRadius
        color: Styles.Colors.secondary

        clip: true

        Image {
            id: previewImage

            anchors.fill: parent

            source: root.resolvedImage

            fillMode: Image.PreserveAspectCrop

            asynchronous: true
            cache: false

            visible: status === Image.Ready
        }

        Label {
            anchors.centerIn: parent

            visible: previewImage.status !== Image.Ready

            text: root.record
                ? ("Запись #" + (root.record.id || ""))
                : "Нет изображения"

            color: Styles.Colors.primary

            font.pixelSize: 15
            font.weight: Font.Medium
        }
    }

    // Просмотр и экспорт

    RowLayout {
        id: topActionsRow

        Layout.fillWidth: true

        spacing: 16

        Button {
            id: viewButton

            enabled: !!root.record
                     && root.record.status === "Выполнено"

            opacity: enabled ? 1 : 0.45

            text: root.viewText

            Layout.fillWidth: true
            Layout.preferredHeight: 58

            font.pixelSize: 14
            font.weight: Font.Normal

            background: Rectangle {
                radius: root.buttonRadius

                color: viewButton.down
                    ? Qt.darker(Styles.Colors.white, 1.06)
                    : Styles.Colors.white

                border.width: 1

                border.color: Qt.rgba(
                    Styles.Colors.primary.r,
                    Styles.Colors.primary.g,
                    Styles.Colors.primary.b,
                    0.22
                )

                layer.enabled: true

                layer.effect: MultiEffect {
                    shadowEnabled: true
                    shadowColor: Styles.Colors.shadow
                    shadowHorizontalOffset: 0
                    shadowVerticalOffset: 3
                    shadowBlur: 0.25
                    shadowOpacity: 1.0
                }
            }

            contentItem: Text {
                text: viewButton.text

                color: Styles.Colors.primary

                font: viewButton.font

                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter

                elide: Text.ElideRight
            }

            onClicked: root.viewClicked(root.record)
        }

        Button {
            id: exportButton

            enabled: !!root.record
                     && root.record.status === "Выполнено"

            opacity: enabled ? 1 : 0.45

            text: root.exportText

            Layout.fillWidth: true
            Layout.preferredHeight: 58

            font.pixelSize: 14
            font.weight: Font.Normal

            background: Rectangle {
                radius: root.buttonRadius

                color: exportButton.down
                    ? Qt.darker(Styles.Colors.white, 1.06)
                    : Styles.Colors.white

                border.width: 1

                border.color: Qt.rgba(
                    Styles.Colors.primary.r,
                    Styles.Colors.primary.g,
                    Styles.Colors.primary.b,
                    0.22
                )

                layer.enabled: true

                layer.effect: MultiEffect {
                    shadowEnabled: true
                    shadowColor: Styles.Colors.shadow
                    shadowHorizontalOffset: 0
                    shadowVerticalOffset: 3
                    shadowBlur: 0.25
                    shadowOpacity: 1.0
                }
            }

            contentItem: Text {
                text: exportButton.text

                color: Styles.Colors.primary

                font: exportButton.font

                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter

                elide: Text.ElideRight
            }

            onClicked: root.exportClicked(root.record)
        }
    }

    // Удаление записи

    Button {
        id: deleteButton

        enabled: !!root.record

        opacity: enabled ? 1 : 0.45

        text: root.deleteText

        Layout.fillWidth: true
        Layout.preferredHeight: 58

        font.pixelSize: 14
        font.weight: Font.Medium

        background: Rectangle {
            radius: root.buttonRadius

            color: deleteButton.down
                ? Qt.darker(Styles.Colors.danger, 1.12)
                : deleteButton.hovered
                    ? Qt.lighter(Styles.Colors.danger, 1.04)
                    : Styles.Colors.danger

            layer.enabled: true

            layer.effect: MultiEffect {
                shadowEnabled: true
                shadowColor: Styles.Colors.shadow
                shadowHorizontalOffset: 0
                shadowVerticalOffset: 3
                shadowBlur: 0.25
                shadowOpacity: 1.0
            }
        }

        contentItem: Item {
            implicitWidth: deleteContent.implicitWidth
            implicitHeight: deleteContent.implicitHeight

            Row {
                id: deleteContent

                anchors.centerIn: parent

                spacing: 10

                Text {
                    anchors.verticalCenter: parent.verticalCenter

                    text: deleteButton.text

                    color: Styles.Colors.white

                    font: deleteButton.font
                }

                Icon {
                    anchors.verticalCenter: parent.verticalCenter

                    name: "trash_light"
                    size: 24
                }
            }
        }

        onClicked: root.deleteClicked(root.record)
    }
}