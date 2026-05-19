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
        property rect table_dimensions_2d: Qt.rect(0, 0, 0, 0)
        property vector3d cursorWhiteBallPlanePosition: mapCursorToWhiteBallPlane(cursorScreenPosition.x, cursorScreenPosition.y)

        function updateWhiteBallScreenPosition() {
            if (!camera || !pool_table.whiteBallObject)
                return;
            var mappedPosition = mapFrom3DScene(pool_table.whiteBallObject.scenePosition);
            whiteBallScreenPosition = Qt.point(mappedPosition.x, mappedPosition.y);
            pool_table.updateBallScreenGeometry(game_view_3d);
        }

        function updateTableDimensions2D() {
            // corners must match DEFAULT_WORLD_MIN/MAX_X/Z from pool_table.py so that
            // the Python m2p() coordinate mapping lines up with the rendered table
            var tableY = 0.795254;
            var c1 = mapFrom3DScene(Qt.vector3d(-1.15088, tableY, -0.634354));
            var c2 = mapFrom3DScene(Qt.vector3d( 1.15133, tableY, -0.634354));
            var c3 = mapFrom3DScene(Qt.vector3d( 1.15133, tableY,  0.63589));
            var c4 = mapFrom3DScene(Qt.vector3d(-1.15088, tableY,  0.63589));

            var left   = Math.min(c1.x, c2.x, c3.x, c4.x);
            var right  = Math.max(c1.x, c2.x, c3.x, c4.x);
            var top    = Math.min(c1.y, c2.y, c3.y, c4.y);
            var bottom = Math.max(c1.y, c2.y, c3.y, c4.y);

            table_dimensions_2d = Qt.rect(left, top, right - left, bottom - top);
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

        Component.onCompleted: {
            Qt.callLater(updateWhiteBallScreenPosition);
            Qt.callLater(updateTableDimensions2D);
        }
        onWidthChanged: { updateWhiteBallScreenPosition(); updateTableDimensions2D(); }
        onHeightChanged: { updateWhiteBallScreenPosition(); updateTableDimensions2D(); }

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

    Canvas {
        id: wall_segment_debug
        anchors.fill: parent
        z: 6

        property real debugY: 0.795254

        function requestDebugPaint() {
            requestPaint();
        }

        Connections {
            target: backend
            function onDebugWallSegmentsChanged() {
                wall_segment_debug.requestDebugPaint();
            }

            function onDebugPocketsChanged() {
                wall_segment_debug.requestDebugPaint();
            }
        }

        Connections {
            target: game_view_3d
            function onWhiteBallScreenPositionChanged() {
                wall_segment_debug.requestDebugPaint();
            }
        }

        onPaint: {
            var ctx = getContext("2d");
            ctx.clearRect(0, 0, width, height);

            var segments = backend.debug_wall_segments;
            if (!segments || segments.length === 0)
                return;

            ctx.save();

            var pockets = backend.debug_pockets;
            if (pockets) {
                ctx.lineWidth = 3;
                ctx.strokeStyle = "rgba(255, 210, 0, 0.95)";
                ctx.fillStyle = "rgba(255, 210, 0, 0.18)";

                for (var p = 0; p < pockets.length; ++p) {
                    var pocket = pockets[p];
                    var center = game_view_3d.mapFrom3DScene(Qt.vector3d(pocket.x, debugY, pocket.z));
                    var edgeX = game_view_3d.mapFrom3DScene(Qt.vector3d(pocket.x + pocket.radius, debugY, pocket.z));
                    var edgeZ = game_view_3d.mapFrom3DScene(Qt.vector3d(pocket.x, debugY, pocket.z + pocket.radius));
                    var radiusX = Math.hypot(edgeX.x - center.x, edgeX.y - center.y);
                    var radiusZ = Math.hypot(edgeZ.x - center.x, edgeZ.y - center.y);
                    var radius = (radiusX + radiusZ) / 2;

                    ctx.beginPath();
                    ctx.arc(center.x, center.y, radius, 0, Math.PI * 2);
                    ctx.fill();
                    ctx.stroke();

                    ctx.beginPath();
                    ctx.arc(center.x, center.y, 4, 0, Math.PI * 2);
                    ctx.fillStyle = "rgba(255, 255, 255, 0.95)";
                    ctx.fill();
                    ctx.fillText("P" + String(p + 1), center.x + radius + 4, center.y);
                    ctx.fillStyle = "rgba(255, 210, 0, 0.18)";
                }
            }

            ctx.lineWidth = 4;
            ctx.lineCap = "round";
            ctx.strokeStyle = "rgba(0, 220, 255, 0.9)";
            ctx.fillStyle = "rgba(255, 70, 70, 0.95)";
            ctx.font = "12px sans-serif";
            ctx.textBaseline = "middle";

            for (var i = 0; i < segments.length; ++i) {
                var segment = segments[i];
                var p1 = game_view_3d.mapFrom3DScene(Qt.vector3d(segment.x1, debugY, segment.z1));
                var p2 = game_view_3d.mapFrom3DScene(Qt.vector3d(segment.x2, debugY, segment.z2));

                ctx.beginPath();
                ctx.moveTo(p1.x, p1.y);
                ctx.lineTo(p2.x, p2.y);
                ctx.stroke();

                ctx.beginPath();
                ctx.arc(p1.x, p1.y, 4, 0, Math.PI * 2);
                ctx.arc(p2.x, p2.y, 4, 0, Math.PI * 2);
                ctx.fill();

                var midX = (p1.x + p2.x) / 2;
                var midY = (p1.y + p2.y) / 2;

                var normalStart = game_view_3d.mapFrom3DScene(Qt.vector3d(
                    (segment.x1 + segment.x2) / 2,
                    debugY,
                    (segment.z1 + segment.z2) / 2
                ));
                var normalEnd = game_view_3d.mapFrom3DScene(Qt.vector3d(
                    (segment.x1 + segment.x2) / 2 + segment.nx * 0.08,
                    debugY,
                    (segment.z1 + segment.z2) / 2 + segment.nz * 0.08
                ));
                var normalAngle = Math.atan2(
                    normalEnd.y - normalStart.y,
                    normalEnd.x - normalStart.x
                );
                var arrowLength = 9;

                ctx.strokeStyle = "rgba(255, 80, 210, 0.95)";
                ctx.fillStyle = "rgba(255, 80, 210, 0.95)";
                ctx.lineWidth = 3;
                ctx.beginPath();
                ctx.moveTo(normalStart.x, normalStart.y);
                ctx.lineTo(normalEnd.x, normalEnd.y);
                ctx.stroke();

                ctx.beginPath();
                ctx.moveTo(normalEnd.x, normalEnd.y);
                ctx.lineTo(
                    normalEnd.x - arrowLength * Math.cos(normalAngle - Math.PI / 6),
                    normalEnd.y - arrowLength * Math.sin(normalAngle - Math.PI / 6)
                );
                ctx.lineTo(
                    normalEnd.x - arrowLength * Math.cos(normalAngle + Math.PI / 6),
                    normalEnd.y - arrowLength * Math.sin(normalAngle + Math.PI / 6)
                );
                ctx.closePath();
                ctx.fill();

                ctx.strokeStyle = "rgba(0, 220, 255, 0.9)";
                ctx.fillStyle = "rgba(255, 70, 70, 0.95)";
                ctx.lineWidth = 4;

                ctx.fillStyle = "rgba(255, 255, 255, 0.95)";
                ctx.fillText(String(i + 1), midX + 6, midY);
                ctx.fillStyle = "rgba(255, 70, 70, 0.95)";
            }

            ctx.restore();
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
