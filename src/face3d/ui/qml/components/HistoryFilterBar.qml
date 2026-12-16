import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

import "../styles" as Styles

RowLayout {
    id: root

    // Варианты для выпадающих списков (передаются из Presenter / экрана)
    property var statusOptions: ["Все", "Выполнено", "Ошибка"]
    property var dateOptions: ["Все даты", "12.11.2026", "11.11.2026", "10.11.2026"]
    property var sortOptions: ["Сначала новые", "Сначала старые", "По длительности"]

    property string statusLabelText: "Фильтр"
    property string dateLabelText: "Фильтр"
    property string sortLabelText: "Фильтр"

    property string placeholderText: "Value"

    property int statusIndex: 0
    property int dateIndex: 0
    property int sortIndex: 0

    readonly property var currentFilters: ({
        status: (statusIndex >= 0 && statusIndex < statusOptions.length) ? statusOptions[statusIndex] : "",
        date: (dateIndex >= 0 && dateIndex < dateOptions.length) ? dateOptions[dateIndex] : "",
        sort: (sortIndex >= 0 && sortIndex < sortOptions.length) ? sortOptions[sortOptions.length ? sortIndex : 0] : ""
    })

    signal filtersChanged(var filters)

    spacing: 18

    function emitChange() {
        root.filtersChanged(root.currentFilters)
    }

    // Фильтр 1: Статус
    ColumnLayout {
        Layout.preferredWidth: 118
        spacing: 6

        Label {
            text: root.statusLabelText
            color: Styles.Colors.primary
            font.pixelSize: 13
            font.weight: Font.Normal
        }

        ComboBox {
            id: statusCombo
            Layout.fillWidth: true
            Layout.preferredHeight: 36
            model: root.statusOptions
            currentIndex: root.statusIndex

            onActivated: function(index) {
                root.statusIndex = index
                root.emitChange()
            }
        }
    }

    // Фильтр 2: Дата
    ColumnLayout {
        Layout.preferredWidth: 118
        spacing: 6

        Label {
            text: root.dateLabelText
            color: Styles.Colors.primary
            font.pixelSize: 13
            font.weight: Font.Normal
        }

        ComboBox {
            id: dateCombo
            Layout.fillWidth: true
            Layout.preferredHeight: 36
            model: root.dateOptions
            currentIndex: root.dateIndex

            onActivated: function(index) {
                root.dateIndex = index
                root.emitChange()
            }
        }
    }

    // Фильтр 3: Сортировка / доп. параметр
    ColumnLayout {
        Layout.preferredWidth: 118
        spacing: 6

        Label {
            text: root.sortLabelText
            color: Styles.Colors.primary
            font.pixelSize: 13
            font.weight: Font.Normal
        }

        ComboBox {
            id: sortCombo
            Layout.fillWidth: true
            Layout.preferredHeight: 36
            model: root.sortOptions
            currentIndex: root.sortIndex

            onActivated: function(index) {
                root.sortIndex = index
                root.emitChange()
            }
        }
    }

    Item {
        Layout.fillWidth: true
    }
}
