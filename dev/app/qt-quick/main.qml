import QtQuick
import QtQuick.Controls
import QtQuick3D
import QtQuick3D.Helpers

Item {
    visible: true

    View3D {
        id: game_view_3d
        anchors.fill: parent
        objectName: "game_view_3d"
        property point whiteBallScreenPosition: Qt.point(0, 0)
        property point cursorScreenPosition: Qt.point(0, 0)
        property vector3d cursorWhiteBallPlanePosition: mapCursorToWhiteBallPlane(cursorScreenPosition.x, cursorScreenPosition.y)

        function updateWhiteBallScreenPosition() {
            if (!camera || !pool_table.whiteBallObject)
                return;
            var mappedPosition = mapFrom3DScene(pool_table.whiteBallObject.scenePosition);
            whiteBallScreenPosition = Qt.point(mappedPosition.x, mappedPosition.y);
        }

        function mapCursorToWhiteBallPlane(x, y) {
            if (!camera || !pool_table.whiteBallObject)
                return Qt.vector3d(0, 0, 0);

            var nearPoint = mapTo3DScene(Qt.vector3d(x, y, 0));
            var farPoint = mapTo3DScene(Qt.vector3d(x, y, 1));
            var direction = farPoint.minus(nearPoint);
            var whiteY = pool_table.whiteBallObject.scenePosition.y;

            if (Math.abs(direction.y) < 0.00001)
                return pool_table.whiteBallObject.scenePosition;

            var distance = (whiteY - nearPoint.y) / direction.y;
            return nearPoint.plus(direction.times(distance));
        }

        Component.onCompleted: Qt.callLater(updateWhiteBallScreenPosition)
        onWidthChanged: updateWhiteBallScreenPosition()
        onHeightChanged: updateWhiteBallScreenPosition()

        FrameAnimation {
            running: true
            onTriggered: game_view_3d.updateWhiteBallScreenPosition()
        }

        SpotLight {
            position: Qt.vector3d(-3, 8, 4)
            eulerRotation: Qt.vector3d(-58, -28, 0)
            brightness: 2
            coneAngle: 70
            innerConeAngle: 32
            castsShadow: true
            shadowMapQuality: Light.ShadowMapQualityVeryHigh
            shadowFactor: 95
            shadowFilter: 3
            color: "#fff1c8"
        }

        DirectionalLight {
            eulerRotation: Qt.vector3d(-35, 130, 0)
            brightness: 0.01
            castsShadow: true
            color: "#9fb7ff"
        }
        camera: main_camera
        environment: SceneEnvironment {
            clearColor: "#20242b"
            backgroundMode: SceneEnvironment.Color
            antialiasingMode: SceneEnvironment.MSAA
            antialiasingQuality: SceneEnvironment.VeryHigh
            temporalAAEnabled: true
            temporalAAStrength: 0.25
            lightProbe: Texture {
                source: "hdr/studio.hdr"
            }
        }

        PerspectiveCamera {
            id: main_camera
            position: backend.camera.position
            eulerRotation: backend.camera.rotation
            clipNear: 0.1
            clipFar: 100
        }
        PoolTable {
            id: pool_table
            objectName: "pool_table"
        }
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
