import numpy as np
from player_profile import Profile, ProfileManager
from table import Table
from pygame.time import Clock
from datetime import datetime
import json


class ShotData: # si juste 1 heatmap des coups entre baton et balle, strike() de Cue crée un objet ShotData
    def __init__(self) -> None:
        self.__force : float = 0
        self.__orientation : np.ndarray = np.zeros(2)
        self.__hit_offset : np.ndarray = np.zeros(2)

    @property
    def force(self):
        return self.__force
    
    @property
    def orientation(self):
        return self.__orientation
    
    @property
    def hit_offset(self):
        return self.__hit_offset
    
    def to_dict(self) -> dict:
        table_dict = {
            "force" : self.force,
            "orientation" : self.orientation,
            "hit_offset" : self.hit_offset
        }
        return table_dict
    
    @classmethod
    def from_dict(cls, data : dict) -> Table:
        new_shot_data = ShotData()
        new_shot_data.__force = data["force"]
        new_shot_data.__orientation = data["orientation"]
        new_shot_data.__hit_offset = data["hit_offset"]

        return new_shot_data
    

class Game:
    def __init__(self) -> None:
        self._players : list[Profile] = ProfileManager().profiles # protected to avoid name namngling with the class method
        self._table : Table = Table()
        self._current_turn : int = 0
        self._shots_history : list[ShotData] = []
        self._is_finished : bool = False
        self._game_time : Clock = Clock()

    @property
    def players(self):
        return self._players
    
    @property
    def table(self):
        return self._table
    
    @property
    def current_turn(self):
        return self._current_turn
    
    @property
    def shots_history(self):
        return self._shots_history
    
    @property
    def is_finished(self):
        return self._is_finished
    
    @property
    def game_time(self):
        return self._game_time
    
    def start(self) -> None:
        pass

    def update(self, dt) -> None:
        pass

    def process_turn(self) -> None:
        # règles du jeu (?) - handle tous les cas possibles ?
        pass

    def end_game(self) -> None:
        pass

    def to_dict(self) -> dict:
        game_dict = {
            "players" : [p.to_dict() for p in self.players],
            "table" : self.table.to_dict(),
            "current_turn" : self.current_turn,
            "shots_history" : [s.to_dict() for s in self.shots_history],
            "is_finished" : self.is_finished, # if finished, do we still save or remove from saved?
            "time_of_save" : datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        }
        return game_dict

    @classmethod
    def from_dict(cls, data : dict) -> Game:
        new_game = cls()
        new_game._players = data["players"]
        new_game._table = data["table"]
        new_game._current_turn = data["current_turn"]
        new_game._shots_history = data["shots_history"]
        new_game._is_finished = data["is_finished"]

        return new_game
    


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
        self._saved_games : dict[str, Game] = {}

    @property
    def saved_games(self):
        return self._saved_games

    def load_games(self) -> None:
        with open("saved_games.json", "r") as file:
            data = json.load(file)
            self._saved_games = {name : Game.from_dict(data[name]) for name in data}

    def save_game(self, name : str, game : Game) -> None:
        if name in self.saved_games:
            raise GameExistsError(name)
        self._saved_games[name] = game

    def save_games(self) -> None:
        with open("saved_games.json", "w") as write_file:
            json.dump(self.saved_games, write_file)

    def get_game(self, name : str) -> Game:
        if name not in self.saved_games:
            raise GameNotFoundError(name)
        return self.saved_games[name]