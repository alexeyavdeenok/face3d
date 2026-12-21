import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Effects

import "../styles" as Styles

Item {
    id: root

    // Основные свойства
    property string title: "Настройка"
    property string variant: "switch" // "switch" | "slider" | "combo"

    // Переключатель
    property bool checked: true

    // Слайдер
    property real sliderValue: 85
    property real sliderFrom: 0
    property real sliderTo: 100
    property real sliderStep: 0

    // Выпадающий список
    property var options: ["Первый", "Второй", "Третий"]
    property int selectedIndex: 0

    // События
    signal switchChanged(bool value)
    signal optionSelected(int index)
    signal sliderMoved(real value)

    // Размеры
    implicitWidth: 280
    implicitHeight: variant === "slider" ? 136 : 104

    // Фон карточки
    Rectangle {
        anchors.fill: parent
        radius: 16
        color: Styles.Colors.white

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
    }

    // Варианты "switch" и "combo" — заголовок слева, контрол справа
    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 20
        anchors.rightMargin: 20
        spacing: 12
        visible: root.variant !== "slider"

        Text {
            text: root.title
            color: Styles.Colors.black
            font.pixelSize: Math.max(15, Math.min(20, Math.round(root.width * 0.065)))
            Layout.fillWidth: true
            elide: Text.ElideRight
            verticalAlignment: Text.AlignVCenter
        }

        // Переключатель
        Item {
            id: switchControl
            visible: root.variant === "switch"
            Layout.preferredWidth: 56
            Layout.preferredHeight: 32
            Layout.alignment: Qt.AlignVCenter

            Rectangle {
                anchors.fill: parent
                radius: height / 2
                color: root.checked
                       ? Styles.Colors.primary
                       : Styles.Colors.controlInactive

                Behavior on color {
                    ColorAnimation { duration: 150 }
                }

                Rectangle {
                    width: 26
                    height: 26
                    radius: width / 2
                    color: Styles.Colors.white
                    anchors.verticalCenter: parent.verticalCenter
                    x: root.checked ? parent.width - width - 3 : 3

                    Behavior on x {
                        NumberAnimation {
                            duration: 150
                            easing.type: Easing.OutCubic
                        }
                    }
                }
            }

            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: root.switchChanged(!root.checked)
            }
        }

        // Выпадающий список
        ComboBox {
            id: comboControl
            visible: root.variant === "combo"
            model: root.options
            currentIndex: root.selectedIndex
            Layout.preferredWidth: Math.max(96, Math.min(124, Math.round(root.width * 0.38)))
            Layout.preferredHeight: 40
            Layout.alignment: Qt.AlignVCenter

            background: Rectangle {
                color: Styles.Colors.secondary
                radius: 10
            }

            contentItem: Text {
                text: comboControl.displayText
                color: Styles.Colors.primary
                font.pixelSize: 12
                verticalAlignment: Text.AlignVCenter
                leftPadding: 10
                rightPadding: 10
                elide: Text.ElideRight
            }

            onActivated: function(index) {
                root.optionSelected(index)
            }
        }
    }

    // Вариант "slider" — заголовок сверху, слайдер снизу
    ColumnLayout {
        anchors.fill: parent
        anchors.topMargin: 20
        anchors.bottomMargin: 20
        anchors.leftMargin: 20
        anchors.rightMargin: 20
        spacing: 16
        visible: root.variant === "slider"

        RowLayout {
            Layout.fillWidth: true

            Text {
                text: root.title
                color: Styles.Colors.black
                font.pixelSize: Math.max(15, Math.min(20, Math.round(root.width * 0.065)))
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                elide: Text.ElideRight
            }

            Text {
                // Пока ползунок движется, в модели ещё хранится прежнее значение.
                text: sliderControl.value.toFixed(sliderControl.decimalPlaces)
                color: Styles.Colors.primary
                font.pixelSize: 13
            }
        }

        Slider {
            id: sliderControl
            Layout.fillWidth: true
            Layout.preferredHeight: 24
            from: root.sliderFrom
            to: root.sliderTo
            stepSize: root.sliderStep
            value: root.sliderValue
            padding: 0
            live: true

            readonly property int decimalPlaces: stepSize > 0
                && Number.isInteger(stepSize)
                && Number.isInteger(from)
                && Number.isInteger(to) ? 0 : 2

            background: Rectangle {
                x: 0
                y: (sliderControl.height - height) / 2
                width: sliderControl.width
                height: 5
                radius: height / 2
                color: Styles.Colors.controlInactive

                Rectangle {
                    width: sliderControl.visualPosition * parent.width
                    height: parent.height
                    radius: parent.radius
                    color: Styles.Colors.primary
                }
            }

            handle: Rectangle {
                x: sliderControl.visualPosition * (sliderControl.width - width)
                y: (sliderControl.height - height) / 2
                width: 20
                height: 20
                radius: width / 2
                color: Styles.Colors.primary
            }

            // Keep drag updates local; commit once the gesture ends.
            property bool pendingCommit: false

            function commitValue() {
                if (!pendingCommit)
                    return
                pendingCommit = false
                if (Math.abs(value - root.sliderValue) > 0.000001)
                    root.sliderMoved(value)
            }

            onMoved: {
                pendingCommit = true
                if (!pressed)
                    commitValue()
            }

            onPressedChanged: {
                if (!pressed)
                    commitValue()
            }
        }
    }
}