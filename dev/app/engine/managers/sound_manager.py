import os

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
        if sfx and sfx.status == QSoundEffect.Status.Ready:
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

    def handle_collision_sfx(self, sound_key: str, impulse_mag) -> None:
        if not self._settings_manager.sound_enabled:
            return

        max_impulse = 5.0  # TODO : Change based on max impulse from physics model
        volume = min(impulse_mag / max_impulse, 1.0)
        master_volume = self._master_volume

        sfx = self._sfx.get(sound_key)
        if sfx and sfx.status == QSoundEffect.Status.Ready:
            sfx.volume = volume * master_volume
            sfx.play()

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
