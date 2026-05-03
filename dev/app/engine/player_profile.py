import json


from PySide6.QtCore import QDateTime
from shibokensupport import feature  # type: ignore[import-not-found]

feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

from widgets.objects.ball import QBall

class Profile:
    def __init__(self, name : str) -> None:
        self._name : str = name
        self._money : int = 1500
        self._creation_time : str = QDateTime.current_date_time().to_string("dd-MM-yyyy HH:mm:ss")
        self._games_lost : int = 0
        self._games_won : int = 0
        self._games_played : int = 0
        self._assigned_ball : list[QBall] = []

    @property
    def name(self):
        return self._name

    @property
    def money(self):
        return self._money
    
    @money.setter
    def money(self, amount: int):
        self._money = amount
    
    @property
    def games_played(self):
        return self._games_played

    @property
    def games_won(self):
        return self._games_won
    
    @property
    def assigned_balls(self):
        return self._assigned_ball
    
    @assigned_balls.setter
    def assigned_balls(self, ball_group) -> None:
        self._assigned_ball = ball_group
    
    def increment_games_won(self) -> None:
        self._games_won += 1
        self._games_played += 1

    def increment_games_lost(self) -> None:
        self._games_lost += 1
        self._games_played += 1    
    
    def to_dict(self) -> dict:
        profile_dict = {
            "name": self.name,
            "money": self.money,
            "games_played": self.games_played,
            "games_won": self.games_won,
            "games_lost": self._games_lost,
            "creation_time": self._creation_time,
        }
        return profile_dict

    @classmethod
    def from_dict(cls, data: dict) -> "Profile":
        # this function creates a profile from the data in a dictionnary
        new_profile = cls(data["name"])

        # setting the games data
        new_profile._money = data["money"]
        new_profile._games_played = data["games_played"]
        new_profile._games_won = data["games_won"]
        new_profile._games_lost = data["games_lost"]
        new_profile._creation_time = data["creation_time"]

        return new_profile


class ProfileNotFoundError(Exception):
    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"Aucun profil avec le nom {name} n'a été trouvé")


class ProfileExistsError(Exception):
    def __init__(self, name) -> None:
        self.name = name
        super().__init__(f"Un profil avec le nom {name} existe déjà")


class ProfileManager:
    # TODO: implement current playing users : player1 and player2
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

    # charge les données du json et peuple self.__profiles de ces données
    def load_profiles(self) -> None:
        try:
            with open("dev/app/engine/profiles.json", "r") as file:
                data = json.load(file)
                self._profiles = [Profile.from_dict(p) for p in data]
        except FileNotFoundError:
            self._profiles = []

    # prends les données de self.__profiles et les mets dans le json
    def save_profiles(self) -> None:
        with open("dev/app/engine/profiles.json", "w") as write_file:
            json.dump([p.to_dict() for p in self.profiles], write_file)

    # ajoute un objet Profile à self.__profiles
    def add_profile(self, profile: Profile) -> None:
        # Wass: for testing purposes we will overwrite the profiles for now.
        # if any(p.name == profile.name for p in self.profiles):
        #    raise ProfileExistsError(profile.name)
        self.profiles.append(profile)

    # Recherche et retourne un profil à partir de son nom
    def get_profile(self, name: str) -> Profile:
        for p in self.profiles:
            if p.name == name:
                return p
        raise ProfileNotFoundError(name)
