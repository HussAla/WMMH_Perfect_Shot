from enum import IntEnum
from configparser import ConfigParser

class Realism(IntEnum):
    REALISTIC = 0
    FAST = 1

class SettingsManager:
    def __init__(self) -> None:
        self._sound_enabled: bool = True
        self._show_trajectory: bool = True
        self._realism: Realism = Realism.REALISTIC
        self._config: ConfigParser = ConfigParser()

    def load(self) -> None:
        self._config.read("game_settings.ini")
        self._realism = Realism(self._config.getint("Settings", "realism"))