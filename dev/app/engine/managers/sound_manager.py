import os
import time

from engine.data.sfx_paths import SFX
from engine.managers.settings_manager import SettingsManager
from PySide6.QtCore import QObject, QUrl, Slot
from PySide6.QtMultimedia import QSoundEffect
from shibokensupport import feature  # type: ignore[import-not-found]

feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()


class SoundManager(QObject):
    def __init__(self, settings_manager: SettingsManager):
        super().__init__()
        self._sfx: dict[str, QSoundEffect] = {}
        self._base_volumes: dict[str, float] = {}
        self._settings_manager: SettingsManager = settings_manager
        self._master_volume: float = self._settings_manager._master_volume
        self._sfx_volume: float = self._settings_manager._sfx_volume
        self._music_volume: float = self._settings_manager._music_volume
        self._last_played_times : dict[str, float] = {}
        self._load_sfx()
        self.update_all_volumes()

    def _load_sfx(self) -> None:
        for _, sounds in SFX.items():
            for sound_name, sound_config in sounds.items():
                qsfx = QSoundEffect(self)
                raw_path = sound_config["path"]
                abs_path = os.path.abspath(raw_path)
                qsfx.source = QUrl.from_local_file(abs_path)
                if sound_name == "Background_Music":
                    qsfx.set_loop_count(-2)
                self._base_volumes[sound_name] = sound_config["volume"]
                qsfx.volume = sound_config["volume"] * self._master_volume
                self._sfx[sound_name] = qsfx

    def play_sound(self, sound_key: str) -> None:
        if not self._settings_manager.sound_enabled:
            return
        sfx = self._sfx.get(sound_key)
        if sfx:
            sfx.play()

    def update_all_volumes(self):
        master_factor = (
            0.0 if not self._settings_manager._master_enabled else self._master_volume
        )
        for sound_name, sfx in self._sfx.items():
            base_volume = self._base_volumes[sound_name]

            if sound_name == "Background_Music":
                music_factor = (
                    0.0
                    if not self._settings_manager._music_enabled
                    else self._music_volume
                )
                sfx.volume = base_volume * master_factor * music_factor

            else:
                sfx_factor = (
                    0.0 if not self._settings_manager._sfx_enabled else self._sfx_volume
                )
                sfx.volume = base_volume * master_factor * sfx_factor

    @Slot(float)
    def update_master_volume(self, volume: float) -> None:
        self._master_volume = volume
        self._settings_manager.set_master_volume(volume)
        self.update_all_volumes()

    @Slot(float)
    def update_music_volume(self, volume: float) -> None:
        self._music_volume = volume
        self.update_all_volumes()

    @Slot(float)
    def update_sfx_volume(self, volume: float) -> None:
        self._sfx_volume = volume
        self.update_all_volumes()

    @Slot()  # Game paused
    def stop_all_sounds(self) -> None:
        for sfx in self._sfx.values():
            if sfx.playing:
                sfx.stop()

    def handle_collision_sfx(self, sound_key: str, impulse_mag: float) -> None:
        if not self._settings_manager.sound_enabled:
            return

        # 50ms cosldown between sfx (for multiple collisions at once)
        current_time = time.time()
        last_played = self._last_played_times.get(sound_key, 0.0)
        if current_time - last_played < 0.05:
            return
            
        # ignore micro-collisions 
        if impulse_mag < 0.01:
            return

        # scale volume based on force of impact
        max_impulse = 1.5 
        intensity = min(impulse_mag / max_impulse, 1.0)

        # soft hits very quiet, strong hits very loud
        volume_scale = intensity ** 0.5 

        sfx = self._sfx.get(sound_key)
        if sfx:
            master_factor = 0.0 if not self._settings_manager._master_enabled else self._master_volume
            sfx_factor = 0.0 if not self._settings_manager._sfx_enabled else self._sfx_volume
            base_volume = self._base_volumes[sound_key]
            
            sfx.volume = base_volume * master_factor * sfx_factor * volume_scale
            sfx.play()
            self._last_played_times[sound_key] = current_time

    @Slot(bool)
    def toggle_master_mute(self, muted: bool):
        self._settings_manager._master_enabled = muted
        self.update_all_volumes()

    @Slot(bool)
    def toggle_music_mute(self, muted: bool):
        self._settings_manager._music_enabled = not muted
        self.update_all_volumes()

    @Slot(bool)
    def toggle_sfx_mute(self, muted: bool):
        self._settings_manager._sfx_enabled = not muted
        self.update_all_volumes()
