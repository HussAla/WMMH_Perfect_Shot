import os
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtCore import QUrl, QObject, Slot
from engine.managers.settings_manager import SettingsManager
from engine.data.sfx_paths import SFX

from shibokensupport import feature  # type: ignore[import-not-found]
feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

class SoundManager(QObject):
    def __init__(self, settings_manager : SettingsManager):
        super().__init__()
        self._sfx : dict[str, QSoundEffect] = {}
        self._base_volumes : dict[str, float] = {}
        self._settings_manager : SettingsManager = settings_manager
        self._master_volume : float = self._settings_manager._master_volume
        self._load_sfx()
        self.update_master_volume(self._master_volume)
        

    def _load_sfx(self) -> None:
        for _, sounds in SFX.items():
            for sound_name, sound_config in sounds.items():
                qsfx = QSoundEffect(self)
                raw_path = sound_config["path"]
                abs_path = os.path.abspath(raw_path)
                if not os.path.exists(abs_path):
                    print(f"❌ ERREUR : Le fichier est introuvable ici -> {abs_path}")
                qsfx.source = QUrl.from_local_file(abs_path)
                self._base_volumes[sound_name] = sound_config["volume"]
                qsfx.volume = sound_config["volume"] * self._master_volume
                self._sfx[sound_name] = qsfx


    def play_sound(self, sound_key : str) -> None:
        if not self._settings_manager.sound_enabled:
            return
        sfx = self._sfx.get(sound_key)
        if sfx:
            sfx.volume = self._base_volumes.get(sound_key, 1.0) * self._master_volume
            sfx.play()


    @Slot(float)
    def update_master_volume(self, volume : float) -> None: 
        self._master_volume = volume
        self._settings_manager.set_master_volume(volume)
        for name, sfx in self._sfx.items():
            sfx.volume = volume * self._base_volumes[name]


    @Slot()
    def stop_all_sounds(self) -> None:
        for sfx in self._sfx.values():
            if sfx.playing:
                sfx.stop()


    def handle_collision_sfx(self, sound_key : str, impulse_mag) -> None:
        if not self._settings_manager.sound_enabled:
            return
        
        max_impulse = 5.0 # TODO : Change based on max impulse from physics model
        volume = min(impulse_mag / max_impulse, 1.0)
        master_volume = self._master_volume

        sfx = self._sfx.get(sound_key)
        if sfx:
            sfx.volume = volume * master_volume
            sfx.play()