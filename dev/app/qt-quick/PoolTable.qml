import QtQuick
import QtQuick3D

Node {
    id: node
    objectName: "pool_table_asset"

    property alias cueObject: cue
    property alias whiteBallObject: white
    readonly property real ballWorldRadius: 0.0285

    function updateBallScreenGeometry(view) {
        var balls = [yellow_full, blue_striped, red_full, blue_full, dark_red_striped, yellow_striped, green_full, purple_striped, orange_full, green_striped, purple_full, red_striped, orange_striped, dark_red_full, white, black];

        for (var i = 0; i < balls.length; ++i) {
            var model = balls[i];
            var ball = backend.balls_handler.get_ball(model.objectName);
            var center = view.mapFrom3DScene(model.scenePosition);
            var modelSize = Qt.vector3d(model.bounds.maximum.x - model.bounds.minimum.x, model.bounds.maximum.y - model.bounds.minimum.y, model.bounds.maximum.z - model.bounds.minimum.z);
            var modelRadius = Math.max(modelSize.x, modelSize.y, modelSize.z) / 2;
            var radius = modelRadius > 0 ? modelRadius : ballWorldRadius;
            var edgeX = view.mapFrom3DScene(model.scenePosition.plus(Qt.vector3d(radius, 0, 0)));
            var edgeZ = view.mapFrom3DScene(model.scenePosition.plus(Qt.vector3d(0, 0, radius)));
            var dx = edgeX.x - center.x;
            var dy = edgeX.y - center.y;
            var dzx = edgeZ.x - center.x;
            var dzy = edgeZ.y - center.y;

            ball.position_2d = Qt.point(center.x, center.y);
            ball.radius_2d = Math.max(Math.sqrt(dx * dx + dy * dy), Math.sqrt(dzx * dzx + dzy * dzy));
        }
    }

    // Resources
    property url textureData: "maps/textureData.png"
    property url textureData24: "maps/textureData24.jpg"
    property url textureData28: "maps/textureData28.jpg"
    property url textureData6: "maps/textureData6.jpg"
    property url textureData15: "maps/textureData15.jpg"
    property url textureData8: "maps/textureData8.jpg"
    property url textureData19: "maps/textureData19.jpg"
    property url textureData10: "maps/textureData10.jpg"
    property url textureData17: "maps/textureData17.png"
    property url textureData26: "maps/textureData26.png"
    property url textureData69: "maps/textureData69.png"
    property url textureData71: "maps/textureData71.png"
    property url textureData73: "maps/textureData73.png"
    property url textureData80: "maps/textureData80.png"
    property url textureData82: "maps/textureData82.png"
    property url textureData84: "maps/textureData84.png"
    property url textureData90: "maps/textureData90.png"
    property url textureData92: "maps/textureData92.png"
    Texture {
        id: _6_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData24
    }
    Texture {
        id: _0_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData6
    }
    Texture {
        id: _10_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData71
    }
    Texture {
        id: _1_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData8
    }
    Texture {
        id: _11_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData73
    }
    Texture {
        id: _2_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData10
    }
    Texture {
        id: _12_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData80
    }
    Texture {
        id: _7_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData26
    }
    Texture {
        id: _13_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData82
    }
    Texture {
        id: _3_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData15
    }
    Texture {
        id: _14_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData84
    }
    Texture {
        id: _4_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData17
    }
    Texture {
        id: _15_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData90
    }
    Texture {
        id: _5_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData19
    }
    Texture {
        id: _16_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData92
    }
    Texture {
        id: _8_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData28
    }
    Texture {
        id: _17_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData
    }
    Texture {
        id: _9_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData69
    }
    PrincipledMaterial {
        id: poker_material
        objectName: "poker"
        baseColorMap: _9_texture
        metalnessMap: _10_texture
        roughnessMap: _10_texture
        roughness: 1
        normalMap: _11_texture
        occlusionMap: _10_texture
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: plank_flooring_04_material
        objectName: "plank_flooring_04"
        baseColorMap: _0_texture
        metalnessMap: _1_texture
        roughnessMap: _1_texture
        roughness: 1
        normalMap: _2_texture
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: pool_001_material
        objectName: "pool.001"
        baseColorMap: _3_texture
        metalnessMap: _4_texture
        roughnessMap: _4_texture
        metalness: 1
        roughness: 1
        normalMap: _5_texture
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
        indexOfRefraction: 1.4500000476837158
    }
    PrincipledMaterial {
        id: ball_001_material
        objectName: "ball.001"
        baseColorMap: _6_texture
        metalnessMap: _7_texture
        roughnessMap: _7_texture
        metalness: 1
        roughness: 1
        normalMap: _8_texture
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
        indexOfRefraction: 1.4500000476837158
    }
    PrincipledMaterial {
        id: casino_material
        objectName: "casino"
        baseColorMap: _12_texture
        metalnessMap: _13_texture
        roughnessMap: _13_texture
        roughness: 1
        normalMap: _14_texture
        occlusionMap: _13_texture
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: furniture1_material
        objectName: "furniture1"
        baseColorMap: _15_texture
        metalnessMap: _16_texture
        roughnessMap: _16_texture
        roughness: 1
        normalMap: _17_texture
        occlusionMap: _16_texture
        emissiveFactor: Qt.vector3d(1.49012e-07, 1.34518e-07, 8.24853e-10)
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }

    // Nodes:
    Node {
        id: root
        objectName: "pool_table_model_root"
        Model {
            id: floor
            castsShadows: true
            receivesShadows: true
            objectName: "Floor"
            scale: Qt.vector3d(0.00228466, 0.001, 0.00191796)
            source: "meshes/mesh_006_mesh.mesh"
            materials: [plank_flooring_04_material]
        }
        Model {
            id: table
            castsShadows: true
            receivesShadows: true
            objectName: "table"
            position: Qt.vector3d(-0.00340748, 0.612429, 0.0338783)
            source: "meshes/mesh_007_mesh.mesh"
            materials: [pool_001_material]
        }
        Model {
            id: cue
            castsShadows: true
            receivesShadows: true
            visible: backend.cue.visible
            objectName: "cue"
            position: backend.cue.position
            eulerRotation: backend.cue.rotation
            source: "meshes/mesh_020_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: yellow_full
            castsShadows: true
            receivesShadows: true
            objectName: "yellow_full"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_003_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: blue_striped
            castsShadows: true
            receivesShadows: true
            objectName: "blue_striped"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_001_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: red_full
            castsShadows: true
            receivesShadows: true
            objectName: "red_full"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_004_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: blue_full
            castsShadows: true
            receivesShadows: true
            objectName: "blue_full"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_005_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: dark_red_striped
            castsShadows: true
            receivesShadows: true
            objectName: "dark_red_striped"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_008_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: yellow_striped
            castsShadows: true
            receivesShadows: true
            objectName: "yellow_striped"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_010_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: green_full
            castsShadows: true
            receivesShadows: true
            objectName: "green_full"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_011_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: purple_striped
            castsShadows: true
            receivesShadows: true
            objectName: "purple_striped"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_012_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: orange_full
            castsShadows: true
            receivesShadows: true
            objectName: "orange_full"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_013_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: green_striped
            castsShadows: true
            receivesShadows: true
            objectName: "green_striped"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_014_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: purple_full
            castsShadows: true
            receivesShadows: true
            objectName: "purple_full"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_015_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: red_striped
            castsShadows: true
            receivesShadows: true
            objectName: "red_striped"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_016_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: orange_striped
            castsShadows: true
            receivesShadows: true
            objectName: "orange_striped"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_017_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: dark_red_full
            castsShadows: true
            receivesShadows: true
            objectName: "dark_red_full"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_018_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: white
            castsShadows: true
            receivesShadows: true
            objectName: "white"
            property vector3d modelSize: Qt.vector3d(bounds.maximum.x - bounds.minimum.x, bounds.maximum.y - bounds.minimum.y, bounds.maximum.z - bounds.minimum.z)
            property real radius: Math.max(modelSize.x, modelSize.y, modelSize.z) / 2
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_019_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: black
            castsShadows: true
            receivesShadows: true
            objectName: "black"
            visible: backend.balls_handler.get_ball(objectName).visible
            position: backend.balls_handler.get_ball(objectName).position
            rotation: backend.balls_handler.get_ball(objectName).rotation
            source: "meshes/mesh_009_mesh.mesh"
            materials: [ball_001_material]
        }
        Node {
            id: sketchfab_model
            objectName: "Sketchfab_model"
            position: Qt.vector3d(9.83796, 1.51965, -6.24809)
            rotation: Qt.quaternion(0.707107, -0.707107, 0, 0)
            scale: Qt.vector3d(1, 1, 1)
            Node {
                id: b7d6df8cfbe149be8794c696e6f5b00b_fbx
                objectName: "b7d6df8cfbe149be8794c696e6f5b00b.fbx"
                rotation: Qt.quaternion(0.707107, 0.707107, 0, 0)
                scale: Qt.vector3d(0.01, 0.01, 0.01)
                Node {
                    id: rootNode
                    objectName: "RootNode"
                    Node {
                        id: armchair
                        objectName: "armchair"
                        position: Qt.vector3d(392.205, 45.6531, 64.322)
                        rotation: Qt.quaternion(-0.144069, 0.144069, 0.692275, 0.692275)
                        scale: Qt.vector3d(100, 100, 100)
                        Model {
                            id: armchair_poker_0
                            castsShadows: true
                            receivesShadows: true
                            objectName: "armchair_poker_0"
                            position: Qt.vector3d(14.7551, 0.854573, -1.72678)
                            rotation: Qt.quaternion(-0.303554, 0, 0, 0.952814)
                            scale: Qt.vector3d(0.606506, 0.606506, 0.606506)
                            source: "meshes/armchair_poker_0_mesh.mesh"
                            materials: [poker_material]
                        }
                    }
                    Node {
                        id: bar
                        objectName: "bar"
                        position: Qt.vector3d(-339.121, 101.733, 29.5615)
                        rotation: Qt.quaternion(-0.5, 0.5, 0.5, 0.5)
                        scale: Qt.vector3d(101.233, 101.233, 101.233)
                    }
                    Node {
                        id: casino
                        objectName: "casino"
                        position: Qt.vector3d(-2.82983, 100.06, 44.8831)
                        rotation: Qt.quaternion(0.707107, -0.707107, 0, 0)
                        scale: Qt.vector3d(100, 100, 100)
                        Model {
                            id: casino_casino_0
                            castsShadows: true
                            receivesShadows: true
                            objectName: "casino_casino_0"
                            position: Qt.vector3d(-11.4722, -7.26736, -1.54519)
                            rotation: Qt.quaternion(0.485653, 0, 0, 0.874152)
                            source: "meshes/casino_casino_0_mesh.mesh"
                            materials: [casino_material]
                        }
                    }
                    Node {
                        id: lamp_001
                        objectName: "lamp.001"
                        position: Qt.vector3d(544.005, 231.99, 49.3515)
                        rotation: Qt.quaternion(0.707107, -0.707107, 0, 0)
                        scale: Qt.vector3d(100, 100, 100)
                        Model {
                            id: lamp_001_furniture1_0
                            castsShadows: true
                            receivesShadows: true
                            objectName: "lamp.001_furniture1_0"
                            position: Qt.vector3d(-13.8486, -6.97872, -2.12421)
                            scale: Qt.vector3d(0.730004, 0.730004, 0.730004)
                            source: "meshes/lamp_001_furniture1_0_mesh.mesh"
                            materials: [furniture1_material]
                        }
                    }
                    Node {
                        id: poker_table
                        objectName: "poker_table"
                        position: Qt.vector3d(217.245, 26.3694, 86.8251)
                        rotation: Qt.quaternion(0.694202, -0.694202, 0.134477, 0.134477)
                        scale: Qt.vector3d(100, 100, 100)
                    }
                    Node {
                        id: wardrobe
                        objectName: "wardrobe"
                        position: Qt.vector3d(-712.49, 139.898, 52.6639)
                        rotation: Qt.quaternion(0.707107, -0.707107, 0, 0)
                        scale: Qt.vector3d(100, 100, 100)
                        Model {
                            id: wardrobe_furniture1_0
                            castsShadows: true
                            receivesShadows: true
                            objectName: "wardrobe_furniture1_0"
                            position: Qt.vector3d(-2.74616, -4.3133, -1.39795)
                            source: "meshes/wardrobe_furniture1_0_mesh.mesh"
                            materials: [furniture1_material]
                        }
                    }
                }
            }
        }
    }

    // Animations:
}
