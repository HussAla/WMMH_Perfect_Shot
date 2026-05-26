from __future__ import annotations

import json
from json import JSONDecodeError
from pathlib import Path
from typing import TYPE_CHECKING, Any

from engine.managers.profile_manager import Profile, ProfileManager
from engine.paths import SAVED_GAMES_FILE
from PySide6.QtCore import QDateTime

if TYPE_CHECKING:
    from engine.game import Game


SAVE_FILE = SAVED_GAMES_FILE


class GameExistsError(Exception):
    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"Une partie avec le nom {name} existe deja")


class GameNotFoundError(Exception):
    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"Aucune partie avec le nom {name} n'a ete trouvee")


class PlayerStats:
    def __init__(self, profile: Profile, hits: int = 0, streaks: int = 0) -> None:
        self.__profile = profile
        self.__hits = hits
        self.__streaks = streaks

    @property
    def streaks(self) -> int:
        return self.__streaks

    @streaks.setter
    def streaks(self, value: int) -> None:
        self.__streaks = value

    @property
    def hits(self) -> int:
        return self.__hits

    @hits.setter
    def hits(self, value: int) -> None:
        self.__hits = value

    @property
    def profile(self) -> Profile:
        return self.__profile

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.profile.name,
            "hits": self.hits,
            "streaks": self.streaks,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PlayerStats:
        return cls(
            Profile(str(data["name"])),
            int(data.get("hits", 0)),
            int(data.get("streaks", 0)),
        )


class GameStats:
    def __init__(
        self,
        name: str,
        player_1_stats: PlayerStats,
        player_2_stats: PlayerStats,
        start_time: int | None = None,
        time_of_save: int | None = None,
        elapsed_game_time: int = 0,
    ) -> None:
        from __feature__ import snake_case, true_property  # pyright: ignore

        self.__name = name
        self.__start_time = start_time or QDateTime.current_secs_since_epoch()
        self.__player_1_stats = player_1_stats
        self.__player_2_stats = player_2_stats
        self.__time_of_save = time_of_save or QDateTime.current_secs_since_epoch()
        self.__elapsed_game_time = elapsed_game_time

    @property
    def name(self) -> str:
        return self.__name

    @property
    def player_1_stats(self) -> PlayerStats:
        return self.__player_1_stats

    @property
    def player_2_stats(self) -> PlayerStats:
        return self.__player_2_stats

    @property
    def time_of_save(self) -> int:
        return self.__time_of_save

    @property
    def start_time(self) -> int:
        return self.__start_time

    @property
    def elapsed_game_time(self) -> int:
        return self.__elapsed_game_time

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "start_time": self.__start_time,
            "player_1_stats": self.player_1_stats.to_dict(),
            "player_2_stats": self.player_2_stats.to_dict(),
            "time_of_save": self.time_of_save,
            "elapsed_game_time": self.elapsed_game_time,
        }

    @classmethod
    def from_profiles(cls, name: str, profile_manager: ProfileManager) -> GameStats:
        return cls(
            name,
            PlayerStats(profile_manager.player_1),
            PlayerStats(profile_manager.player_2),
        )

    @classmethod
    def from_game_data(cls, name: str, data: dict[str, Any]) -> GameStats:
        players = data.get("players", [])
        if len(players) >= 2:
            player_1 = PlayerStats(Profile.from_dict(players[0]))
            player_2 = PlayerStats(Profile.from_dict(players[1]))
        else:
            player_1 = PlayerStats(Profile("Joueur 1"))
            player_2 = PlayerStats(Profile("Joueur 2"))

        return cls(
            name,
            player_1,
            player_2,
            time_of_save=data.get("time_of_save"),
            elapsed_game_time=int(data.get("elapsed_game_time", 0)),
            start_time=data.get("start_time"),
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> GameStats:
        return cls(
            str(data["name"]),
            PlayerStats.from_dict(data["player_1_stats"]),
            PlayerStats.from_dict(data["player_2_stats"]),
            int(data.get("start_time", QDateTime.current_secs_since_epoch())),
            data.get("time_of_save"),
            int(data.get("elapsed_game_time", 0)),
        )


class SaveManager:
    def __init__(self):
        from __feature__ import snake_case, true_property  # pyright: ignore

        self.__save_file = Path("./dev/app/engine/data/saved_games.json")
        self.__saved_games: dict[str, Game] = {}
        self.__raw_games: dict[str, dict[str, Any]] = {}
        self.load_games()

    @property
    def saved_games(self) -> dict[str, Game]:
        return self.__saved_games

    @property
    def games(self) -> list[GameStats]:
        return [
            GameStats.from_game_data(name, game_data)
            for name, game_data in self.__raw_games.items()
        ]

    def load_games(self) -> None:
        self.__raw_games = self.__read_save_file()

        from engine.game import Game

        self.__saved_games = {
            name: Game.from_dict(game_data)
            for name, game_data in self.__raw_games.items()
        }

    def save_game(self, name: str, game: Game, overwrite: bool = False) -> None:
        if not overwrite and name in self.__raw_games:
            raise GameExistsError(name)

        from engine.game import Game

        game_data = game.to_dict()
        self.__raw_games[name] = game_data
        self.__saved_games[name] = Game.from_dict(game_data)

    def save_games(self) -> None:
        self.__write_save_file(self.__raw_games)

    def get_game(self, name: str) -> Game:
        if name not in self.__saved_games:
            raise GameNotFoundError(name)
        return self.__saved_games[name]

    def delete_game(self, name: str, missing_ok: bool = False) -> None:
        if name not in self.__raw_games:
            if missing_ok:
                return
            raise GameNotFoundError(name)

        self.__raw_games.pop(name, None)
        self.__saved_games.pop(name, None)
        self.__write_save_file(self.__raw_games)

    def __read_save_file(self) -> dict[str, dict[str, Any]]:
        try:
            with self.__save_file.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (FileNotFoundError, JSONDecodeError):
            return {}

        if not isinstance(data, dict):
            return {}

        return {
            str(name): game_data
            for name, game_data in data.items()
            if isinstance(game_data, dict)
        }

    def __write_save_file(self, data: dict[str, dict[str, Any]]) -> None:
        self.__save_file.parent.mkdir(parents=True, exist_ok=True)
        with self.__save_file.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
