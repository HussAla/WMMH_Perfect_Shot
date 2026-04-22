from enum import IntEnum
from configparser import ConfigParser


class SettingsManager:
    def __init__(self) -> None:
        self._sound_enabled : bool = True #************TODO***********TODO********************TODO****************TODO**********************
        self._show_trajectory : bool = True #************TODO***********TODO********************TODO****************TODO**********************
        self._sensitivity : float = 1 #************TODO***********TODO********************TODO****************TODO**********************
        self._tablet_dead_zone : float = 1 #************TODO***********TODO********************TODO****************TODO**********************
        self._config : ConfigParser = ConfigParser()

    @property
    def sound_enabled(self):
        return self._sound_enabled
    
    @property
    def show_trajectory(self):
        return self._show_trajectory
    

    def save(self) -> None:
        self._config["Settings"] = {
            "sound_enabled" : str(self._sound_enabled),
            "show_trajectory" : str(self._show_trajectory),
            "sensitivity" : str(self._sensitivity),
            "tablet_dead_zone" : str(self._tablet_dead_zone)
        }

        with open("game_settings.ini", "w") as file:
            
            self._config.write(file)


    def load(self) -> None:
        self._config.read("game_settings.ini")
        self._sound_enabled = self._config.getboolean("Settings", "sound_enabled")
        self._show_trajectory = self._config.getboolean("Settings", "show_trajectory")
        self._sensitivity = self._config.getfloat("Settings", "sensitivity")
        self._tablet_dead_zone = self._config.getfloat("Settings", "tablet_dead_zone")