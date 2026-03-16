import json
from datetime import datetime

class Profile:
    def __init__(self, name : str) -> None:
        self._name : str = name
        self._money : float = 0
        self._creation_time : float = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        self._games_played : int = 0
        self._games_won : int = 0

    @property
    def name(self):
        return self._name
    
    @property
    def money(self):
        return self._money
    
    @property
    def games_played(self):
        return self._games_played
    
    @property
    def games_won(self):
        return self._games_won
    
    @classmethod
    def increment_games_won(cls) -> None:
        cls._games_won += 1
        cls._games_played += 1

    @classmethod
    def increment_games_lost(cls) -> None:
        cls._games_played += 1

    @classmethod
    def increment_games_played(cls) -> None:
        cls._games_played += 1
    
    def to_dict(self) -> dict:
        profile_dict = {
            "name": self.name,
            "money": self.money,
            "games_played": self.games_played,
            "game_won": self.games_won,
            "creation_time": self._creation_time
        }
        return profile_dict
    
    @classmethod
    def from_dict(cls, data : dict) -> Profile:
        # this function creates a profile from the data in a dictionnary
        new_profile = cls(data["name"])

        # setting the games data
        new_profile._money = data["money"]
        new_profile._games_played = data["games_played"]
        new_profile._games_won = data["games_won"]
        new_profile._creation_time = data["creation_time"]

        return new_profile

    


class ProfileNotFoundError(Exception):
    def __init__(self, name : str) -> None:
        self.name = name
        super().__init__(f"Aucun profil avec le nom {name} n'a été trouvé")



class ProfileExistsError(Exception):
    def __init__(self, name) -> None:
        self.name = name
        super().__init__(f"Un profil avec le nom {name} existe déjà")



class ProfileManager:
    def __init__(self) -> None:
        self.__profiles : list[Profile] = []

    @property
    def profiles(self) -> None:
        return self.__profiles
    
    # charge les données du json et peuple self.__profiles de ces données
    def load_profiles(self) -> None:
        with open("profiles.json", "r") as file:
            data = json.load(file)
            self.profiles.extend(data)
    
    # prends les données de self.__profiles et les mets dans le json
    def save_profiles(self) -> None:
        with open("profiles.json", "w") as write_file:
            json.dump(self.profiles, write_file)

    # ajoute un objet Profile à self.__profiles
    def add_profile(self, profile : Profile) -> None:
        if profile["name"] in self.profiles:
            raise ProfileExistsError(profile["name"])
        self.profiles.append(profile)

    # Recherche et retourne un profil à partir de son nom
    def get_profile(self, name : str) -> Profile:
        if name not in self.profiles:
            raise ProfileNotFoundError(name)
        return self.profiles[name]