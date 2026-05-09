import numpy as np
from configparser import ConfigParser

from engine.paths import SETTINGS_FILE
from PySide6.QtCore import Slot


class SettingsManager:
    def __init__(self) -> None:
        self._master_enabled : bool = True
        self._music_enabled : bool = True
        self._sfx_enabled : bool = True
        self._master_volume : float =  1.0
        self._music_volume : float =  0.8
        self._sfx_volume : float =  0.8

        self._show_trajectory: bool = True
        self._mouse_sensitivity: float = 1.0
        self._tablet_dead_zone: float = 1.0
        self._tablet_sensitivity: float = 1.0

        self._config: ConfigParser = ConfigParser()
        self.load_all()


    @property
    def sound_enabled(self) -> bool:
        return self._sound_enabled
    
    @property
    def music_volume(self) -> float:
        return self._music_volume
    
    @property
    def sfx_volume(self) -> float:
        return self._sfx_volume

    @Slot(bool)
    def set_sound_enabled(self, boolean: bool) -> None:
        self._sound_enabled = boolean
        self.save("sound_enabled", self._sound_enabled)

    @Slot(bool)
    def set_show_trajectory(self, boolean: bool) -> None:
        self._show_trajectory = boolean
        self.save("show_trajectory", self._show_trajectory)

    @Slot(float)
    def set_mouse_sensitivity(self, value: float) -> None:
        self._mouse_sensitivity = value
        self.save("mouse_sensitivity", self._mouse_sensitivity)

    @Slot(float)
    def set_tablet_sensitivity(self, value: float) -> None:
        self._tablet_sensitivity = value
        self.save("tablet_sensitivity", self._tablet_sensitivity)

    @Slot(float)
    def set_tablet_dead_zone(self, value: float) -> None:
        self._tablet_dead_zone = value
        self.save("tablet_dead_zone", self._tablet_dead_zone)

    @Slot(float)
    def set_master_volume(self, value : float) -> None:
        self._master_volume = np.clip(value, 0.0, 1.0)
        self.save("master_volume", self._master_volume)

    def set_music_volume(self, value : float) -> None:
        self._music_volume = np.clip(value, 0.0, 1.0)
        self.save("music_volume", self._master_volume)

    def set_sfx_volume(self, value : float) -> None:
        self._sfx_volume = np.clip(value, 0.0, 1.0)
        self.save("sfx_volume", self._master_volume)

    def save(self, key: str, value: bool | float) -> None:
        self._read_config()
        self._config["Settings"][key] = str(value)

        SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with SETTINGS_FILE.open("w", encoding="utf-8") as file:
            self._config.write(file)

    def load_all(self) -> None:
        self._read_config()
        self._sound_enabled = self._config.getboolean(
            "Settings", "sound_enabled", fallback=True
        )
        self._show_trajectory = self._config.getboolean(
            "Settings", "show_trajectory", fallback=True
        )
        self._mouse_sensitivity = self._config.getfloat(
            "Settings", "mouse_sensitivity", fallback=self._legacy_sensitivity()
        )
        self._tablet_dead_zone = self._config.getfloat(
            "Settings", "tablet_dead_zone", fallback=1.0
        )
        self._master_volume = self._config.getfloat(
            "Settings", "master_volume", fallback=1.0
        )
        self._master_volume = self._config.getfloat(
            "Settings", "music_volume", fallback=0.8
        )
        self._master_volume = self._config.getfloat(
            "Settings", "sfx_volume", fallback=0.8
        )

    def _read_config(self) -> None:
        self._config.read(SETTINGS_FILE, encoding="utf-8")
        if "Settings" not in self._config:
            self._config["Settings"] = {}

    def _legacy_sensitivity(self) -> float:
        return self._config.getfloat("Settings", "mouse_sensitvity", fallback=1.0)
