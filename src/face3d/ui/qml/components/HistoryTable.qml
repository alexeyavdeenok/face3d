import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

import "../styles" as Styles

ColumnLayout {
    id: root

    // Массив объектов: [{ id: "100", date: "12.11.2026", status: "Выполнено", duration: "14с", imageUrl: ... }, ...]
    property var rows: []
    property int selectedIndex: -1
    property bool allowDeselectOnSecondClick: true

    property string idHeader: "ID"
    property string dateHeader: "Дата"
    property string statusHeader: "Статус"
    property string durationHeader: "Время"
    property string emptyText: "Записи не найдены"

    // Горизонтальные отступы внутри шапки и строк
    property int horizontalPadding: 20
    property int columnSpacing: 12

    signal rowSelected(int index, var rowData)
    signal selectionCleared()

    readonly property var selectedRow: (selectedIndex >= 0 && rows && selectedIndex < rows.length)
                                       ? rows[selectedIndex]
                                       : null

    // Доступная ширина под 4 колонки внутри шапки/строки
    readonly property real innerWidth: Math.max(200, headerBar.width - horizontalPadding * 2 - columnSpacing * 3)

    // Фиксированная геометрия колонок (не зависит от содержимого ячеек)
    readonly property real idColWidth: Math.max(52, Math.min(90, innerWidth * 0.14))
    readonly property real durationColWidth: Math.max(58, Math.min(100, innerWidth * 0.16))
    readonly property real flexWidth: Math.max(80, innerWidth - idColWidth - durationColWidth)
    readonly property real dateColWidth: flexWidth * 0.5
    readonly property real statusColWidth: flexWidth * 0.5

    spacing: 12

    // Синяя шапка таблицы
    Rectangle {
        id: headerBar
        Layout.fillWidth: true
        Layout.preferredHeight: 46
        radius: 10
        color: Styles.Colors.primary

        Row {
            anchors.verticalCenter: parent.verticalCenter
            x: root.horizontalPadding
            spacing: root.columnSpacing

            Text {
                width: root.idColWidth
                text: root.idHeader
                color: Styles.Colors.white
                font.pixelSize: 14
                font.weight: Font.Medium
                horizontalAlignment: Text.AlignLeft
                verticalAlignment: Text.AlignVCenter
                wrapMode: Text.WordWrap
            }

            Text {
                width: root.dateColWidth
                text: root.dateHeader
                color: Styles.Colors.white
                font.pixelSize: 14
                font.weight: Font.Medium
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
                wrapMode: Text.WordWrap
            }

            Text {
                width: root.statusColWidth
                text: root.statusHeader
                color: Styles.Colors.white
                font.pixelSize: 14
                font.weight: Font.Medium
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
                wrapMode: Text.WordWrap
            }

            Text {
                width: root.durationColWidth
                text: root.durationHeader
                color: Styles.Colors.white
                font.pixelSize: 14
                font.weight: Font.Medium
                horizontalAlignment: Text.AlignRight
                verticalAlignment: Text.AlignVCenter
                wrapMode: Text.WordWrap
            }
        }
    }

    // Список строк таблицы
    ListView {
        id: tableList
        Layout.fillWidth: true
        Layout.fillHeight: true
        clip: true
        spacing: 6
        model: root.rows ? root.rows.length : 0

        boundsBehavior: Flickable.StopAtBounds

        ScrollBar.vertical: ScrollBar {
            policy: ScrollBar.AsNeeded
        }

        delegate: Rectangle {
            id: rowDelegate

            readonly property var itemData: root.rows[index]
            readonly property bool isSelected: index === root.selectedIndex

            readonly property int maxCellHeight: Math.max(
                idText.implicitHeight,
                dateText.implicitHeight,
                statusText.implicitHeight,
                durationText.implicitHeight
            )

            width: tableList.width
            height: Math.max(46, maxCellHeight + 20)
            radius: 12
            color: isSelected
                   ? Styles.Colors.secondary
                   : (rowMouseArea.containsMouse
                      ? Qt.rgba(Styles.Colors.primary.r, Styles.Colors.primary.g, Styles.Colors.primary.b, 0.06)
                      : "transparent")

            Behavior on color {
                ColorAnimation { duration: 110 }
            }

            Row {
                id: cellsRow
                anchors.verticalCenter: parent.verticalCenter
                x: root.horizontalPadding
                spacing: root.columnSpacing

                Text {
                    id: idText
                    width: root.idColWidth
                    anchors.verticalCenter: parent.verticalCenter
                    text: itemData && itemData.id !== undefined ? String(itemData.id) : ""
                    color: Styles.Colors.black
                    font.pixelSize: 14
                    font.weight: rowDelegate.isSelected ? Font.Medium : Font.Normal
                    horizontalAlignment: Text.AlignLeft
                    verticalAlignment: Text.AlignVCenter
                    wrapMode: Text.WordWrap
                }

                Text {
                    id: dateText
                    width: root.dateColWidth
                    anchors.verticalCenter: parent.verticalCenter
                    text: itemData && itemData.date !== undefined ? String(itemData.date) : ""
                    color: Styles.Colors.black
                    font.pixelSize: 14
                    font.weight: rowDelegate.isSelected ? Font.Medium : Font.Normal
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                    wrapMode: Text.WordWrap
                }

                Text {
                    id: statusText
                    width: root.statusColWidth
                    anchors.verticalCenter: parent.verticalCenter
                    text: itemData && itemData.status !== undefined ? String(itemData.status) : ""
                    color: Styles.Colors.black
                    font.pixelSize: 14
                    font.weight: rowDelegate.isSelected ? Font.Medium : Font.Normal
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                    wrapMode: Text.WordWrap
                }

                Text {
                    id: durationText
                    width: root.durationColWidth
                    anchors.verticalCenter: parent.verticalCenter
                    text: itemData && itemData.duration !== undefined ? String(itemData.duration) : ""
                    color: Styles.Colors.black
                    font.pixelSize: 14
                    font.weight: rowDelegate.isSelected ? Font.Medium : Font.Normal
                    horizontalAlignment: Text.AlignRight
                    verticalAlignment: Text.AlignVCenter
                    wrapMode: Text.WordWrap
                }
            }

            MouseArea {
                id: rowMouseArea
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor

                onClicked: {
                    if (root.selectedIndex === index && root.allowDeselectOnSecondClick) {
                        root.selectedIndex = -1
                        root.selectionCleared()
                    } else {
                        root.selectedIndex = index
                        root.rowSelected(index, itemData)
                    }
                }
            }
        }

        Label {
            anchors.centerIn: parent
            visible: tableList.count === 0
            text: root.emptyText
            color: Styles.Colors.black
            opacity: 0.6
            font.pixelSize: 14
        }
    }
}
