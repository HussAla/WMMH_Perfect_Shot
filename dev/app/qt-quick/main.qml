import QtQuick
import QtQuick.Controls
import QtQuick3D
import QtQuick3D.Helpers

Item {
    visible: true

    View3D {
        anchors.fill: parent

        PointLight {
            eulerRotation: Qt.vector3d(-45, 35, 0)
            position: Qt.vector3d(10, 10, 0)
            brightness: 1
            castsShadow: true
            shadowMapQuality: Light.ShadowMapQualityHigh
            shadowFactor: 50
            shadowFilter: 10
        }
        camera: main_camera
        environment: SceneEnvironment {
            clearColor: "#20242b"
            backgroundMode: SceneEnvironment.Color
            antialiasingMode: SceneEnvironment.MSAA
            antialiasingQuality: SceneEnvironment.High
            lightProbe: Texture {
                source: "hdr/studio.hdr"
            }
        }

        PerspectiveCamera {
            id: main_camera
            position: Qt.vector3d(0, 3, 5)
            eulerRotation: Qt.vector3d(-28, 0, 0)
            clipNear: 0.1
            clipFar: 100
        }
        PoolTable {
            id: pool_table
        }
    }
    WasdController {
        controlledObject: main_camera
        speed: .02
    }
    Rectangle {
        width: label.implicitWidth + 24
        height: label.implicitHeight + 12
        color: "red"
        anchors.bottom: parent.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        z: 10

        Text {
            id: label
            anchors.centerIn: parent
            text: "You can control the camera for debug purposes only; WASD (movement) + mouse left click (rotation)"
            color: "white"
        }
    }
}
