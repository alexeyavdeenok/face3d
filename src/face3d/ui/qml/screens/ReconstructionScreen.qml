import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs

import "../components"
import "../styles" as Styles

Item {
    id: root

    required property var generationAdapter

    readonly property var screenState:
        generationAdapter.state

    readonly property bool isRunning:
        screenState.isRunning

    readonly property bool hasPhotos:
        screenState.hasPhotos

    readonly property bool hasResult:
        screenState.hasResult

    readonly property bool hasError:
        screenState.status === "error"

    readonly property bool isLightboxOpen:
        screenState.lightboxOpen

    readonly property int contentMargin: 20
    readonly property int sectionSpacing: 14

    // ==========================================
    // Диалог добавления фотографий
    // ==========================================

    FileDialog {
        id: addPhotosDialog

        title: "Выберите фотографии"

        fileMode: FileDialog.OpenFiles

        nameFilters: [
            "Изображения (*.png *.jpg *.jpeg *.webp *.bmp *.gif)"
        ]

        onAccepted: {
            root.generationAdapter.addPhotos(selectedFiles)
        }
    }

    // ==========================================
    // Диалог экспорта результата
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
            root.generationAdapter.confirmExport(selectedFile)
        }

        onRejected: {
            root.generationAdapter.cancelExport()
        }
    }

    Connections {
        target: root.generationAdapter

        function onExportPathRequested(record) {
            exportDialog.open()
        }
    }

    // ==========================================
    // Основная компоновка экрана
    // ==========================================

    RowLayout {
        id: mainLayout

        anchors.fill: parent
        anchors.margins: root.contentMargin

        // Блокируем основной интерфейс,
        // пока открыт просмотр фотографии.

        enabled: !root.isLightboxOpen

        spacing: 20

        // ======================================
        // Левая панель настроек
        // ======================================

        SettingsPanel {
            id: settingsPanel

            Layout.preferredWidth: Math.max(
                230,
                Math.min(320, root.width * 0.27)
            )

            Layout.fillHeight: true

            items: root.screenState.settings

            enabled: !root.isRunning

            onSettingChanged: function(key, value) {
                root.generationAdapter.updateSetting(
                    key,
                    value
                )
            }
        }

        // ======================================
        // Правая часть экрана
        // ======================================

        ColumnLayout {
            id: rightColumn

            Layout.fillWidth: true
            Layout.fillHeight: true

            spacing: root.sectionSpacing

            // ==================================
            // Прокручиваемая область содержимого
            // ==================================

            Flickable {
                id: contentScroll

                Layout.fillWidth: true
                Layout.fillHeight: true

                clip: true

                Layout.minimumHeight: 0

                flickableDirection:
                    Flickable.VerticalFlick

                boundsBehavior:
                    Flickable.StopAtBounds

                contentWidth: width
                contentHeight: contentColumn.height

                ScrollBar.vertical: ScrollBar {
                    policy: ScrollBar.AsNeeded
                }

                ColumnLayout {
                    id: contentColumn

                    width: Math.max(
                        0,
                        contentScroll.width - 12
                    )

                    readonly property real minimumContentHeight:
                        140
                        + (root.hasPhotos
                            ? photosScroll.sectionHeight + spacing
                            : 0)
                        + (root.isRunning
                            ? 76 + spacing
                            : 0)
                        + (root.hasResult
                            ? resultCard.implicitHeight + spacing
                            : 0)

                    height: Math.max(
                        contentScroll.height,
                        minimumContentHeight
                    )

                    spacing: root.sectionSpacing

                    // ==========================
                    // Область загрузки фотографий
                    // ==========================

                    PhotoDropZone {
                        id: photoDropZone

                        Layout.fillWidth: true
                        Layout.fillHeight: true

                        Layout.minimumHeight: 140
                        Layout.preferredHeight: 140

                        minDropHeight: 110
                        preferredDropHeight: 110

                        rowLayoutBreakpoint: 250

                        fileMode: FileDialog.OpenFiles

                        enabled: !root.isRunning

                        onFileSelected: function(fileUrl) {
                            root.generationAdapter.addPhotos(
                                [fileUrl]
                            )

                            selectedFile = ""
                        }

                        onFilesSelected: function(fileUrls) {
                            root.generationAdapter.addPhotos(
                                fileUrls
                            )

                            selectedFile = ""
                        }
                    }

                    // ==========================
                    // Загруженные фотографии
                    // ==========================

                    Flickable {
                        id: photosScroll

                        visible: root.hasPhotos

                        Layout.fillWidth: true

                        readonly property real sectionHeight:
                            Math.min(
                                photosSection.implicitHeight,
                                170
                            )

                        Layout.minimumHeight: sectionHeight
                        Layout.preferredHeight: sectionHeight
                        Layout.maximumHeight: sectionHeight
                        Layout.fillHeight: false

                        clip: true

                        flickableDirection:
                            Flickable.VerticalFlick

                        boundsBehavior:
                            Flickable.StopAtBounds

                        contentWidth: width
                        contentHeight: photosSection.implicitHeight

                        ScrollBar.vertical: ScrollBar {
                            policy: ScrollBar.AsNeeded
                        }

                        enabled: !root.isRunning

                        UploadedPhotosSection {
                            id: photosSection

                            width: Math.max(
                                0,
                                contentColumn.width - 12
                            )

                            height: implicitHeight

                            photoUrls:
                                root.screenState.photos

                            selectedIndex:
                                root.screenState.selectedPhotoIndex

                            minCardWidth: 120
                            maxCardWidth: 160

                            cardAspectRatio: 4.0 / 3.0

                            onPhotoClicked: function(index, fileUrl) {
                                root.generationAdapter.openPhoto(
                                    index
                                )
                            }

                            onAddPhotosRequested: {
                                addPhotosDialog.open()
                            }
                        }
                    }

                    // ==========================
                    // Процесс генерации
                    // ==========================

                    Rectangle {
                        visible: root.isRunning

                        Layout.fillWidth: true
                        Layout.minimumHeight: 76
                        Layout.preferredHeight: 76
                        Layout.maximumHeight: 76
                        Layout.fillHeight: false

                        radius: 16

                        color: "#EEF0FF"

                        RowLayout {
                            anchors.fill: parent
                            anchors.margins: 16

                            spacing: 14

                            BusyIndicator {
                                running: root.isRunning

                                Layout.preferredWidth: 40
                                Layout.preferredHeight: 40
                            }

                            Label {
                                Layout.fillWidth: true

                                text: "Выполняется реконструкция 3D-модели..."

                                color: Styles.Colors.primary

                                font.pixelSize: 15

                                wrapMode: Text.WordWrap
                            }
                        }
                    }

                    // ==========================
                    // Результат генерации
                    // ==========================

                    ReconstructionResultCard {
                        id: resultCard

                        visible: root.hasResult

                        Layout.fillWidth: true

                        Layout.minimumHeight: implicitHeight
                        Layout.preferredHeight: implicitHeight
                        Layout.maximumHeight: implicitHeight
                        Layout.fillHeight: false

                        status: root.screenState.status

                        infoText: root.screenState.infoText

                        showBottomActions: false

                        onExportClicked: {
                            root.generationAdapter.exportResult()
                        }

                        onViewClicked: {
                            root.generationAdapter.viewResult()
                        }

                        onDeleteClicked: {
                            root.generationAdapter.deleteResult()
                        }
                    }
                }
            }

            // ==================================
            // Нижняя панель кнопок
            // ==================================

            RowLayout {
                id: bottomActions

                Layout.fillWidth: true
                Layout.preferredHeight: 56

                readonly property real secondaryWidth: Math.max(
                    120, Math.min(190, rightColumn.width * 0.25)
                )

                spacing: root.hasResult && width < 550 ? 8 : 14

                Item {
                    Layout.fillWidth: true
                }

                // Кнопка истории

                ActButton {
                    text: "История"

                    variant: "secondary"

                    iconName: "rotate"
                    iconSize: 24
                    iconOnRight: false

                    Layout.preferredWidth: bottomActions.secondaryWidth

                    Layout.preferredHeight: 56

                    enabled: !root.isRunning

                    onClicked: {
                        root.generationAdapter.openHistory()
                    }
                }

                // Сброс текущей реконструкции без удаления записи из истории

                ActButton {
                    text: "Сбросить"
                    variant: "secondary"
                    iconName: "x"
                    iconSize: 24
                    iconOnRight: false

                    visible: root.hasResult
                    enabled: root.hasResult && !root.isRunning

                    Layout.preferredWidth: bottomActions.secondaryWidth
                    Layout.preferredHeight: 56

                    ToolTip.visible: hovered && visible
                    ToolTip.delay: 600
                    ToolTip.text: "Очистить фото и результат. Настройки и история сохранятся."

                    onClicked: {
                        root.generationAdapter.resetReconstruction()
                        contentScroll.contentY = contentScroll.originY
                    }
                }

                // Генерация / повтор / отмена

                ActButton {
                    text: root.isRunning
                        ? "Отменить"
                        : root.hasError
                            ? "Попробовать снова"
                            : "Сгенерировать"

                    variant: "primary"

                    iconName: root.isRunning
                        ? "x"
                        : root.hasError
                            ? "rotate"
                            : "play"

                    iconSize: 24
                    iconOnRight: true

                    Layout.preferredWidth: Math.max(
                        root.hasError ? 220 : 180,
                        Math.min(
                            235,
                            rightColumn.width * 0.4
                        )
                    )

                    Layout.preferredHeight: 56

                    enabled: root.isRunning
                             || root.hasError
                             || root.screenState.canGenerate

                    onClicked: {
                        if (root.isRunning) {
                            root.generationAdapter.cancelGeneration()

                        } else if (root.hasError) {
                            root.generationAdapter.retryGeneration()

                        } else {
                            root.generationAdapter.generate()
                        }
                    }
                }
            }
        }
    }

    // ==========================================
    // Просмотр фотографии поверх экрана
    // ==========================================

    PhotoLightboxOverlay {
        id: lightbox

        anchors.fill: parent

        z: 100

        enabled: root.isLightboxOpen

        imageUrl: root.isLightboxOpen
            ? root.screenState.selectedPhotoUrl
            : ""

        toolbarMode: root.screenState.cropMode
            ? "crop"
            : "view"

        onClosed: {
            root.generationAdapter.closePhoto()
        }

        onCropRequested: {
            root.generationAdapter.startCrop()
        }

        onCropCancelled: {
            root.generationAdapter.cancelCrop()
        }

        onCropConfirmed: function(cropRect) {
            root.generationAdapter.confirmCrop(cropRect)
        }

        onDeleteRequested: function(targetUrl) {
            root.generationAdapter.removeSelectedPhoto()
        }
    }
}