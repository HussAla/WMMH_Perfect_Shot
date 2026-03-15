import numpy as np
from player_profile import Profile, ProfileManager
from table import Table
from pygame.time import Clock


class ShotData: # si juste 1 heatmap des coups entre baton et balle, strike() de Cue crée un objet ShotData
    def __init__(self) -> None:
        self.__force : float = 0
        self.__orientation : np.ndarray = np.zeros
        self.__hit_offset : np.ndarray = np.zeros

    @property
    def force(self):
        return self.__force
    
    @property
    def orientation(self):
        return self.__orientation
    
    @property
    def hit_offset(self):
        return self.__hit_offset
    

class Game:
    def __init__(self) -> None:
        self.__players : list[Profile] = ProfileManager().profiles
        self.__table : Table = Table()
        self.__current_turn : int = 0
        self.__shots_history : list[ShotData] = []
        self.__is_finished : bool = False
        self.__game_time : Clock = Clock()

    @property
    def players(self):
        return self.__players
    
    @property
    def current_turn(self):
        return self.__current_turn
    
    @property
    def is_finished(self):
        return self.__is_finished
    
    def start(self) -> None:
        pass

    def update(self, dt) -> None:
        pass

    def process_turn(self) -> None:
        pass

    def end_game(self) -> None:
        pass




class GameExistsError(Exception):
    def __init__(self, name : str):
        self.name = name
        super().__init__(f"Une partie avec le nom {name} existe déjà")



class GameNotFoundError(Exception):
    def __init__(self, name : str):
        self.name = name
        super().__init__(f"Aucune partie avec le nom {name} n'a été trouvée")




class SaveManager:
    def __init__(self) -> None:
        self.__saved_games : dict[str, Game] = {}

    def save_game(self, game : Game) -> None:
        # if name taken, raise GameExistsError, else save game to dictionnary with name
        pass

    def load_game(self) -> Game:
        # if no game with name found, raise GameNotFoundError, else search for game in dictionnary and return it
        pass



class SettingsManager:
    pass