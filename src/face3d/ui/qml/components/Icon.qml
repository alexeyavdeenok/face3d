import QtQuick
import QtQuick.Effects

Item {
    id: root

    property string name: ""
    property int size: 24
    property color color: "transparent"

    property url source: name.length > 0
        ? Qt.resolvedUrl("../assets/icons/" + name + ".svg")
        : ""

    implicitWidth: size
    implicitHeight: size

    Image {
        id: iconImage

        anchors.fill: parent

        source: root.source

        sourceSize.width: Math.ceil(
            width * Screen.devicePixelRatio
        )

        sourceSize.height: Math.ceil(
            height * Screen.devicePixelRatio
        )

        fillMode: Image.PreserveAspectFit

        smooth: true
        mipmap: true

        layer.enabled: root.color.a > 0

        layer.effect: MultiEffect {
            colorization: 1.0
            colorizationColor: root.color
            autoPaddingEnabled: false
        }
    }
}