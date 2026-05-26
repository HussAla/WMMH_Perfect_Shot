from __future__ import annotations

import json

import numpy as np
from PySide6.QtCore import QDateTime, Slot
from shibokensupport import feature  # type: ignore[import-not-found]

feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

from engine.collisions import Collision
from engine.game_rules import GameState, RuleSet
from engine.managers.settings_manager import SettingsManager
from engine.managers.sound_manager import SoundManager
from engine.physics_objects import Ball, Cue
from engine.player_profile import Profile, ProfileManager
from engine.pool_table import Table
from widgets.objects.ball import BALL_START_POSITIONS, BallColor, QBall
from widgets.objects.game_overlay import QGame


class GameExistsError(Exception):
    def __init__(self, name: str):
        self.name = name
        super().__init__(f"Une partie avec le nom {name} existe déjà")


class GameNotFoundError(Exception):
    def __init__(self, name: str):
        self.name = name
        super().__init__(f"Aucune partie avec le nom {name} n'a été trouvée")


class SaveManager:
    def __init__(self) -> None:
        self._saved_games: dict[str, Game] = {}

    @property
    def saved_games(self) -> dict[str, Game]:
        return self._saved_games

    @saved_games.setter
    def saved_games(self, saved_games: dict[str, Game]) -> None:
        self._saved_games = saved_games

    def load_games(self) -> None:
        try:
            with open("dev/app/engine/saved_games.json", "r") as file:
                data = json.load(file)
                self._saved_games = {name: Game.from_dict(data[name]) for name in data}
        except FileNotFoundError:
            self._saved_games = {}

    def save_game(self, name: str, game: Game) -> None:
        if name in self.saved_games:
            raise GameExistsError(name)
        self._saved_games[name] = game

    def save_games(self) -> None:
        with open("dev/app/engine/saved_games.json", "w") as write_file:
            json.dump(
                {name: game.to_dict() for name, game in self.saved_games.items()},
                write_file,
            )

    def get_game(self, name: str) -> Game:
        if name not in self.saved_games:
            raise GameNotFoundError(name)
        return self.saved_games[name]

    def delete_game(self, name: str) -> None:
        del self.saved_games[name]


