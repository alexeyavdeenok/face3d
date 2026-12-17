import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

import "screens"

ApplicationWindow {
    id: window

    // ==========================================
    // Адаптеры приложения
    // ==========================================

    required property var mainAdapter
    required property var generationAdapter
    required property var historyAdapter

    // ==========================================
    // Параметры главного окна
    // ==========================================

    width: 1160
    height: 860

    minimumWidth: 780
    minimumHeight: 620

    visible: true

    title: "Face3D"

    color: "#FFFFFF"

    // ==========================================
    // Навигация между экранами
    // ==========================================

    StackLayout {
        id: screenStack

        anchors.fill: parent

        currentIndex:
            window.mainAdapter.activeRoute === "history"
            ? 1
            : 0

        // ======================================
        // Экран реконструкции
        // ======================================

        ReconstructionScreen {
            id: reconstructionScreen

            generationAdapter:
                window.generationAdapter
        }

        // ======================================
        // Экран истории
        // ======================================

        HistoryScreen {
            id: historyScreen

            mainAdapter:
                window.mainAdapter

            historyAdapter:
                window.historyAdapter
        }
    }

    // ==========================================
    // Общий диалог сообщений
    // ==========================================

    Dialog {
        id: messageDialog

        property string messageText: ""

        anchors.centerIn: parent

        width: Math.min(
            460,
            window.width - 40
        )

        modal: true

        standardButtons: Dialog.Ok

        contentItem: Label {
            text: messageDialog.messageText

            wrapMode: Text.WordWrap

            padding: 16
        }
    }

    // ==========================================
    // Отображение сообщения
    // ==========================================

    function showMessage(dialogTitle, message) {
        messageDialog.title = dialogTitle

        messageDialog.messageText = message

        messageDialog.open()
    }

    // ==========================================
    // Сигналы главного адаптера
    // ==========================================

    Connections {
        target: window.mainAdapter

        function onErrorOccurred(message) {
            window.showMessage(
                "Ошибка",
                message
            )
        }
    }

    // ==========================================
    // Сигналы экрана реконструкции
    // ==========================================

    Connections {
        target: window.generationAdapter

        function onErrorOccurred(message) {
            window.showMessage(
                "Ошибка",
                message
            )
        }

        function onMessageOccurred(message) {
            window.showMessage(
                "Информация",
                message
            )
        }
    }

    // ==========================================
    // Сигналы экрана истории
    // ==========================================

    Connections {
        target: window.historyAdapter

        function onErrorOccurred(message) {
            window.showMessage(
                "Ошибка",
                message
            )
        }

        function onMessageOccurred(message) {
            window.showMessage(
                "Информация",
                message
            )
        }
    }

    // ==========================================
    // Закрытие приложения
    // ==========================================

    onClosing: function(close) {
        if (window.generationAdapter.state.isRunning) {
            close.accepted = false

            window.showMessage(
                "Реконструкция выполняется",
                "Дождитесь завершения или отмените генерацию."
            )

        } else {
            window.mainAdapter.saveState()

            close.accepted = true
        }
    }
}