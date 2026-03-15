import json
from time import time

class Profile:
    def __init__(self, name : str) -> None:
        self.__name : str = name
        self.__money : float = 0
        self.__creation_time : float = time()
        self.__games_played : int = 0
        self.__games_won : int = 0

    @property
    def name(self):
        return self.__name
    
    @property
    def money(self):
        return self.__money
    
    @property
    def games_played(self):
        return self.__games_played
    
    @property
    def games_won(self):
        return self.__games_won
    
    @money.setter
    def money(self, value : float) -> None:
        self.__money = value
    
    @games_played.setter
    def games_played(self, value: int) -> None:
        self.__games_played = value
    
    @games_won.setter
    def games_won(self, value: int) -> None:
        self.__games_won = value
    
    def increment_games_won(self) -> None:
        self.__games_won += 1
        self.__games_played += 1

    def increment_games_lost(self) -> None:
        self.__games_played += 1

    def increment_games_played(self) -> None:
        self.__games_played += 1
    
    def to_dict(self) -> dict[str, float, int, int, time]:
        profile_dict: dict = {
            "name": self.name,
            "money": self.money,
            "games_played": self.games_played,
            "game_won": self.games_won,
            "creation_time": self.__creation_time
        }
        return profile_dict
    
    def from_dict(dict) -> Profile:
        # this function creates a profile from the data in a dictionnary
        new_profile = Profile(dict["name"])
        new_profile.money = dict["money"]

        # setting the games data
        new_profile.games_played = dict["games_played"]
        new_profile.games_won = dict["games_won"]
        new_profile.__creation_time = Profile(dict["creation_time"])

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
        with open("profiles.json", mode="r") as file:
            data = json.load(file)
            self.profiles.extend(data)
    
    # prends les données de self.__profiles et les mets dans le json
    def save_profiles(self) -> None:
        with open("profiles.json", mode="w", encoding="utf-8") as write_file:
            json.dump(self.profiles, write_file)

    # ajoute un objet Profile à self.__profiles
    def add_profile(self, profile : Profile) -> None:
        for p in self.profiles:
            if p["name"] == profile["name"]:
                raise ProfileExistsError(profile["name"])
            self.profiles.append(profile)

    # Recherche et retourne un profil à partir de son nom
    def get_profile(self, name : str) -> Profile:
        for p in self.profiles:
            if p["name"] == name:
                return p
            else:
                raise ProfileNotFoundError(name)

    # Retourne la liste de tous les profils
    def get_all_profiles(self) -> list[Profile]:
        return self.profiles