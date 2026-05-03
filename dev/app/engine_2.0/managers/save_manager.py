import json
from typing import Any

from PySide6.QtCore import QDateTime

from engine.player_profile import Profile, ProfileManager
from widgets.objects.ball import QBallHandler



class PlayerStats:

    def __init__(self, profile: Profile) -> None:
        
        self.__profile = profile
        self.__hit = 0
        self.__streaks = 0

    @property
    def streaks(self) -> int:
        return self.__streaks
    
    @property
    def hits(self) -> int:
        return self.__hit

    @property
    def profile(self) -> Profile:
        return self.__profile
 
    @streaks.setter
    def streaks(self, value: int):
        self.__streaks = value
    
    @hits.setter
    def hits(self,value: int) :
        self.__hit = value

    def to_dict(self):
        return {
            "name": self.profile.name,
            "hits": self.hits,
            "streaks": self.streaks

        }

    @classmethod
    def from_dict(cls, name: str):
        # loads player's stats from his name
        player_stats = cls(Profile(name))
        


class GameStats:
    # must be created at the beginning of each game
    
    def __init__(self, profile_manager: ProfileManager) -> None:

        self.__start_time = QDateTime.current_secs_since_epoch()
        self.__player_1_stats = PlayerStats(profile_manager.player_1)
        self.__player_2_stats = PlayerStats(profile_manager.player_2)
        



class GameCache:
    def __init__(
        self,
        balls_handler: QBallHandler,
        profile_manager: ProfileManager,
        profile_manager: ProfileManager,
    ) -> None:

        self.__profile_manager = profile_manager
        self.__ball_handler = balls_handler



    def to_dict(self):


class SaveManager:
    def __init__(self) -> None:
        pass
