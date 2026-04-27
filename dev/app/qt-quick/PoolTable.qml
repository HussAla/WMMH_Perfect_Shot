import QtQuick
import QtQuick3D

Node {
    id: node

    // Resources
    property url textureData: "maps/textureData.jpg"
    property url textureData6: "maps/textureData6.jpg"
    property url textureData8: "maps/textureData8.png"
    property url textureData10: "maps/textureData10.jpg"
    property url textureData24: "maps/textureData24.jpg"
    property url textureData15: "maps/textureData15.jpg"
    property url textureData17: "maps/textureData17.png"
    property url textureData26: "maps/textureData26.png"
    property url textureData28: "maps/textureData28.jpg"
    Texture {
        id: _7_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData26
    }
    Texture {
        id: _0_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData6
    }
    Texture {
        id: _1_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData8
    }
    Texture {
        id: _2_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData10
    }
    Texture {
        id: _6_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData24
    }
    Texture {
        id: _3_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData15
    }
    Texture {
        id: _4_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData17
    }
    Texture {
        id: _5_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData
    }
    Texture {
        id: _8_texture
        generateMipmaps: true
        mipFilter: Texture.Linear
        source: node.textureData28
    }
    PrincipledMaterial {
        id: ball_001_material
        objectName: "ball.001"
        baseColorMap: _6_texture
        metalnessMap: _7_texture
        roughnessMap: _7_texture
        metalness: 0
        roughness: 0.35
        normalMap: _8_texture
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
        indexOfRefraction: 1.4500000476837158
    }
    PrincipledMaterial {
        id: floor_001_material
        objectName: "floor.001"
        baseColorMap: _0_texture
        metalnessMap: _1_texture
        roughnessMap: _1_texture
        metalness: 0
        roughness: 0.6
        normalMap: _2_texture
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
        indexOfRefraction: 1.4500000476837158
    }
    PrincipledMaterial {
        id: pool_001_material
        objectName: "pool.001"
        baseColorMap: _3_texture
        metalnessMap: _4_texture
        roughnessMap: _4_texture
        metalness: 0
        roughness: 0.45
        normalMap: _5_texture
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
        indexOfRefraction: 1.4500000476837158
    }

    // Nodes:
    Node {
        id: root
        objectName: "ROOT"
        Model {
            id: floor
            objectName: "Floor"
            scale: Qt.vector3d(0.001, 0.001, 0.001)
            source: "meshes/mesh_006_mesh.mesh"
            materials: [floor_001_material]
        }
        Model {
            id: table
            objectName: "table"
            position: Qt.vector3d(-0.00340748, 0.612429, 0.0338783)
            source: "meshes/mesh_007_mesh.mesh"
            materials: [pool_001_material]
        }
        Model {
            id: cue
            objectName: "cue"
            position: Qt.vector3d(0.00337172, 1.27255, 0.000425771)
            source: "meshes/mesh_020_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: yellow_full
            objectName: "yellow_full"
            position: Qt.vector3d(0.295624, 0.795254, -0.003177)
            source: "meshes/mesh_003_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: blue_striped
            objectName: "blue_striped"
            position: Qt.vector3d(0.47054, 0.795254, -0.105643)
            source: "meshes/mesh_001_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: red_full
            objectName: "red_full"
            position: Qt.vector3d(0.426694, 0.795254, -0.0800573)
            source: "meshes/mesh_004_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: blue_full
            objectName: "blue_full"
            position: Qt.vector3d(0.339228, 0.795254, -0.0287884)
            source: "meshes/mesh_005_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: dark_red_full_001
            objectName: "dark_red_full.001"
            position: Qt.vector3d(0.339263, 0.795254, 0.0221801)
            source: "meshes/mesh_008_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: yellow_striped
            objectName: "yellow_striped"
            position: Qt.vector3d(0.382831, 0.795254, -0.0544212)
            source: "meshes/mesh_010_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: green_full
            objectName: "green_full"
            position: Qt.vector3d(0.383017, 0.795254, 0.0474667)
            source: "meshes/mesh_011_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: purple_striped
            objectName: "purple_striped"
            position: Qt.vector3d(0.426694, 0.795254, -0.0290686)
            source: "meshes/mesh_012_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: orange_full
            objectName: "orange_full"
            position: Qt.vector3d(0.426694, 0.795254, 0.0220215)
            source: "meshes/mesh_013_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: green_striped
            objectName: "green_striped"
            position: Qt.vector3d(0.426694, 0.795254, 0.0732849)
            source: "meshes/mesh_014_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: purple_full
            objectName: "purple_full"
            position: Qt.vector3d(0.470305, 0.795254, -0.00356185)
            source: "meshes/mesh_015_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: red_striped
            objectName: "red_striped"
            position: Qt.vector3d(0.470585, 0.795254, -0.054774)
            source: "meshes/mesh_016_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: orange_striped
            objectName: "orange_striped"
            position: Qt.vector3d(0.4704, 0.795254, 0.0478203)
            source: "meshes/mesh_017_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: dark_red_full
            objectName: "dark_red_full"
            position: Qt.vector3d(0.470798, 0.795254, 0.0988432)
            source: "meshes/mesh_018_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: white
            objectName: "white"
            position: Qt.vector3d(-0.601481, 0.795254, -0.003177)
            source: "meshes/mesh_019_mesh.mesh"
            materials: [ball_001_material]
        }
        Model {
            id: black
            objectName: "black"
            position: Qt.vector3d(0.382804, 0.795254, -0.0034503)
            source: "meshes/mesh_009_mesh.mesh"
            materials: [ball_001_material]
        }
    }

    // Animations:
}
