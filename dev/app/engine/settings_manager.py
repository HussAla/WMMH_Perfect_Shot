from enum import IntEnum
from configparser import ConfigParser


class Realism(IntEnum):
    REALISTIC = 0
    FAST = 1

class SettingsManager:
    def __init__(self) -> None:
        self._sound_enabled : bool = True
        self._show_trajectory : bool = True
        self._realism : Realism = Realism.REALISTIC
        self._config : ConfigParser = ConfigParser()

    @property
    def sound_enabled(self):
        return self._sound_enabled
    
    @property
    def show_trajectory(self):
        return self._show_trajectory
    
    @property
    def realism(self):
        return self._realism

    def save(self) -> None:
        self._config["Settings"] = {
            "sound_enabled" : str(self._sound_enabled),
            "show_trajectory" : str(self._show_trajectory),
            "realism" : str(self._realism.value)
        }

        with open("game_settings.ini", "w") as file:
            self._config.write(file)


    def load(self) -> None:
        self._config.read("game_settings.ini")
        self._sound_enabled = self._config.getboolean("Settings", "sound_enabled")
        self._show_trajectory = self._config.getboolean("Settings", "show_trajectory")
        self._realism = Realism(self._config.getint("Settings", "realism"))