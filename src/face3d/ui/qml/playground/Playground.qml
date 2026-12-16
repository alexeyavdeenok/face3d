import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

import components
import styles

ApplicationWindow {
    id: window

    visible: true
    width: 1160
    height: 860
    minimumWidth: 780
    minimumHeight: 620
    title: "Face3D — Photo & Settings Playground"

    color: Colors.white

    // Список загруженных фото (0 -> секция скрыта, >= 1 -> видны карточки)
    property var uploadedPhotos: []
    property int selectedPhotoIndex: 0
    property url lightboxImageUrl: ""

    // Режим блока результата: "" | "success" | "error"
    property string resultStatus: ""

    // Гап между блоком загруженных фото и нижним компонентом
    readonly property int photoToBottomGap: 14

    readonly property url samplePhotoUrl: Qt.resolvedUrl("../assets/test_photo.jpg")

    function addUploadedPhoto(fileUrl) {
        if (!fileUrl || fileUrl.toString().length === 0) {
            return
        }
        var current = window.uploadedPhotos.slice()
        var existingIndex = current.indexOf(fileUrl.toString())
        if (existingIndex === -1) {
            existingIndex = current.indexOf(fileUrl)
        }
        if (existingIndex === -1) {
            current.push(fileUrl)
            window.uploadedPhotos = current
            window.selectedPhotoIndex = current.length - 1
        } else {
            window.selectedPhotoIndex = existingIndex
        }
    }

    function removeUploadedPhoto(targetUrl) {
        if (!targetUrl) {
            return
        }
        var next = []
        for (var i = 0; i < window.uploadedPhotos.length; i++) {
            if (String(window.uploadedPhotos[i]) !== String(targetUrl)) {
                next.push(window.uploadedPhotos[i])
            }
        }
        window.uploadedPhotos = next
        if (window.selectedPhotoIndex >= window.uploadedPhotos.length) {
            window.selectedPhotoIndex = Math.max(0, window.uploadedPhotos.length - 1)
        }
    }

    RowLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 20

        SettingsPanel {
            id: settingsPanel
            Layout.preferredWidth: Math.max(250, Math.min(320, window.width * 0.27))
            Layout.fillHeight: true

            items: [
                { key: "detail", title: "Настройка", variant: "switch", checked: true },
                { key: "strength", title: "Настройка", variant: "slider", sliderValue: 75, sliderFrom: 0, sliderTo: 100 },
                { key: "mode", title: "Настройка", variant: "combo", options: ["Режим 1", "Режим 2", "Режим 3"], selectedIndex: 0 },
                { key: "smooth", title: "Настройка", variant: "switch", checked: false }
            ]
        }

        ColumnLayout {
            id: rightColumn
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.alignment: Qt.AlignTop
            spacing: 14

            Flow {
                id: modeSwitcherFlow
                Layout.fillWidth: true
                spacing: 8

                Button {
                    text: "0 фото"
                    onClicked: {
                        window.uploadedPhotos = []
                        window.selectedPhotoIndex = 0
                        window.lightboxImageUrl = ""
                        photoDropZone.clearPhoto()
                    }
                }

                Button {
                    text: "1 фото"
                    onClicked: {
                        window.uploadedPhotos = [window.samplePhotoUrl]
                        window.selectedPhotoIndex = 0
                    }
                }

                Button {
                    text: "3 фото"
                    onClicked: {
                        window.uploadedPhotos = [
                            window.samplePhotoUrl,
                            window.samplePhotoUrl,
                            window.samplePhotoUrl
                        ]
                        window.selectedPhotoIndex = 0
                    }
                }

                Button {
                    text: "Без результата"
                    onClicked: {
                        window.resultStatus = ""
                    }
                }

                Button {
                    text: "Успех"
                    onClicked: {
                        if (window.uploadedPhotos.length === 0) {
                            window.uploadedPhotos = [window.samplePhotoUrl, window.samplePhotoUrl]
                            window.selectedPhotoIndex = 0
                        }
                        window.resultStatus = "success"
                    }
                }

                Button {
                    text: "Ошибка"
                    onClicked: {
                        if (window.uploadedPhotos.length === 0) {
                            window.uploadedPhotos = [window.samplePhotoUrl, window.samplePhotoUrl]
                            window.selectedPhotoIndex = 0
                        }
                        window.resultStatus = "error"
                    }
                }
            }

            // Заполняет всё оставшееся пространство вверх до панели кнопок режимов
            PhotoDropZone {
                id: photoDropZone
                clip: true
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.minimumHeight: 104
                preferredDropHeight: Math.max(104, height - 28)
                rowLayoutBreakpoint: 250

                onFileSelected: function(fileUrl) {
                    window.addUploadedPhoto(fileUrl)
                }
            }

            // Привязан к нижнему компоненту через photoToBottomGap
            UploadedPhotosSection {
                id: uploadedPhotosSection
                Layout.fillWidth: true
                Layout.fillHeight: false
                Layout.preferredHeight: visible ? implicitHeight : 0
                Layout.bottomMargin: visible ? window.photoToBottomGap : 0
                title: "Загруженные фото"
                photoUrls: window.uploadedPhotos
                selectedIndex: window.selectedPhotoIndex
                cardAspectRatio: 4.0 / 3.0
                minCardWidth: 150
                maxCardWidth: 210

                onPhotoClicked: function(index, fileUrl) {
                    window.selectedPhotoIndex = index
                    window.lightboxImageUrl = fileUrl
                }
            }

            ReconstructionResultCard {
                id: resultCard
                visible: window.resultStatus.length > 0
                status: window.resultStatus.length > 0 ? window.resultStatus : "success"
                infoText: window.resultStatus === "error"
                          ? "Не удалось завершить реконструкцию. Проверьте входные фото или параметры."
                          : "Сопутствующая текстовая информация"

                Layout.fillWidth: true
                Layout.fillHeight: false
                Layout.preferredHeight: visible ? implicitHeight : 0

                onDeleteClicked: {
                    window.resultStatus = ""
                }
                onGenerateClicked: {
                    window.resultStatus = "success"
                }
                onRetryClicked: {
                    window.resultStatus = "success"
                }
            }

            RowLayout {
                id: actionsRow
                visible: window.resultStatus.length === 0
                Layout.fillWidth: true
                Layout.preferredHeight: visible ? implicitHeight : 0
                spacing: 16

                Item {
                    Layout.fillWidth: true
                }

                ActButton {
                    id: historyButton
                    text: "История"
                    variant: "secondary"
                    iconText: "↻"
                    Layout.preferredWidth: Math.max(130, Math.min(190, rightColumn.width * 0.22))
                    Layout.preferredHeight: 56
                }

                ActButton {
                    id: generateButton
                    text: "Сгенерировать"
                    variant: "primary"
                    iconText: "▶"
                    iconOnRight: true
                    enabled: window.uploadedPhotos.length > 0
                    Layout.preferredWidth: Math.max(160, Math.min(230, rightColumn.width * 0.26))
                    Layout.preferredHeight: 56

                    onClicked: {
                        window.resultStatus = "success"
                    }
                }
            }
        }
    }

    PhotoLightboxOverlay {
        id: photoLightbox
        imageUrl: window.lightboxImageUrl

        onClosed: {
            window.lightboxImageUrl = ""
        }

        onDeleteRequested: function(targetUrl) {
            window.removeUploadedPhoto(targetUrl)
            window.lightboxImageUrl = ""
        }
    }
}
