import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Effects

import "../styles" as Styles

Rectangle {
    id: root

    // "success" | "error"
    property string status: "success"

    property string successTitle: "Реконструкция завершена"
    property string errorTitle: "Ошибка реконструкции"
    property string infoText: "Сопутствующая текстовая информация"

    property string exportText: "Экспорт"
    property string viewText: "Просмотр"
    property string deleteText: "Удалить"
    property string historyText: "История"
    property string generateText: "Сгенерировать"
    property string retryText: "Попробовать снова"

    property bool showBottomActions: true

    property int cornerRadius: 18
    property int infoBoxRadius: 14

    signal exportClicked()
    signal viewClicked()
    signal deleteClicked()
    signal historyClicked()
    signal generateClicked()
    signal retryClicked()

    readonly property bool isSuccess:
        status !== "error"

    readonly property color panelColor:
        isSuccess ? "#E5FBE2" : "#FFC4C4"

    readonly property color accentColor:
        isSuccess ? "#1E9E2A" : "#D63031"

    readonly property color infoBorderColor:
        isSuccess ? "#39B54A" : "#E04848"

    implicitWidth: 600
    implicitHeight: mainColumn.implicitHeight + 40

    radius: root.cornerRadius

    color: root.panelColor

    ColumnLayout {
        id: mainColumn

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top

        anchors.margins: 20

        spacing: 16

        // Заголовок результата

        RowLayout {
            Layout.fillWidth: true

            spacing: 10

            Text {
                text: root.isSuccess
                    ? root.successTitle
                    : root.errorTitle

                color: root.accentColor

                font.pixelSize: 15
                font.weight: Font.Medium
            }

            Icon {
                visible: root.isSuccess

                name: "check"
                size: 24
                color: root.accentColor

                Layout.alignment: Qt.AlignVCenter
            }

            Item {
                Layout.fillWidth: true
            }
        }

        // Информация о результате

        Rectangle {
            id: infoBox

            Layout.fillWidth: true

            Layout.preferredHeight:
                root.isSuccess ? 64 : 100

            radius: root.infoBoxRadius

            color: "transparent"

            border.width: 1.5
            border.color: root.infoBorderColor

            Text {
                anchors.fill: parent
                anchors.margins: 14

                text: root.infoText

                color: root.isSuccess
                    ? Styles.Colors.black
                    : root.accentColor

                font.pixelSize: 14

                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter

                wrapMode: Text.WordWrap
                elide: Text.ElideRight
            }
        }

        // Действия с успешным результатом

        RowLayout {
            id: secondaryActionsRow

            visible: root.isSuccess

            Layout.fillWidth: true

            spacing: 18

            // Экспорт

            Button {
                id: exportButton

                text: root.exportText

                Layout.fillWidth: true
                Layout.preferredHeight: 62

                font.pixelSize: 14
                font.weight: Font.Normal

                background: Rectangle {
                    radius: 16

                    color: exportButton.down
                        ? Qt.darker(Styles.Colors.secondary, 1.06)
                        : Styles.Colors.secondary

                    border.width: 1.5
                    border.color: Styles.Colors.primary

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
                }

                onClicked: root.exportClicked()
            }

            // Просмотр

            Button {
                id: viewButton

                text: root.viewText

                Layout.fillWidth: true
                Layout.preferredHeight: 62

                font.pixelSize: 14
                font.weight: Font.Normal

                background: Rectangle {
                    radius: 16

                    color: viewButton.down
                        ? Qt.darker(Styles.Colors.secondary, 1.06)
                        : Styles.Colors.secondary

                    border.width: 1.5
                    border.color: Styles.Colors.primary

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
                }

                onClicked: root.viewClicked()
            }

            // Удаление

            Button {
                id: deleteButton

                text: root.deleteText

                Layout.fillWidth: true
                Layout.preferredHeight: 62

                font.pixelSize: 14
                font.weight: Font.Normal

                background: Rectangle {
                    radius: 16

                    color: deleteButton.down
                        ? Qt.darker(Styles.Colors.secondary, 1.06)
                        : Styles.Colors.secondary

                    border.width: 1.5
                    border.color: Styles.Colors.danger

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

                        spacing: 8

                        Text {
                            anchors.verticalCenter:
                                parent.verticalCenter

                            text: deleteButton.text

                            color: Styles.Colors.danger

                            font: deleteButton.font
                        }

                        Icon {
                            anchors.verticalCenter:
                                parent.verticalCenter

                            name: "trash"
                            size: 20
                            color: Styles.Colors.danger
                        }
                    }
                }

                onClicked: root.deleteClicked()
            }
        }

        // Нижняя панель действий

        RowLayout {
            id: bottomActionsRow

            visible: root.showBottomActions

            Layout.fillWidth: true
            Layout.topMargin: 4

            spacing: 18

            Item {
                Layout.fillWidth: true
            }

            ActButton {
                id: historyBtn

                text: root.historyText

                variant: "secondary"

                iconName: "rotate"
                iconSize: 24

                Layout.preferredWidth: Math.max(
                    140,
                    Math.min(195, root.width * 0.23)
                )

                Layout.preferredHeight: 56

                onClicked: root.historyClicked()
            }

            ActButton {
                id: primaryActionBtn

                text: root.isSuccess
                    ? root.generateText
                    : root.retryText

                variant: "primary"

                iconName: root.isSuccess
                    ? "play"
                    : "rotate"

                iconSize: 24
                iconOnRight: true

                Layout.preferredWidth: Math.max(
                    165,
                    Math.min(235, root.width * 0.27)
                )

                Layout.preferredHeight: 56

                onClicked: {
                    if (root.isSuccess) {
                        root.generateClicked()
                    } else {
                        root.retryClicked()
                    }
                }
            }
        }
    }
}