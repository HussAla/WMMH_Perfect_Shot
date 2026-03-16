from enum import IntEnum
from configparser import ConfigParser

class Realism(IntEnum):
    REALISTIC = 0
    FAST = 1


class SettingsManager:
    def __init__(self) -> None:
        self.__sound_enabled : bool = True
        self.__show_trajectory : bool = True
        self.__dark_mode : bool = True
        self.__realism : Realism = Realism.REALISTIC
        self.__config : ConfigParser = ConfigParser()

    @property
    def sound_enabled(self):
        return self.__sound_enabled
    
    @property
    def show_trajectory(self):
        return self.__show_trajectory
    
    @property
    def dark_mode(self):
        return self.__dark_mode
    
    @property
    def realism(self):
        return self.__realism

    def save(self) -> None:
        self.__config["Settings"] = {
            "sound_enabled" : str(self.__sound_enabled),
            "show_trajectory" : str(self.__show_trajectory),
            "dark_mode" : str(self.__dark_mode),
            "realism" : str(self.__realism.value)
        }

        with open("game_settings.ini", "w") as file:
            self.__config.write(file)


    def load(self) -> None:
        self.__config.read("game_settings.ini")
        self.__sound_enabled = self.__config.getboolean("Settings", "sound_enabled")
        self.__show_trajectory = self.__config.getboolean("Settings", "show_trajectory")
        self.__dark_mode = self.__config.getboolean("Settings", "dark_mode")
        self.__realism = Realism(self.__config.getint("Settings", "realism"))