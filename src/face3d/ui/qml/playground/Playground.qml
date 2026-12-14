import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

import components
import styles

ApplicationWindow {
    id: window

    visible: true
    width: 960
    height: 750
    minimumWidth: 640
    minimumHeight: 520
    title: "Face3D — Photo & Settings Playground"

    color: Colors.white

    RowLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 20

        SettingsPanel {
            id: settingsPanel
            Layout.preferredWidth: Math.max(240, Math.min(320, window.width * 0.3))
            Layout.fillHeight: true

            items: [
                { key: "detail", title: "Настройка", variant: "switch", checked: true },
                { key: "strength", title: "Настройка", variant: "slider", sliderValue: 75, sliderFrom: 0, sliderTo: 100 },
                { key: "mode", title: "Настройка", variant: "combo", options: ["Режим 1", "Режим 2", "Режим 3"], selectedIndex: 0 },
                { key: "smooth", title: "Настройка", variant: "switch", checked: false }
            ]

            onSettingChanged: function(key, value) {
                statusLabel.text = "Настройка [" + key + "] = " + value
            }
        }

        ColumnLayout {
            id: rightColumn
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 14

            PhotoDropZone {
                id: photoDropZone
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.minimumHeight: 240

                onFileSelected: function(fileUrl) {
                    statusLabel.text = "Выбрано: " + fileUrl
                }

                onCleared: {
                    statusLabel.text = "Файл не выбран"
                }
            }

            RowLayout {
                id: actionsRow
                Layout.fillWidth: true
                spacing: 16

                Item {
                    Layout.fillWidth: true
                }

                ActButton {
                    id: historyButton
                    text: "История"
                    variant: "secondary"
                    iconText: "↻"
                    Layout.preferredWidth: Math.max(120, Math.min(180, rightColumn.width * 0.25))
                    Layout.preferredHeight: 56

                    onClicked: {
                        statusLabel.text = "Нажата кнопка: История"
                    }
                }

                ActButton {
                    id: generateButton
                    text: "Сгенерировать"
                    variant: "primary"
                    iconText: "▶"
                    iconOnRight: true
                    enabled: true
                    Layout.preferredWidth: Math.max(150, Math.min(220, rightColumn.width * 0.3))
                    Layout.preferredHeight: 56

                    onClicked: {
                        statusLabel.text = "Запуск генерации для: " + photoDropZone.selectedFile
                    }
                }
            }

            Label {
                id: statusLabel
                text: "Готово к проверке"
                color: Colors.black
                Layout.fillWidth: true
                elide: Text.ElideMiddle
            }
        }
    }
}