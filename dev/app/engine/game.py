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
from engine.pool_table import Pocket, Table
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
    def set_start_time(self, start_time: int | None):
        self.__start_time = start_time

    @property
    def start_time(self) -> int | None:
        return self.__start_time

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
                self._qgame.trajectory.refresh()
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

    def get_predicted_trajectories(self, max_path_frames: int = 15) -> dict:
        empty = {
            "pre_path": [],
            "ghost_pos": None,
            "post_cue_path": [],
            "post_hit_path": [],
            "hit_color": None,
            "hit_ball": None,
            "contact_norm": None,
        }

        if not hasattr(self, "_qballs"):
            return empty

        white_qb = next(
            (qb for qb in self._qballs if qb.ball_style.ball_color == BallColor.EMPTY),
            None,
        )
        if white_qb is None or white_qb.ball_object.is_pocketed:
            return empty

        white_pos = white_qb.ball_object.position.copy()
        aim = self._cue.orientation.copy()
        aim_norm = float(np.linalg.norm(aim))
        if aim_norm < 1e-8:
            return empty
        aim /= aim_norm
        power = max(self._cue.power, 0.25)

        pocket_t = float("inf")
        for pocket in self._table._pockets:
            to_pocket = pocket.pocket_position - white_pos
            t_proj = float(np.dot(to_pocket, aim))
            if t_proj <= 0:
                continue
            d_sq = float(np.dot(to_pocket, to_pocket) - t_proj * t_proj)
            if d_sq >= Pocket.POCKET_RADIUS**2:
                continue
            if t_proj < pocket_t:
                pocket_t = t_proj

        ball_t = float("inf")
        hit_qball = None
        collision_radius = Ball.BALL_RADIUS * 2.0
        for qb in self._qballs:
            if qb is white_qb or qb.ball_object.is_pocketed:
                continue
            to_ball = qb.ball_object.position - white_pos
            t_proj = float(np.dot(to_ball, aim))
            if t_proj <= 0:
                continue
            d_sq = float(np.dot(to_ball, to_ball) - t_proj * t_proj)
            if d_sq >= collision_radius * collision_radius:
                continue
            t = t_proj - np.sqrt(max(0.0, collision_radius * collision_radius - d_sq))
            if 0 < t < ball_t:
                ball_t = t
                hit_qball = qb

        wall_t = float("inf")
        hit_wall = None
        for wall in self._table._wall_segments:
            normal = wall.normal
            direction_dot_normal = float(np.dot(aim, normal))
            if direction_dot_normal >= -1e-10:
                continue
            dist_perp = float(np.dot(white_pos - wall.p1, normal))
            t = (dist_perp - Ball.BALL_RADIUS) / (-direction_dot_normal)
            if t < -0.001 or t >= wall_t:
                continue
            contact = white_pos + t * aim
            if wall.distance_to_wall(contact) > Ball.BALL_RADIUS + 0.001:
                continue
            wall_t = t
            hit_wall = wall

        if pocket_t < ball_t and pocket_t < wall_t:
            ghost_pos = white_pos + aim * pocket_t
            result = dict(empty)
            result["pre_path"] = [white_pos, ghost_pos]
            return result

        if ball_t == float("inf") and wall_t == float("inf"):
            return empty

        result = dict(empty)
        cue_speed = power * Ball.MAX_SHOT_SPEED
        cue_velocity = aim * cue_speed
        cue_angular_velocity = self._launch_angular_velocity(aim, power)

        if ball_t <= wall_t and hit_qball is not None:
            ghost_pos = white_pos + aim * ball_t
            hit_pos = hit_qball.ball_object.position.copy()
            delta = hit_pos - ghost_pos
            delta_len = float(np.linalg.norm(delta))
            collision_normal = delta / delta_len if delta_len > 1e-8 else aim

            result["pre_path"] = [white_pos, ghost_pos]
            result["ghost_pos"] = ghost_pos
            result["contact_norm"] = collision_normal
            result["hit_color"] = hit_qball.ball_style.ball_color
            result["hit_ball"] = hit_qball

            relative_normal_velocity = float(np.dot(cue_velocity, collision_normal))
            if relative_normal_velocity > 0:
                impulse_mag = (
                    (1 + Ball.RESTITUTION_BALL)
                    * relative_normal_velocity
                    / (2 / Ball.MASS)
                )
                impulse = impulse_mag * collision_normal
                cue_velocity_after = cue_velocity - impulse / Ball.MASS
                hit_velocity_after = impulse / Ball.MASS
            else:
                cue_velocity_after = cue_velocity.copy()
                hit_velocity_after = np.zeros(2)

            excluded = [white_qb.ball_object, hit_qball.ball_object]
            result["post_cue_path"] = self._sim_path(
                ghost_pos,
                cue_velocity_after,
                cue_angular_velocity,
                max_path_frames,
                excluded,
            )
            result["post_hit_path"] = self._sim_path(
                hit_pos,
                hit_velocity_after,
                np.zeros(3),
                max_path_frames,
                excluded,
            )
            return result

        if hit_wall is None:
            return result

        ghost_pos = white_pos + aim * wall_t
        result["pre_path"] = [white_pos, ghost_pos]
        result["ghost_pos"] = ghost_pos
        result["contact_norm"] = -hit_wall.normal

        normal = hit_wall.normal
        normal_velocity = float(np.dot(cue_velocity, normal))
        normal_impulse = -(1.0 + Ball.RESTITUTION_WALL) * normal_velocity * Ball.MASS
        tangent = np.array([-normal[1], normal[0]])
        tangent_velocity = (
            np.dot(cue_velocity, tangent) + cue_angular_velocity[2] * Ball.BALL_RADIUS
        )
        wall_friction = 0.15
        tangent_impulse_max = -tangent_velocity * (Ball.MASS * 2.0 / 7.0)
        tangent_impulse = np.clip(
            tangent_impulse_max,
            -wall_friction * normal_impulse,
            wall_friction * normal_impulse,
        )
        impulse = normal_impulse * normal + tangent_impulse * tangent
        velocity_after = cue_velocity + impulse / Ball.MASS

        result["post_cue_path"] = self._sim_path(
            ghost_pos,
            velocity_after,
            cue_angular_velocity,
            max_path_frames,
            [white_qb.ball_object],
        )
        return result

    def _launch_angular_velocity(self, aim: np.ndarray, power: float) -> np.ndarray:
        angular_velocity = np.zeros(3)
        impulse = power * Ball.MASS
        offset_x = self._cue.hit_offset[0] * Ball.BALL_RADIUS * 3.0
        offset_y = self._cue.hit_offset[1] * Ball.BALL_RADIUS * 3.0
        angular_velocity[2] = (-offset_x * impulse * 0.1) / Ball.INERTIA
        roll_axis = np.array([-aim[1], aim[0]])
        roll_velocity = (offset_y * impulse * 0.1) / Ball.INERTIA
        angular_velocity[0] = roll_velocity * roll_axis[0]
        angular_velocity[1] = roll_velocity * roll_axis[1]
        return angular_velocity

    def _sim_path(
        self,
        start_pos: np.ndarray,
        start_vel: np.ndarray,
        start_ang: np.ndarray,
        n_steps: int = 15,
        exclude_balls: list[Ball] | None = None,
    ) -> list[np.ndarray]:
        if exclude_balls is None:
            exclude_balls = []

        sim = Ball(start_pos.copy())
        sim.velocity = start_vel.copy()
        sim.angular_velocity = start_ang.copy()
        sim.is_moving = True

        dt = 0.015
        path = [start_pos.copy()]

        for _ in range(n_steps):
            if float(np.linalg.norm(sim.velocity)) < Ball.LIMIT:
                break

            for pocket in self._table._pockets:
                if np.linalg.norm(pocket.pocket_position - sim.position) <= Pocket.POCKET_RADIUS:
                    path.append(sim.position.copy())
                    return path

            for ball in self._table.balls:
                if ball in exclude_balls or ball.is_pocketed:
                    continue
                if np.linalg.norm(sim.position - ball.position) <= Ball.BALL_RADIUS * 2.0:
                    path.append(sim.position.copy())
                    return path

            next_toi = dt
            hit_wall = None
            for wall in self._table._wall_segments:
                toi = Collision.find_toi_ball_wall(sim, wall)
                if 0 <= toi < next_toi:
                    next_toi = toi
                    hit_wall = wall

            sim.apply_friction(next_toi)
            if hit_wall is not None:
                path.append(sim.position.copy())
                Collision(None, sim, hit_wall).handle_ball_wall()

                for pocket in self._table._pockets:
                    if (
                        np.linalg.norm(pocket.pocket_position - sim.position)
                        <= Pocket.POCKET_RADIUS
                    ):
                        path.append(sim.position.copy())
                        return path

                remaining_dt = dt - next_toi
                if remaining_dt > 0:
                    sim.apply_friction(remaining_dt)

            path.append(sim.position.copy())

        return path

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
            Collision.from_dict(c) for c in data.get("all_collisions", [])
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
        new_game.__start_time = data.get("start_time")
        new_game._bet = data["bet"]

        return new_game
