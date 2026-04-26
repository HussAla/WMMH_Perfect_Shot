from enum import IntEnum
from configparser import ConfigParser
from PySide6.QtCore import Slot


class SettingsManager:
    def __init__(self) -> None:
        self._sound_enabled : bool = True #************TODO***********TODO********************TODO****************TODO**********************
        self._show_trajectory : bool = True #************TODO***********TODO********************TODO****************TODO**********************
        self._mouse_sensitivity : float = 1.0 #************TODO***********TODO********************TODO****************TODO**********************
        self._tablet_dead_zone : float = 1.0 #************TODO***********TODO********************TODO****************TODO**********************
        self._config : ConfigParser = ConfigParser()

        self.load_all()
    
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
    def set_tablet_dead_zone(self, value: float) -> None:
        self._tablet_dead_zone = value
        self.save("tablet_dead_zone", self._tablet_dead_zone)
    

    def save(self, key : str, value : bool | float) -> None:
        self._config.read("dev/app/engine/game_settings.ini")
        self._config["Settings"][key] = str(value)

        with open("game_settings.ini", "w") as file:
            self._config.write(file)


    def load_all(self) -> None:
        self._config.read("dev/app/engine/game_settings.ini")
        self._sound_enabled = self._config.getboolean("Settings", "sound_enabled")
        self._show_trajectory = self._config.getboolean("Settings", "show_trajectory")
        self._mouse_sensitivity = self._config.getfloat("Settings", "sensitivity")
        self._tablet_dead_zone = self._config.getfloat("Settings", "tablet_dead_zone")