import json
from enum import Enum, auto
from json import JSONDecodeError

from engine.paths import PROFILES_FILE
from PySide6.QtCore import QDateTime
from shibokensupport import feature
from widgets.objects.ball import QBall  # type: ignore[import-not-found]

feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()


class Profile:
    def __init__(self, name: str) -> None:
        self._name: str = name
        self._money: int = 1500
        self._creation_time: str = QDateTime.current_date_time().to_string(
            "dd-MM-yyyy HH:mm:ss"
        )
        self._games_lost: int = 0
        self._games_won: int = 0
        self._games_played: int = 0
        self._pocketed_balls: list[QBall] = []
        self._assigned_balls: list[QBall] = []
        self._has_striped = None

    @property
    def has_striped(self) -> bool | None:
        return self._has_striped

    @has_striped.setter
    def has_striped(self, value: bool):
        self._has_striped = value

    @property
    def pocketed_balls(self) -> list[QBall]:
        return self._pocketed_balls

    @pocketed_balls.setter
    def pocketed_balls(self, value: list[QBall]):
        self._pocketed_balls = value

    @property
    def assigned_balls(self) -> list[QBall]:
        return self._assigned_balls

    @assigned_balls.setter
    def assigned_balls(self, value: list[QBall]):
        self._assigned_balls = value

    def add_pocketed_ball(self, value: QBall):
        if value in self._pocketed_balls:
            return
        self._pocketed_balls.append(value)

    @property
    def name(self):
        return self._name

    @property
    def money(self):
        return self._money

    @property
    def creation_time(self) -> str:
        return self._creation_time

    @property
    def games_played(self):
        return self._games_played

    @property
    def games_won(self):
        return self._games_won

    @property
    def games_lost(self):
        return self._games_lost

    def increment_games_won(self) -> None:
        self._games_won += 1
        self._games_played += 1

    def increment_games_lost(self) -> None:
        self._games_lost += 1
        self._games_played += 1

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "money": self.money,
            "games_played": self.games_played,
            "games_won": self.games_won,
            "games_lost": self.games_lost,
            "creation_time": self._creation_time,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Profile":
        new_profile = cls(data["name"])
        new_profile._money = data["money"]
        new_profile._games_played = data["games_played"]
        new_profile._games_won = data["games_won"]
        new_profile._games_lost = data["games_lost"]
        new_profile._creation_time = data["creation_time"]

        return new_profile


class ProfileNotFoundError(Exception):
    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"Aucun profil avec le nom {name} n'a ete trouve")


class ProfileExistsError(Exception):
    def __init__(self, name) -> None:
        self.name = name
        super().__init__(f"Un profil avec le nom {name} existe deja")


class ProfileManager:
    def __init__(self) -> None:
        self._profiles: list[Profile] = []
        self.load_profiles()

        self.__player_1: Profile = None
        self.__player_2: Profile = None

    @property
    def player_1(self) -> Profile:
        return self.__player_1

    @property
    def player_2(self) -> Profile:
        return self.__player_2

    @player_1.setter
    def player_1(self, value: Profile):
        self.__player_1 = value

    @player_2.setter
    def player_2(self, value: Profile):
        self.__player_2 = value

    @property
    def profiles(self) -> list[Profile]:
        return self._profiles

    @profiles.setter
    def profiles(self, profiles: list[Profile]) -> None:
        self._profiles = profiles

    def load_profiles(self) -> None:
        try:
            with PROFILES_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (FileNotFoundError, JSONDecodeError):
            self._profiles = []
            return

        if isinstance(data, list):
            self._profiles = [Profile.from_dict(p) for p in data]
        else:
            self._profiles = []

    def save_profiles(self) -> None:
        PROFILES_FILE.parent.mkdir(parents=True, exist_ok=True)
        with PROFILES_FILE.open("w", encoding="utf-8") as write_file:
            json.dump([p.to_dict() for p in self.profiles], write_file, indent=2)

    def add_profile(self, profile: Profile) -> None:
        self.profiles = [p for p in self.profiles if p.name != profile.name]
        self.profiles.append(profile)

    def get_profile(self, name: str) -> Profile:
        for p in self.profiles:
            if p.name == name:
                return p
        raise ProfileNotFoundError(name)
