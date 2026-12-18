import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

import "../styles" as Styles

Item {
    id: root

    property string title: "Параметры генерации"
    property var items: []
    property real maxTileWidth: 360

    signal settingChanged(string key, var value)

    implicitWidth: 300
    implicitHeight: 540

    Rectangle {
        anchors.fill: parent
        radius: 20
        color: Styles.Colors.secondary
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 12

        Label {
            text: root.title
            color: Styles.Colors.primary
            font.pixelSize: 15
            font.weight: Font.Medium
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            elide: Text.ElideRight
        }

        ScrollView {
            id: scrollView
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

            ColumnLayout {
                width: scrollView.availableWidth
                spacing: 12

                Repeater {
                    model: root.items

                    delegate: SettingTile {
                        Layout.fillWidth: true
                        Layout.maximumWidth: root.maxTileWidth
                        Layout.alignment: Qt.AlignHCenter
                        Layout.leftMargin: 6
                        Layout.rightMargin: 8
                        Layout.bottomMargin: 4

                        title: modelData.title ?? "Настройка"
                        variant: modelData.variant ?? "switch"
                        checked: modelData.checked ?? true
                        sliderValue: modelData.sliderValue ?? 85
                        sliderFrom: modelData.sliderFrom ?? 0
                        sliderTo: modelData.sliderTo ?? 100
                        sliderStep: modelData.sliderStep ?? 0
                        options: modelData.options ?? ["Первый", "Второй", "Третий"]
                        selectedIndex: modelData.selectedIndex ?? 0

                        onSwitchChanged: function(value) {
                            if (modelData.key !== undefined) {
                                root.settingChanged(modelData.key, value)
                            }
                        }

                        onSliderMoved: function(val) {
                            if (modelData.key !== undefined) {
                                root.settingChanged(modelData.key, val)
                            }
                        }

                        onOptionSelected: function(idx) {
                            if (modelData.key !== undefined) {
                                root.settingChanged(modelData.key, idx)
                            }
                        }
                    }
                }
            }
        }
    }
}
