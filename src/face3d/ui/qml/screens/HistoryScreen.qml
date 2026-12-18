import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs

import "../components"
import "../styles" as Styles

Item {
    id: root

    required property var mainAdapter
    required property var historyAdapter

    readonly property var stateData:
        historyAdapter.state

    readonly property bool hasSelectedRecord:
        stateData.rows.length > 0
        && stateData.selectedIndex >= 0
        && stateData.selectedIndex < stateData.rows.length
        && stateData.record !== null
        && stateData.record !== undefined

    function optionIndex(options, value) {
        return Math.max(0, options.indexOf(value))
    }

    // ==========================================
    // Диалог экспорта
    // ==========================================

    FileDialog {
        id: exportDialog

        title: "Сохранить 3D-модель"

        fileMode: FileDialog.SaveFile

        selectedNameFilter.index: 0
        defaultSuffix: selectedNameFilter.index === 1
            ? "ply"
            : "obj"

        nameFilters: [
            "Wavefront OBJ (*.obj)",
            "Polygon File Format (*.ply)"
        ]

        onAccepted: {
            root.historyAdapter.confirmExport(selectedFile)
        }

        onRejected: {
            root.historyAdapter.cancelExport()
        }
    }

    Connections {
        target: root.historyAdapter

        function onExportPathRequested() {
            exportDialog.open()
        }
    }

    // ==========================================
    // Диалог подтверждения удаления
    // ==========================================

    Dialog {
        id: deleteDialog

        property string recordId: ""

        anchors.centerIn: parent

        title: "Удалить запись?"

        modal: true

        standardButtons: Dialog.Yes | Dialog.No

        Label {
            text: "Запись будет удалена из истории."
        }

        onAccepted: {
            root.historyAdapter.deleteResult(recordId)
        }
    }

    // ==========================================
    // Основная компоновка
    // ==========================================

    RowLayout {
        id: mainLayout

        anchors.fill: parent
        anchors.margins: 16

        spacing: 20

        // ======================================
        // Левая часть — история
        // ======================================

        ColumnLayout {
            id: historyColumn

            Layout.fillWidth: true
            Layout.fillHeight: true

            Layout.preferredWidth: root.hasSelectedRecord
                ? (mainLayout.width - mainLayout.spacing) * 0.58
                : mainLayout.width

            Layout.minimumWidth: 0

            spacing: 14

            Label {
                Layout.leftMargin: 20

                text: "История распознаваний"

                color: Styles.Colors.primary

                font.pixelSize: 18
            }

            // ==================================
            // Фильтры
            // ==================================

            HistoryFilterBar {
                id: filters

                Layout.fillWidth: true

                statusLabelText: "Статус"
                dateLabelText: "Дата"
                sortLabelText: "Сортировка"

                statusOptions:
                    root.stateData.options.status || ["Все"]

                dateOptions:
                    root.stateData.options.date || ["Все даты"]

                sortOptions:
                    root.stateData.options.sort || ["Сначала новые"]

                statusIndex: root.optionIndex(
                    statusOptions,
                    root.stateData.filters.status
                )

                dateIndex: root.optionIndex(
                    dateOptions,
                    root.stateData.filters.date
                )

                sortIndex: root.optionIndex(
                    sortOptions,
                    root.stateData.filters.sort
                )

                onFiltersChanged: function(values) {
                    root.historyAdapter.setFilters(values)
                }
            }

            // ==================================
            // Таблица истории
            // ==================================

            HistoryTable {
                id: historyTable

                Layout.fillWidth: true
                Layout.fillHeight: true

                horizontalPadding: 10
                columnSpacing: 8

                rows: root.stateData.rows

                selectedIndex:
                    root.stateData.selectedIndex

                onRowSelected: function(index, rowData) {
                    root.historyAdapter.select(index)
                }

                onSelectionCleared: {
                    root.historyAdapter.select(-1)
                }
            }

            // ==================================
            // Кнопка возврата
            // ==================================

            ActButton {
                text: "Назад"

                variant: "primary"

                iconName: "arrow_left"
                iconSize: 24
                iconOnRight: false

                Layout.preferredWidth: 190
                Layout.preferredHeight: 56

                onClicked: {
                    root.mainAdapter.openReconstruction()
                }
            }
        }

        // ======================================
        // Правая часть — выбранная запись
        // ======================================

        Rectangle {
            id: previewContainer

            visible: root.hasSelectedRecord

            Layout.fillWidth: true
            Layout.fillHeight: true

            Layout.preferredWidth:
                (mainLayout.width - mainLayout.spacing) * 0.42

            Layout.minimumWidth: 0

            radius: 16

            color: Styles.Colors.secondary

            HistoryPreviewPanel {
                id: previewPanel

                anchors.fill: parent
                anchors.margins: 14

                record: root.stateData.record || null

                onViewClicked: function(itemData) {
                    root.historyAdapter.viewResult()
                }

                onExportClicked: function(itemData) {
                    root.historyAdapter.exportResult()
                }

                onDeleteClicked: function(itemData) {
                    deleteDialog.recordId = String(itemData.id)
                    deleteDialog.open()
                }
            }
        }
    }

    // ==========================================
    // Обновление истории при переходе на экран
    // ==========================================

    Connections {
        target: root.mainAdapter

        function onActiveRouteChanged() {
            if (root.mainAdapter.activeRoute === "history") {
                root.historyAdapter.refresh()
            }
        }
    }

    Component.onCompleted: {
        if (root.mainAdapter.activeRoute === "history") {
            root.historyAdapter.refresh()
        }
    }
}