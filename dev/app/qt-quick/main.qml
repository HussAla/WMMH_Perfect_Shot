import QtQuick
import QtQuick3D

Item {
    id: root
    width: 1000
    height: 700

    View3D {
        anchors.fill: parent

        environment: SceneEnvironment {
            clearColor: "#1e1e1e"
            backgroundMode: SceneEnvironment.Color
            antialiasingMode: SceneEnvironment.MSAA
            antialiasingQuality: SceneEnvironment.High
        }

        PerspectiveCamera {
            id: camera
            position: Qt.vector3d(0, 200, 500)
            eulerRotation.x: -20
            clipFar: 2000
        }

        DirectionalLight {
            eulerRotation.x: -35
            eulerRotation.y: -30
            brightness: 1.2
        }

        PointLight {
            position: Qt.vector3d(0, 250, 200)
            brightness: 40
            quadraticFade: 0.0008
        }

        Model {
            source: "#Rectangle"
            y: -120
            scale: Qt.vector3d(12, 1, 8)
            eulerRotation.x: -90
            materials: PrincipledMaterial {
                baseColor: "#355c3a"
                roughness: 0.85
            }
        }

        Model {
            id: ball1
            source: "#Sphere"
            position: Qt.vector3d(-120, -80, 0)
            scale: Qt.vector3d(1.2, 1.2, 1.2)
            materials: PrincipledMaterial {
                baseColor: "white"
                roughness: 0.2
            }

            NumberAnimation on eulerRotation.y {
                running: true
                loops: Animation.Infinite
                from: 0
                to: 360
                duration: 2500
            }
        }

        Model {
            id: ball2
            source: "#Sphere"
            position: Qt.vector3d(0, -80, 0)
            scale: Qt.vector3d(1.2, 1.2, 1.2)
            materials: PrincipledMaterial {
                baseColor: "red"
                roughness: 0.25
            }

            SequentialAnimation on x {
                running: true
                loops: Animation.Infinite

                NumberAnimation {
                    from: -20
                    to: 80
                    duration: 1800
                    easing.type: Easing.InOutQuad
                }
                NumberAnimation {
                    from: 80
                    to: -20
                    duration: 1800
                    easing.type: Easing.InOutQuad
                }
            }
        }

        Model {
            id: ball3
            source: "#Sphere"
            position: Qt.vector3d(120, -80, 0)
            scale: Qt.vector3d(1.2, 1.2, 1.2)
            materials: PrincipledMaterial {
                baseColor: "blue"
                roughness: 0.2
            }

            SequentialAnimation on z {
                running: true
                loops: Animation.Infinite

                NumberAnimation {
                    from: -80
                    to: 80
                    duration: 2200
                    easing.type: Easing.InOutQuad
                }
                NumberAnimation {
                    from: 80
                    to: -80
                    duration: 2200
                    easing.type: Easing.InOutQuad
                }
            }
        }
    }
}
