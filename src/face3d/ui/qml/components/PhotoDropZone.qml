import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import QtQuick.Effects

import "../styles"

Item {
    id: root

    property alias title: titleLabel.text
    property alias buttonText: selectButton.text
    property alias fileMode: fileDialog.fileMode
    property string selectedFile: ""
    property real minDropHeight: 110
    property real preferredDropHeight: 280
    property real rowLayoutBreakpoint: 250
    property int cornerRadius: 16

    signal fileSelected(url fileUrl)
    signal filesSelected(var fileUrls)
    signal cleared()

    readonly property bool useRowLayout: dropContainer.height < root.rowLayoutBreakpoint

    implicitWidth: 400
    implicitHeight: titleLabel.implicitHeight + 10 + Math.max(root.minDropHeight, root.preferredDropHeight)

    function setPhoto(urlOrPath) {
        if (!urlOrPath)
            return

        var str = urlOrPath.toString()
        if (!str.startsWith("file://") && !str.startsWith("qrc:/") && !str.startsWith("http")) {
            str = "file:///" + str.replace(/\\/g, "/")
        }
        root.selectedFile = str
        root.fileSelected(str)
    }

    function clearPhoto() {
        root.selectedFile = ""
        root.cleared()
    }

    function isImageUrl(urlStr) {
        var lower = urlStr.toString().toLowerCase()
        return lower.endsWith(".png") || lower.endsWith(".jpg") || lower.endsWith(".jpeg")
            || lower.endsWith(".webp") || lower.endsWith(".bmp") || lower.endsWith(".gif")
    }

    FileDialog {
        id: fileDialog
        title: "Выберите фотографию"
        fileMode: FileDialog.OpenFile
        nameFilters: ["Изображения (*.png *.jpg *.jpeg *.webp *.bmp *.gif)", "Все файлы (*)"]

        onAccepted: {
            if (fileDialog.fileMode === FileDialog.OpenFiles) {
                if (selectedFiles.length > 0) {
                    root.setPhoto(selectedFiles[0])
                    root.filesSelected(selectedFiles)
                }
            } else if (selectedFile) {
                root.setPhoto(selectedFile)
            }
        }
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 10

        Label {
            id: titleLabel
            text: "Загрузка фотографий"
            color: Colors.primary
            font.pixelSize: 15
            font.weight: Font.Medium
            Layout.fillWidth: true
        }

        Rectangle {
            id: dropContainer
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumHeight: root.minDropHeight
            Layout.preferredHeight: root.preferredDropHeight
            clip: true

            radius: root.cornerRadius
            color: dropArea.containsDrag
                   ? Qt.rgba(Colors.primary.r, Colors.primary.g, Colors.primary.b, 0.14)
                   : Colors.secondary

            Behavior on color {
                ColorAnimation { duration: 130 }
            }

            Canvas {
                id: dashedBorder
                anchors.fill: parent
                z: 2

                property color strokeColor: dropArea.containsDrag
                                            ? Colors.primary
                                            : Qt.rgba(Colors.primary.r, Colors.primary.g, Colors.primary.b, 0.75)

                onWidthChanged: requestPaint()
                onHeightChanged: requestPaint()
                onStrokeColorChanged: requestPaint()

                onPaint: {
                    var ctx = getContext("2d")
                    ctx.reset()

                    var lw = 2
                    var r = Math.min(root.cornerRadius, width / 2, height / 2)
                    var inset = lw / 2

                    ctx.strokeStyle = strokeColor
                    ctx.lineWidth = lw
                    ctx.setLineDash([7, 6])
                    ctx.lineDashOffset = 0

                    var x = inset
                    var y = inset
                    var w = Math.max(0, width - lw)
                    var h = Math.max(0, height - lw)

                    ctx.beginPath()
                    ctx.moveTo(x + r, y)
                    ctx.lineTo(x + w - r, y)
                    ctx.quadraticCurveTo(x + w, y, x + w, y + r)
                    ctx.lineTo(x + w, y + h - r)
                    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h)
                    ctx.lineTo(x + r, y + h)
                    ctx.quadraticCurveTo(x, y + h, x, y + h - r)
                    ctx.lineTo(x, y + r)
                    ctx.quadraticCurveTo(x, y, x + r, y)
                    ctx.closePath()
                    ctx.stroke()
                }
            }

            DropArea {
                id: dropArea
                anchors.fill: parent
                z: 3

                onEntered: function(drag) {
                    if (!drag.hasUrls) {
                        drag.accepted = false
                        return
                    }
                    drag.acceptProposedAction()
                }

                onDropped: function(drop) {
                    if (!drop.hasUrls || drop.urls.length === 0)
                        return

                    var validUrls = []
                    for (var i = 0; i < drop.urls.length; i++) {
                        if (root.isImageUrl(drop.urls[i])) {
                            validUrls.push(drop.urls[i])
                        }
                    }

                    var chosen = validUrls.length > 0 ? validUrls : drop.urls
                    root.setPhoto(chosen[0])
                    if (chosen.length > 1) {
                        root.filesSelected(chosen)
                    }
                }
            }

            // Режим «в линию» при высоте dropContainer < 250 px
            RowLayout {
                anchors.centerIn: parent
                anchors.leftMargin: 20
                anchors.rightMargin: 20
                width: Math.min(parent.width - 40, 520)
                spacing: 12
                visible: root.selectedFile.length === 0 && root.useRowLayout
                z: 4

                Text {
                    text: dropArea.containsDrag ? "Отпустите, чтобы загрузить" : "Перетащите фото сюда  или"
                    color: Colors.black
                    font.pixelSize: 13
                    font.weight: Font.Normal
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                    Layout.fillWidth: true
                    elide: Text.ElideRight
                }

                Button {
                    id: rowSelectButton
                    text: selectButton.text
                    Layout.preferredWidth: 146
                    Layout.preferredHeight: 40

                    font.pixelSize: 13
                    font.weight: Font.DemiBold

                    background: Rectangle {
                        radius: 12
                        color: rowSelectButton.down
                               ? Qt.darker(Colors.primary, 1.12)
                               : (rowSelectButton.hovered
                                  ? Qt.lighter(Colors.primary, 1.06)
                                  : Colors.primary)

                        layer.enabled: true
                        layer.effect: MultiEffect {
                            shadowEnabled: true
                            shadowColor: Colors.shadow
                            shadowHorizontalOffset: 0
                            shadowVerticalOffset: 3
                            shadowBlur: 0.25
                            shadowOpacity: 1.0
                        }

                        Behavior on color {
                            ColorAnimation { duration: 110 }
                        }
                    }

                    contentItem: Text {
                        text: rowSelectButton.text
                        color: Colors.secondary
                        font: rowSelectButton.font
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                        elide: Text.ElideRight
                    }

                    onClicked: fileDialog.open()
                }
            }

            // Режим «в столбик» при высоте dropContainer >= 250 px
            ColumnLayout {
                anchors.centerIn: parent
                anchors.margins: 16
                width: Math.min(parent.width - 32, 340)
                spacing: 10
                visible: root.selectedFile.length === 0 && !root.useRowLayout
                z: 4

                Text {
                    text: dropArea.containsDrag ? "Отпустите, чтобы загрузить" : "Перетащите фото сюда"
                    color: Colors.black
                    font.pixelSize: Math.max(13, Math.min(16, Math.round(dropContainer.width * 0.032)))
                    font.weight: Font.Normal
                    horizontalAlignment: Text.AlignHCenter
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                }

                Text {
                    text: "или"
                    color: Colors.black
                    opacity: 0.75
                    font.pixelSize: Math.max(12, Math.min(14, Math.round(dropContainer.width * 0.028)))
                    horizontalAlignment: Text.AlignHCenter
                    Layout.fillWidth: true
                    visible: !dropArea.containsDrag
                }

                Button {
                    id: selectButton
                    text: "Выбрать фото"
                    Layout.alignment: Qt.AlignHCenter
                    Layout.topMargin: 2

                    implicitWidth: Math.max(130, Math.min(180, dropContainer.width * 0.35))
                    implicitHeight: 42

                    font.pixelSize: 13
                    font.weight: Font.DemiBold

                    background: Rectangle {
                        radius: 12
                        color: selectButton.down
                               ? Qt.darker(Colors.primary, 1.12)
                               : (selectButton.hovered
                                  ? Qt.lighter(Colors.primary, 1.06)
                                  : Colors.primary)

                        layer.enabled: true
                        layer.effect: MultiEffect {
                            shadowEnabled: true
                            shadowColor: Colors.shadow
                            shadowHorizontalOffset: 0
                            shadowVerticalOffset: 3
                            shadowBlur: 0.25
                            shadowOpacity: 1.0
                        }

                        Behavior on color {
                            ColorAnimation { duration: 110 }
                        }
                    }

                    contentItem: Text {
                        text: selectButton.text
                        color: Colors.secondary
                        font: selectButton.font
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                        elide: Text.ElideRight
                    }

                    onClicked: fileDialog.open()
                }
            }

            Item {
                anchors.fill: parent
                anchors.margins: 10
                visible: root.selectedFile.length > 0
                z: 4

                Image {
                    id: previewImage
                    anchors.fill: parent
                    anchors.bottomMargin: 44
                    source: root.selectedFile
                    fillMode: Image.PreserveAspectFit
                    asynchronous: true
                    cache: false
                }

                RowLayout {
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.bottom: parent.bottom
                    height: 36
                    spacing: 10

                    Button {
                        text: "Заменить"
                        Layout.preferredHeight: 34
                        Layout.preferredWidth: 110
                        font.pixelSize: 12
                        font.weight: Font.DemiBold

                        background: Rectangle {
                            radius: 10
                            color: Colors.white
                            border.width: 1
                            border.color: Colors.controlInactive
                        }

                        contentItem: Text {
                            text: parent.text
                            color: Colors.primary
                            font: parent.font
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                        }

                        onClicked: fileDialog.open()
                    }

                    Item { Layout.fillWidth: true }

                    Button {
                        text: "Удалить"
                        Layout.preferredHeight: 34
                        Layout.preferredWidth: 100
                        font.pixelSize: 12
                        font.weight: Font.DemiBold

                        background: Rectangle {
                            radius: 10
                            color: Colors.dangerTransparent
                            border.width: 1
                            border.color: Colors.danger
                        }

                        contentItem: Text {
                            text: parent.text
                            color: Colors.dangerStrong
                            font: parent.font
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                        }

                        onClicked: root.clearPhoto()
                    }
                }
            }
        }
    }
}