![Python](https://img.shields.io/badge/Python-3.x-blue)
![PySide6](https://img.shields.io/badge/PySide6-Qt%20for%20Python-green)
![QML](https://img.shields.io/badge/QML-Qt%20Quick-41CD52)
![Blender](https://img.shields.io/badge/Blender-3D-orange)
![Figma](https://img.shields.io/badge/Figma-UI%20Design-purple)

![Photoshop](https://img.shields.io/badge/Photoshop-Image%20Editing-31A8FF)
![Logo du projet](dev/app/assets/logo.png)

# WMMH : Perfect Shot
 
A realistic 3D billiards game built in Python with PySide6 and Qt Quick 3D, featuring a custom physics simulation engine, shot trajectory prediction, and a tablet that can be used as a wireless cue controller.
 
![Gameplay](docs/images/gameplay.gif)
<!-- TODO: record 10–20 s of gameplay (ScreenToGif or Win+G) and save it at docs/images/gameplay.gif -->
 
## Features
 
- **Physics engine**: ball-to-ball and cushion collisions with a coefficient of restitution, optimized break-shot collision handling
- **Trajectory prediction**: shows where the cue ball will go before you shoot
- **Heatmaps**: visualize where shots land on the table
- **Tablet controller**: aim and shoot from a tablet
- **Full game flow**: player profiles, rule set, pocket logic, end-game screen, save/load, sound effects

 
## Tech stack
 
- **Python** with **PySide6** (Qt for Python)
- **Qt Quick 3D / QML** for the 3D scene
- **Blender** for the table model and textures 
- **Figma** for UI design
 
## Getting started
 
### Requirements
 
- Python 3.12
 
### Installation
 
```bash
git clone https://github.com/HussAla/WMMH_Le_Coup_Parfait.git
cd WMMH_Le_Coup_Parfait
pip install -r requirements.txt
```
 
### Compile the Qt resources
 
Images and icons are bundled through a Qt resource file. Generate the Python module once (and again whenever an asset changes):
 
```bash
pyside6-rcc dev/app/resource/resource_rc.qrc -o dev/app/resource/compiled_resource_rc.py
```
 
(If you have `make`, `make resources` runs the same command.)
 
### Run
 
```bash
python dev/app/main.py
```
 
### Tablet controller (optional)
 
Start the game, then open http://localhost:6767 on a tablet connected to the same Wi-Fi network.

 
## Team
 
This project was built by a team of 4 students at Cégep du Vieux Montréal (Winter 2026).
<!-- TODO: fill in -->
 
- **Hussein Alawieh**: Physics engine and collision handling, trajectory prediction, audio system, full game flow backend
- **Wassim Kenichi**: 3D asset modelling and full game UI, full game flow frontend and event handling, UI, UX, 3D physics translation
- **Mickael Godard**: Physics engine and collision handling, trajectory prediction
- **Mohamed Maazoun**: UI, UX, collision heatmap
 
## Known issues
 
- Heatmaps stop displaying after loading a saved game or starting a second game.
- Player profiles (bets, wins, losses) are not updated at the end of a game.
- The settings menu on the main screen is not implemented yet.
 
## Use of AI tools
 
- The tablet interface CSS was generated with ChatGPT; the shooting-widget handle was styled by hand.
- `ControllerRequestHandler` in `dev/app/network/server.py` was written with AI assistance.
- AI assisted with refining the collision logic (coefficient of restitution) and with learning QML.
- `PoolTable.qml` was generated from the Blender export with `pyside6-balsamui`.
 
## License and credits
 
- The pool table model (`dev/app/qt-quick/pool_table.glb`) is used under its own license: see [`docs/LICENSE/pool_table_license.pdf`](docs/LICENSE/pool_table_license.pdf).
- Some images in `dev/app/assets` and `dev/app/network/assets` were generated with ChatGPT.
