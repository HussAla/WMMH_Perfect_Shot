import json
import numpy as np

from PySide6.QtCore import QDateTime

from shibokensupport import feature # type: ignore[import-not-found]
feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

from player_profile import Profile, ProfileManager
from pool_table import Table
from collisions import Collision
from game_rules import RuleSet
from settings_manager import SettingsManager

    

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
    def saved_games(self) -> dict[str, Game]:
        return self._saved_games

    @saved_games.setter
    def saved_games(self, saved_games : dict[str, Game]) -> None:
        self._saved_games = saved_games

    def load_games(self) -> None:
        try:
            with open("dev/app/engine/saved_games.json", "r") as file:
                data = json.load(file)
                self._saved_games = {name : Game.from_dict(data[name]) for name in data}
        except FileNotFoundError:
            self._saved_games = {}

    def save_game(self, name : str, game : Game) -> None:
        if name in self.saved_games:
            raise GameExistsError(name)
        self._saved_games[name] = game

    def save_games(self) -> None:
        with open("dev/app/engine/saved_games.json", "w") as write_file:
            json.dump({name : game.to_dict() for name, game in self.saved_games.items()}, write_file)

    def get_game(self, name : str) -> Game:
        if name not in self.saved_games:
            raise GameNotFoundError(name)
        return self.saved_games[name]
    
    def delete_game(self, name : str) -> None:
        del self.saved_games[name]
    



class Game:
    def __init__(self, profile_manager : ProfileManager, save_manager : SaveManager, rule_set : RuleSet, settings_manager : SettingsManager) -> None:
        self._players : list[Profile] = profile_manager.profiles # protected to avoid name mangling with the class method
        self._table : Table = Table(settings_manager, rule_set) 
        self._current_turn : int = 0
        self._collisions : list[Collision] = []
        self._is_finished : bool = False
        self._elapsed_game_time : int = 0 # in ms (time elapsed since the start of the game)
        self._turn_time_limit : int = 0 # max time to pass per turn
        self._current_turn_time : int = 0 # time elapsed since start of turn
        self._is_paused : bool = False
        self._profiles_manager : ProfileManager = profile_manager
        self._save_manager : SaveManager = save_manager
        self._bet : float = 0 # default minimum bet value? (ex.: 100?) or percentage? (see player_profile)
        self._rule_set : RuleSet = rule_set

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
    def elapsed_game_time(self):
        return self._elapsed_game_time
    
    def start(self) -> None: # break stage
        self._elapsed_game_time = 0
        # reset all positions (balls in triangle and cue ball behind service line (percentage position (same as for table polygon))),
        # set players, table, etc.

    def pause(self) -> None:
        self._is_paused = True

    def resume(self) -> None:
        self._is_paused = False

    def save(self, name : str) -> None:
        self._save_manager.save_game(name, self)
        self._save_manager.save_games()

    def delete_save(self, name : str):
        self._save_manager.delete_game(name)

    def load(self, name: str) -> None:
        self._save_manager.load_games()
        self._save_manager.get_game(name)

    def update(self, dt) -> None:
        if not self._is_paused:
            self._elapsed_game_time += dt
            self._current_turn_time += dt / 1000
            # if self._current_turn_time >= self._turn_time_limit:
            #     self._rule_set # .advance_turn or something similar
            #     self._current_turn_time = 0.0
            self.table.update(dt)
            new_collisions = self.table.detect_collision()
            for c in new_collisions:
                c._time_of_collision = self.elapsed_game_time
            self.table.handle_impacts(new_collisions)
            self._collisions.extend(new_collisions)
            if self.table.all_balls_stopped():
                self.process_turn()

    def process_turn(self) -> None:
        # RuleSet - rules of the game : fouls, wins, turns, defeats, etc.
        self._current_turn += 1
        self._current_turn_time = 0.0

    def end_game(self) -> None:
        self._is_finished = True
        # save_btn.clicked.connect(self.save()) 


    def to_dict(self) -> dict:
        game_dict = {
            "players" : [p.to_dict() for p in self.players],
            "table" : self.table.to_dict(),
            "current_turn" : self.current_turn,
            "collisions" : [c.to_dict() for c in self.collisions],
            "is_finished" : self.is_finished, # if finished, do we still save or remove from saved?
            "time_of_save" : QDateTime.current_date_time().to_string("dd-MM-yyyy HH:mm:ss"),
            "elapsed_game_time" : self.elapsed_game_time
        }
        return game_dict

    @classmethod
    def from_dict(cls, data : dict) -> Game:
        new_game = cls.__new__(cls)
        new_game._players = [Profile.from_dict(p) for p in data["players"]]
        new_game._table = Table.from_dict(data["table"])
        new_game._current_turn = data["current_turn"]
        new_game._collisions = [Collision.from_dict(c) for c in data["collisions"]]
        new_game._is_finished = data["is_finished"]

        return new_game