class Game:
    def __init__(
        self,
        profile_manager: ProfileManager,
        save_manager: SaveManager,
        rule_set: RuleSet,
        table: Table,
        game_overlay: QGame,
        settings_manager: SettingsManager,
        sound_manager: SoundManager,
    ) -> None:
        self._players: list[Profile] = (
            profile_manager.profiles
        )  # protected to avoid name mangling with the class method
        self._current_turn: int = 0
        self._table: Table = table
        self._cue: Cue = game_overlay.cue.cue_object  # pyright: ignore
        self._is_finished: bool = False
        self._elapsed_game_time: int = (
            0  # in ms (time elapsed since the start of the game)
        )
        self._turn_time_limit: float = 0.0  # max time to pass per turn, in seconds
        self._elapsed_turn_time: float = (
            0.0  # time elapsed since start of turn, in seconds
        )
        self.__start_time: int | None = None
        self._is_paused: bool = False
        self._profiles_manager: ProfileManager = profile_manager
        self._save_manager: SaveManager = save_manager
        self._bet: int = 0  # default minimum bet value? (ex.: 100?) or percentage? (see player_profile)
        self._all_collisions: list[Collision] = []
        self._is_simulating: bool = False
        self._collisions_this_turn: list[Collision] = []
        self._balls_pocketed_before_strike: list[Ball] = []
        self._settings_manager: SettingsManager = settings_manager
        self._sound_manager: SoundManager = sound_manager
        self._qgame: QGame = game_overlay
        self._rule_set: RuleSet = rule_set
        self._sound_manager.play_sound("Background_Music")
        if hasattr(self._qgame, "trajectory"):
            self._qgame.trajectory.game = self

    @Slot()
    def set_start_time(self, start_time: int):
        self.__start_time = start_time

    @property
    def players(self):
        return self._players

    @property
    def table(self):
        return self._table

    @property
    def cue(self):
        return self._cue

    @property
    def current_turn(self):
        return self._current_turn

    @property
    def is_finished(self):
        return self._is_finished

    @property
    def elapsed_game_time(self):
        return self._elapsed_game_time

    def link_qballs(self, qballs: list[QBall]) -> None:
        self._qballs = qballs

    def reset_cue_ball(self) -> None:
        cue_qball = next(
            q for q in self._qballs if q.ball_style.ball_color == BallColor.EMPTY
        )
        if cue_qball:
            phy_ball = cue_qball._ball

            phy_ball.is_pocketed = False
            phy_ball._is_moving = False
            phy_ball.is_draggable = True

            phy_ball.velocity = np.zeros(2)
            phy_ball.angular_velocity = np.zeros(3)
            start_pos_3D = BALL_START_POSITIONS["white"]
            phy_ball.position = np.array([start_pos_3D.x(), start_pos_3D.z()])

    def start(self) -> None:  # break stage
        self._elapsed_game_time = 0
        # self._bet = self._rule_set.place_bet(amount) IN UI??
        # reset all positions (balls in triangle and cue ball behind service line (percentage position (same as for table polygon))),
        # set players, table, etc.

    def pause(self) -> None:
        self._is_paused = True
        self._sound_manager.stop_all_sounds()

    def resume(self) -> None:
        self._is_paused = False

    def save(self, name: str) -> None:
        self._save_manager.save_game(name, self)
        self._save_manager.save_games()

    def delete_save(self, name: str):
        self._save_manager.delete_game(name)

    def load(self, name: str) -> None:
        self._save_manager.load_games()
        loaded_game = self._save_manager.get_game(name)

        self._players = loaded_game._players
        self._current_turn = loaded_game._current_turn
        self._table = loaded_game._table
        self._cue = loaded_game._cue
        self._is_finished = loaded_game._is_finished
        self._elapsed_game_time = loaded_game._elapsed_game_time
        self._all_collisions = loaded_game._all_collisions
        self._is_simulating = loaded_game._is_simulating

    def take_shot(
        self, cue_ball: Ball, power: float, angle: float, hit_offset: np.ndarray
    ) -> None:
        # if self._is_simulating:
        #     return

        self._qgame.trajectory.is_visible = False
        self._qgame.trajectory.update()
        self._qgame.cue.visible = False

        self._collisions_this_turn.clear()
        self._balls_pocketed_this_turn = [b for b in self.table._balls if b.is_pocketed]
        self._cue.power = power
        self._cue.orientation = np.array([np.cos(angle), np.sin(angle)])
        self._cue.hit_offset = (
            hit_offset if self._settings_manager._spin_enabled else np.zeros(2)
        )

        self._cue.strike(self._sound_manager, cue_ball)
        self._is_simulating = True

    @property
    def sound_manager(self) -> SoundManager:
        return self._sound_manager

    def update(self, dt_seconds: float) -> None:
        # dt_seconds is in seconds

        if not self._is_simulating:
            return

        new_collisions = self.table.update(dt_seconds)
        if new_collisions:
            self._all_collisions.extend(new_collisions)
            self._collisions_this_turn.extend(new_collisions)

        if self._table.all_balls_stopped():
            self._is_simulating = False
            if self._rule_set.current_state != GameState.GAME_OVER:
                self._qgame.cue.reset_aim()
                self._qgame.cue.visible = True
                self._qgame.trajectory.is_visible = (
                    self._settings_manager._show_trajectory
                )
            #           self._qgame.trajectory.refresh()
            self.process_turn()

        if not self._is_paused:
            self._elapsed_game_time += round(dt_seconds * 1000)
            self._elapsed_turn_time += dt_seconds
            # if self._current_turn_time >= self._turn_time_limit:
            #     self._rule_set # .advance_turn or something similar
            #     self._current_turn_time = 0.0

    def process_turn(self) -> None:
        currently_pocketed = [b for b in self.table._balls if b.is_pocketed]
        physics_balls_pocketed_this_turn = [
            b for b in currently_pocketed if b not in self._balls_pocketed_before_strike
        ]
        qballs_pocketed_this_turn = []
        for phy_ball in physics_balls_pocketed_this_turn:
            for qball in self._qballs:
                if qball._ball == phy_ball:
                    qballs_pocketed_this_turn.append(qball)
                    break

        self._current_turn += 1
        self._elapsed_turn_time = 0

    def end_game(self) -> None:
        self._is_finished = True
        # save_btn.clicked.connect(self.save())

    def get_predicted_trajectories(self) -> dict:
        if not hasattr(self, "_qballs"):
            return {"cue_path": [], "hit_path": [], "contact_frame": -1}

        sim_table: Table = Table.from_dict(
            self._table.to_dict()
        )  # creates a temporary instance of the table to simulate the physics before they happen
        sim_table._sound_manager = (
            None  # mute the sim to avoid unwanted collision sounds
        )

        for ball in sim_table.balls:
            ball.MU_ROLLING = 0.0
            ball.MU_SLIDING = 0.0

        try:
            white_qb = next(
                qb for qb in self._qballs if qb.ball_style.ball_color == BallColor.EMPTY
            )
            white_pos = white_qb.ball_object.position
            sim_cue_ball = next(
                b for b in sim_table.balls if np.allclose(b.position, white_pos)
            )
        except StopIteration:
            return {"cue_path": [], "hit_path": [], "contact_frame": -1}

        sim_cue_ball.apply_spin(
            self._cue.hit_offset, self._cue.orientation, self._cue.power * Ball.MASS
        )

        power = self._cue.power
        self._cue.power = max(
            power, 0.2
        )  # at least 20% power so the shot is strong enough to see the path
        self._cue.strike(None, sim_cue_ball)
        self._cue.power = power

        # track the position of each ball each frame to draw the paths
        cue_path: list[np.ndarray] = [np.copy(sim_cue_ball.position)]
        hit_ball: Ball | None = None
        hit_path: list[np.ndarray] = []
        contact_frame = -1

        for _ in range(30):  # only one second of simulation at 60 fps
            collisions = sim_table.update(0.032)
            cue_path.append(np.copy(sim_cue_ball.position))

            # detect the first ball_ball collision with the cue ball
            if hit_ball is None:
                for c in collisions:
                    if isinstance(c._other_object, Ball):
                        if c._ball is sim_cue_ball:
                            hit_ball = c._other_object
                        elif c._other_object is sim_cue_ball:
                            hit_ball = c._ball

                        if hit_ball is not None:
                            contact_frame = len(cue_path) - 1
                            hit_path.append(np.copy(hit_ball.position))
                            break
            elif not hit_ball.is_pocketed:
                hit_path.append(np.copy(hit_ball.position))

            cue_done = not sim_cue_ball.is_moving or sim_cue_ball.is_pocketed
            hit_done = (
                hit_ball is None or not hit_ball.is_moving or hit_ball.is_pocketed
            )
            if cue_done and hit_done:
                break

        return {
            "cue_path": cue_path,
            "hit_path": hit_path,
            "contact_frame": contact_frame,
        }

    def get_heatmap_data(self) -> list:
        return [c.to_dict() for c in self._all_collisions]

    def to_dict(self) -> dict:
        # if the game is finished we simply do not save it.
        game_dict = {
            "players": [p.to_dict() for p in self.players],
            "table": self.table.to_dict(),
            "current_turn": self.current_turn,
            "all_collisions": self.get_heatmap_data(),
            "time_of_save": QDateTime.current_secs_since_epoch(),
            "elapsed_game_time": self.elapsed_game_time,
            "is_simulating": self._is_simulating,
            "is_paused": self._is_paused,
            "elapsed_turn_time": self._elapsed_turn_time,
            "turn_time_limit": self._turn_time_limit,
            "start_time": self.__start_time,
            "bet": self._bet,
            "cue": self._cue.to_dict(),
            "is_finished": self._is_finished,
        }
        return game_dict

    @classmethod
    def from_dict(cls, data: dict) -> Game:
        new_game = cls.__new__(cls)
        new_game._players = [Profile.from_dict(p) for p in data["players"]]
        new_game._table = Table.from_dict(data["table"])
        new_game._current_turn = data["current_turn"]
        new_game._all_collisions = [
            Collision.from_dict(c) for c in data["all_collisions"]
        ]
        new_game._is_finished = data.get("is_finished", False)
        elapsed_game_time = data["elapsed_game_time"]
        if isinstance(elapsed_game_time, float) and not elapsed_game_time.is_integer():
            elapsed_game_time = round(elapsed_game_time * 1000)
        new_game._elapsed_game_time = int(elapsed_game_time)
        new_game._is_simulating = data["is_simulating"]
        new_game._cue = Cue.from_dict(data["cue"])
        new_game._is_paused = data["is_paused"]
        new_game._elapsed_turn_time = float(data.get("elapsed_turn_time", 0.0))
        new_game._turn_time_limit = float(data.get("turn_time_limit", 0.0))
        new_game._bet = data["bet"]

        return new_game
