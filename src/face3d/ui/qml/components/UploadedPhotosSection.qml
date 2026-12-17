import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

import "../styles" as Styles

ColumnLayout {
    id: root

    property string title: "Загруженные фото"
    property var photoUrls: []
    property int selectedIndex: 0
    property real cardAspectRatio: 4.0 / 3.0
    property real minCardWidth: 160
    property real maxCardWidth: 230
    property var imageFillMode: Image.PreserveAspectCrop

    signal addPhotosRequested()
    signal photoClicked(int index, url fileUrl)

    visible: root.photoUrls && root.photoUrls.length >= 1
    spacing: 10

    readonly property int count: root.photoUrls && root.photoUrls.length > 0 ? root.photoUrls.length + 1 : 0

    readonly property int columnsCount: {
        var avail = Math.max(root.minCardWidth, root.width)
        var step = root.minCardWidth + flowGrid.spacing
        return Math.max(1, Math.floor((avail + flowGrid.spacing) / step))
    }

    readonly property real computedCardWidth: {
        var cols = root.columnsCount
        var totalSpacing = flowGrid.spacing * Math.max(0, cols - 1)
        var rawWidth = (Math.max(root.minCardWidth, root.width) - totalSpacing) / cols
        return Math.max(1, Math.min(root.width, root.maxCardWidth, rawWidth))
    }

    readonly property real computedCardHeight: Math.round(computedCardWidth / root.cardAspectRatio)

    readonly property int rowsCount: {
        if (root.count <= 0) {
            return 0
        }
        return Math.ceil(root.count / root.columnsCount)
    }

    implicitHeight: {
        if (!visible || root.count <= 0) {
            return 0
        }
        var titleH = sectionTitle.implicitHeight
        var gridH = root.rowsCount * root.computedCardHeight + Math.max(0, root.rowsCount - 1) * flowGrid.spacing
        return titleH + root.spacing + gridH
    }

    Label {
        id: sectionTitle
        text: root.title
        color: Styles.Colors.primary
        font.pixelSize: 15
        font.weight: Font.Medium
        Layout.fillWidth: true
    }

    Flow {
        id: flowGrid
        Layout.fillWidth: true
        Layout.preferredHeight: root.rowsCount * root.computedCardHeight + Math.max(0, root.rowsCount - 1) * spacing
        spacing: 16

        Repeater {
            model: root.photoUrls

            delegate: UploadedPhotoCard {
                width: root.computedCardWidth
                height: root.computedCardHeight
                aspectRatio: root.cardAspectRatio
                source: modelData
                fillMode: root.imageFillMode
                selected: index === root.selectedIndex

                onClicked: function(fileUrl) {
                    root.photoClicked(index, fileUrl)
                }
            }
        }

        Rectangle {
            width: root.computedCardWidth
            height: root.computedCardHeight
            radius: 14
            color: addMouseArea.containsMouse ? "#E5E9FF" : "#F2F4FF"
            border.width: 1
            border.color: Styles.Colors.primary

            Text {
                anchors.centerIn: parent
                text: "+"
                color: Styles.Colors.primary
                font.pixelSize: 42
                font.weight: Font.Light
            }

            MouseArea {
                id: addMouseArea
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: root.addPhotosRequested()
            }
        }
    }
}
