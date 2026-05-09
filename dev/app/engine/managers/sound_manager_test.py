import sys
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QSlider, QLabel, QHBoxLayout
from PySide6.QtCore import Qt

from shibokensupport import feature  # type: ignore[import-not-found]
feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

# Importe tes classes (ajuste les chemins selon ta structure)
from engine.managers.sound_manager import SoundManager
from engine.managers.settings_manager import SettingsManager 
from engine.data.sfx_paths import SFX


# To run, paste this command in terminal : cd c:\WMMH_Le_Coup_Parfait\dev\app ; python -m engine.managers.sound_manager_test 

# Generé par Gemini 3 pour tester SoundManager                   
class SoundTestWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.minimum_width = 400

        # 1. Initialisation des dépendances
        # On crée un faux SettingsManager ou un vrai si simple
        self.settings = SettingsManager() 
        self.sound_manager = SoundManager(self.settings)

        # 2. Mise en page
        self.layout = QVBoxLayout(self)

        # 1. Contrôle MASTER
        self.add_control_row("MASTER", self.sound_manager.update_master_volume, self.sound_manager.toggle_master_mute)
        
        # 2. Contrôle MUSIQUE
        self.add_control_row("MUSIQUE", self.sound_manager.update_music_volume, self.sound_manager.toggle_music_mute)
        
        # 3. Contrôle SFX
        self.add_control_row("SFX", self.sound_manager.update_sfx_volume, self.sound_manager.toggle_sfx_mute)



        # --- Section Boutons de Sons ---
        # On parcourt ton dictionnaire SFX pour créer les boutons automatiquement
        for category, sounds in SFX.items():
            self.layout.add_widget(QLabel(f"\n--- {category} ---"))
            for sound_name in sounds.keys():
                btn = QPushButton(f"Jouer : {sound_name}")
                # On utilise une "lambda default value" pour capturer le nom correctement
                btn.clicked.connect(lambda checked=False, name=sound_name: self.play(name))
                self.layout.add_widget(btn)

        self.stop_btn = QPushButton("Arrêter les sons")
        self.stop_btn.clicked.connect(self.sound_manager.stop_all_sounds)
        self.layout.add_widget(self.stop_btn)

    def add_control_row(self, label_text, volume_slot, mute_slot):
        row = QHBoxLayout()
        row.add_widget(QLabel(f"{label_text}:"))
        
        # Slider
        slider = QSlider(Qt.Horizontal)
        slider.set_range(0, 100)
        slider.set_value(100)
        slider.valueChanged.connect(lambda v: volume_slot(v / 100.0))
        row.add_widget(slider)
        
        # Bouton Mute (Checkable)
        btn = QPushButton("Mute")
        btn.checkable = True
        btn.toggled.connect(mute_slot)
        row.add_widget(btn)
        
        self.layout.add_layout(row)

    def play(self, name):
        print(f"Test du son : {name}")
        # Test de la méthode standard
        self.sound_manager.play_sound(name)

    def change_volume(self, value):
        float_vol = value / 100.0
        self.sound_manager.update_master_volume(float_vol)
        print(f"Master Volume mis à jour : {float_vol}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SoundTestWindow()
    window.show()
    sys.exit(app.exec())