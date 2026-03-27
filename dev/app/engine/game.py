import json
import jax.numpy as jnp

from PySide6.QtCore import QDateTime, QTimer

from shibokensupport import feature # type: ignore[import-not-found]
feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

from player_profile import Profile, ProfileManager
from table import Table
from collisions import Collision

    
class RuleSet:
    pass

class Game:
    def __init__(self, profile_manager : ProfileManager) -> None:
        self._players : list[Profile] = profile_manager.profiles # protected to avoid name mangling with the class method
        self._table : Table = Table()
        self._current_turn : int = 0
        self._collisions : list[Collision] = []
        self._is_finished : bool = False
        self._game_time : QTimer = QTimer(self)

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
    def collisions(self):
        return self._collisions
    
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
        # règles du jeu (?) - handle tous les cas possibles ? -> Règles définies ds RuleSet et appelées ici (?)
        pass

    def end_game(self) -> None:
        pass

    def to_dict(self) -> dict:
        game_dict = {
            "players" : [p.to_dict() for p in self.players],
            "table" : self.table.to_dict(),
            "current_turn" : self.current_turn,
            "collisions" : [c.to_dict() for c in self.collisions],
            "is_finished" : self.is_finished, # if finished, do we still save or remove from saved?
            "time_of_save" : QDateTime.current_date_time().to_string("dd-MM-yyyy HH:mm:ss")
        }
        return game_dict

    @classmethod
    def from_dict(cls, data : dict) -> Game:
        new_game = cls()
        new_game._players = [Profile.from_dict(p) for p in data["players"]]
        new_game._table = Table.from_dict(data["table"])
        new_game._current_turn = data["current_turn"]
        new_game._collisions = [Collision.from_dict(c) for c in data["collisions"]]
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
            json.dump({name : game.to_dict() for name, game in self.saved_games.items()}, write_file)

    def get_game(self, name : str) -> Game:
        if name not in self.saved_games:
            raise GameNotFoundError(name)
        return self.saved_games[name]