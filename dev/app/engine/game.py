from __future__ import annotations

import json

import numpy as np
from PySide6.QtCore import QDateTime
from shibokensupport import feature  # type: ignore[import-not-found]

feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

from engine.collisions import Collision
from engine.game_rules import RuleSet
from engine.managers.settings_manager import SettingsManager
from engine.managers.sound_manager import SoundManager
from engine.physics_objects import Ball, Cue, PhysicsBall, SimBall
from engine.player_profile import Profile, ProfileManager
from engine.pool_table import Table, WallSegment, Pocket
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
        self._players: list[Profile] = (profile_manager.profiles)  # protected to avoid name mangling with the class method
        self._current_turn: int = 0
        self._table: Table = table
        self._cue: Cue = game_overlay.cue.cue_object  # pyright: ignore
        self._is_finished: bool = False
        self._elapsed_game_time: int = 0  # in ms (time elapsed since the start of the game)
        self._turn_time_limit: float = 0.0  # max time to pass per turn, in seconds
        self._elapsed_turn_time: float = 0.0  # time elapsed since start of turn, in seconds
        self._is_paused: bool = False
        self._profiles_manager: ProfileManager = profile_manager
        self._save_manager: SaveManager = save_manager
        self._bet: int = 0  # default minimum bet value? (ex.: 100?) or percentage? (see player_profile)
        self._rule_set: RuleSet = rule_set
        self._all_collisions: list[Collision] = []
        self._is_simulating: bool = False
        self._collisions_this_turn: list[Collision] = []
        self._balls_pocketed_before_strike: list[Ball] = []
        self._settings_manager: SettingsManager = settings_manager
        self._sound_manager: SoundManager = sound_manager
        self._qgame : QGame = game_overlay
        self._sound_manager.play_sound("Background_Music")
        if hasattr(self._qgame, "trajectory"):
            self._qgame.trajectory.game = self
        self._qgame.cue.visible = True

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
            physics_ball = cue_qball._ball

            physics_ball._is_pocketed = False
            physics_ball._is_moving = False
            physics_ball.is_draggable = True

            physics_ball.velocity = np.zeros(2)
            physics_ball.angular_velocity = np.zeros(3)
            start_pos_3D = BALL_START_POSITIONS["white"]
            physics_ball.position = np.array([start_pos_3D.x(), start_pos_3D.z()])

            if hasattr(self, "_qgame"):
                self._qgame.cue.reset_aim()
                self._qgame.trajectory.refresh()
                self._qgame.cue.visible = True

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

        self._qgame.trajectory.visible = False
        self._qgame.trajectory.update()
        self._qgame.cue.visible = False
        self._qgame.cue.visible = False

        self._collisions_this_turn.clear()
        self._balls_pocketed_before_strike = [b for b in self.table._balls if b.is_pocketed]
        self._cue.power = power
        self._cue.orientation = np.array([np.cos(angle), np.sin(angle)])
        self._cue.hit_offset = hit_offset

        self._cue.strike(self._sound_manager, cue_ball)
        self._is_simulating = True

    @property
    def sound_manager(self) -> SoundManager:
        return self._sound_manager

    def update(self, dt_seconds: float) -> None:

        if not self._is_simulating:
            return

        new_collisions = self.table.update(dt_seconds)
        if new_collisions:
            self._all_collisions.extend(new_collisions)
            self._collisions_this_turn.extend(new_collisions)

        if self._table.all_balls_stopped():
            print("MOMOMAAZ")
            self._is_simulating = False
            self.process_turn()
            self._qgame.cue.reset_aim()
            self._qgame.cue.visible = True
            self._qgame.trajectory.visible = True
            self._qgame.trajectory.refresh()

        if not self._is_paused:
            self._elapsed_game_time += round(dt_seconds * 1000)
            self._elapsed_turn_time += dt_seconds
            # if self._current_turn_time >= self._turn_time_limit:
            #     self._rule_set # .advance_turn or something similar
            #     self._current_turn_time = 0.0

        else:
            if not self._is_finished and not self._qgame.cue.visible:
                self._qgame.cue.visible = False
                self._qgame.cue.reset_aim()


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

        self._rule_set.advance_turn(
            self._collisions_this_turn, qballs_pocketed_this_turn
        )
        if self._rule_set.check_scratch(self._collisions_this_turn):
            self.reset_cue_ball()

        self._current_turn += 1
        self._elapsed_turn_time = 0

    def end_game(self) -> None:
        self._is_finished = True
        # save_btn.clicked.connect(self.save())

    def get_predicted_trajectories(self, max_path_frames: int = 15) -> dict:
        EMPTY = {
            "pre_path": [], "ghost_pos": None,
            "post_cue_path": [], "post_hit_path": [],
            "hit_color": None, "contact_norm": None,
        }

        if not hasattr(self, "_qballs"):
            return EMPTY

        white_qb = next((qb for qb in self._qballs if qb.ball_style.ball_color == BallColor.EMPTY), None)
        if white_qb is None or white_qb.ball_object.is_pocketed:
            return EMPTY

        white_pos = white_qb.ball_object.position.copy()
        aim = self._cue.orientation.copy()
        aim_norm = float(np.linalg.norm(aim))
        if aim_norm < 1e-8:
            return EMPTY
        aim /= aim_norm
        power = max(self._cue.power, 0.25)

        # aiming at pocket
        pocket_t = float("inf")
        for pocket in self._table._pockets:
            to_p = pocket.pocket_position - white_pos
            t_proj = float(np.dot(to_p, aim))
            if t_proj <= 0: 
                continue
            d_sq = float(np.dot(to_p, to_p) - t_proj * t_proj)
            if d_sq >= (Pocket.POCKET_RADIUS)**2: 
                continue
            if 0 < t_proj < pocket_t:
                pocket_t = t_proj

        # aiming at ball
        ball_t = float("inf")
        hit_qball = None
        coll_r = PhysicsBall.BALL_RADIUS * 2.0

        for qb in self._qballs:
            if qb is white_qb or qb.ball_object.is_pocketed:
                continue
            to_b = qb.ball_object.position - white_pos
            t_proj = float(np.dot(to_b, aim))
            if t_proj <= 0:
                continue
            d_sq = float(np.dot(to_b, to_b) - t_proj * t_proj)
            if d_sq >= coll_r * coll_r:
                continue
            t = t_proj - np.sqrt(max(0.0, coll_r * coll_r - d_sq))
            if 0 < t < ball_t:
                ball_t = t
                hit_qball = qb

        # aiming at wall
        wall_t = float("inf")
        hit_wall = None
        for wall in self._table._wall_segments:
            n = wall.normal
            d_n = float(np.dot(aim, n))
            if d_n >= -1e-10: # moving away from or parallel to the wall
                continue
            dist_perp = float(np.dot(white_pos - wall.p1, n))
            t = (dist_perp - PhysicsBall.BALL_RADIUS) / (-d_n)
            if t < -0.001 or t >= wall_t:
                continue
            contact = white_pos + t * aim
            # make sure ball actually hits wall segment
            if wall.distance_to_wall(contact) > PhysicsBall.BALL_RADIUS + 0.001:
                continue
            wall_t = t
            hit_wall = wall

        if pocket_t < ball_t and pocket_t < wall_t:
            ghost_pos = white_pos + aim * pocket_t
            return {"pre_path": [white_pos, ghost_pos]}

        if ball_t == float("inf") and wall_t == float("inf"):
            return EMPTY

        result = dict(EMPTY)

        if ball_t <= wall_t and hit_qball is not None:
            ghost_pos = white_pos + aim * ball_t
            hit_pos = hit_qball.ball_object.position.copy()

            delta = hit_pos - ghost_pos
            d_len = float(np.linalg.norm(delta))
            col_n = delta / d_len if d_len > 1e-8 else aim

            result["pre_path"] = [white_pos, ghost_pos]
            result["ghost_pos"] = ghost_pos
            result["contact_norm"] = col_n
            result["hit_color"] = hit_qball.ball_style.ball_color

            cue_speed = power * PhysicsBall.MAX_SHOT_SPEED
            v_cue = aim * cue_speed
            v_rel_n = float(np.dot(v_cue, col_n))
            if v_rel_n > 0:
                e = PhysicsBall.RESTITUTION_BALL
                j = (1 + e) * v_rel_n / (2 / PhysicsBall.MASS)
                imp = j * col_n
                cue_v_after = v_cue - imp / PhysicsBall.MASS
                hit_v_after = imp  / PhysicsBall.MASS
            else:
                cue_v_after = v_cue.copy()
                hit_v_after = np.zeros(2)

            cue_ang = self._launch_angular_velocity(aim, power)
            excluded = [white_qb.ball_object, hit_qball.ball_object]
            result["post_cue_path"] = self._sim_path(ghost_pos, cue_v_after, cue_ang, max_path_frames, excluded)
            result["post_hit_path"] = self._sim_path(hit_pos, hit_v_after, np.zeros(3), max_path_frames, excluded)

        else:
            ghost_pos = white_pos + aim * wall_t
            result["pre_path"] = [white_pos, ghost_pos]
            result["ghost_pos"] = ghost_pos
            result["contact_norm"] = -hit_wall.normal
            
            cue_speed = power * PhysicsBall.MAX_SHOT_SPEED
            v_cue = aim * cue_speed
            cue_ang = self._launch_angular_velocity(aim, power)

            # bounce with wall
            n = hit_wall.normal
            v_n = float(np.dot(v_cue, n))
            e = PhysicsBall.RESTITUTION_WALL
            j_n = -(1.0 + e) * v_n * PhysicsBall.MASS
            t_vec = np.array([-n[1], n[0]]) # tangent along wall
            v_tan = np.dot(v_cue, t_vec) + (cue_ang[2] * PhysicsBall.BALL_RADIUS)
            
            MU_WALL = 0.15
            j_t_max = -v_tan * (PhysicsBall.MASS * 2.0 / 7.0)
            j_t = np.clip(j_t_max, -MU_WALL * j_n, MU_WALL * j_n)
            
            impulse_vec = (j_n * n) + (j_t * t_vec)
            v_after = v_cue + impulse_vec / PhysicsBall.MASS

            result["post_cue_path"] = self._sim_path(ghost_pos, v_after, cue_ang, max_path_frames, [white_qb.ball_object])

        return result

    def _launch_angular_velocity(self, aim: np.ndarray, power: float) -> np.ndarray:
        ang = np.zeros(3)
        imp = power * PhysicsBall.MASS
        # multiply by 3 to visually exagerate the curve
        offset_x = self._cue.hit_offset[0] * PhysicsBall.BALL_RADIUS * 3.0 
        offset_y = self._cue.hit_offset[1] * PhysicsBall.BALL_RADIUS * 3.0
        ang[2] = (-offset_x * imp * 0.1) / PhysicsBall.INERTIA
        roll_ax = np.array([-aim[1], aim[0]])
        dw_roll = (offset_y * imp * 0.1) / PhysicsBall.INERTIA
        ang[0] = dw_roll * roll_ax[0]
        ang[1] = dw_roll * roll_ax[1]
        return ang

    def _sim_path(self, start_pos: np.ndarray, start_vel: np.ndarray, start_ang: np.ndarray, n_steps: int = 15, exclude_balls: list | None = None) -> list[np.ndarray]:
        if exclude_balls is None:
            exclude_balls = []
        sim = SimBall(self._table.balls[0])
        sim.position = start_pos.copy()
        sim.velocity = start_vel.copy()
        sim.angular_velocity = start_ang.copy()
        
        walls = self._table._wall_segments
        dt = 0.015
        path = [start_pos.copy()]

        for _ in range(n_steps):
            if float(np.linalg.norm(sim.velocity)) < PhysicsBall.LIMIT:
                break

            # stop trajectory if ball reaches a pocket
            for pocket in self._table._pockets:
                to_pocket = pocket.pocket_position - sim.position
                if np.linalg.norm(to_pocket) <= Pocket.POCKET_RADIUS:
                    path.append(sim.position.copy())
                    return path
                
            # stop trajectory if ball reaches another ball
            for ball in self._table.balls:
                if ball in exclude_balls or ball.is_pocketed:
                    continue
                # If distance is less than 2*Radius, we hit another ball
                if np.linalg.norm(sim.position - ball.position) <= PhysicsBall.BALL_RADIUS * 2.0:
                    path.append(sim.position.copy())
                    return path

            # find next ball-wall collision
            next_toi = dt
            hit_wall = None
            for wall in walls:
                toi = Collision.find_toi_ball_wall(sim, wall)
                if 0 <= toi < next_toi:
                    next_toi = toi
                    hit_wall = wall

            sim.apply_friction(next_toi)
            
            if hit_wall:
                path.append(sim.position.copy())
                Collision.handle_ball_wall(sim, hit_wall)

                # stop immediately if bounce enters pocket
                for pocket in self._table._pockets:
                    to_pocket = pocket.pocket_position - sim.position
                    if np.linalg.norm(to_pocket) <= Pocket.POCKET_RADIUS:
                        path.append(sim.position.copy())
                        return path

                rem = dt - next_toi
                if rem > 0:
                    sim.apply_friction(rem)

            path.append(sim.position.copy())
            
        return path


    def get_heatmap_data(self) -> list:
        return [c.to_dict() for c in self._all_collisions]

    def to_dict(self) -> dict:
        game_dict = {
            "players": [p.to_dict() for p in self.players],
            "table": self.table.to_dict(),
            "current_turn": self.current_turn,
            "all_collisions": self.get_heatmap_data(),
            "is_finished": self.is_finished, 
            "time_of_save": QDateTime.current_date_time().to_string("dd-MM-yyyy HH:mm:ss"),
            "elapsed_game_time": self.elapsed_game_time,
            "is_simulating": self._is_simulating,
            "is_paused": self._is_paused,
            "elapsed_turn_time": self._elapsed_turn_time,
            "turn_time_limit": self._turn_time_limit,
            "bet": self._bet,
            "cue": self._cue.to_dict(),
        }
        return game_dict

    @classmethod
    def from_dict(cls, data: dict) -> Game:
        new_game = cls.__new__(cls)
        new_game._players = [Profile.from_dict(p) for p in data["players"]]
        new_game._table = Table.from_dict(data["table"])
        new_game._current_turn = data["current_turn"]
        new_game._all_collisions = [Collision.from_dict(c) for c in data["all_collisions"]]
        new_game._is_finished = data["is_finished"]
        elapsed_game_time = data["elapsed_game_time"]
        if isinstance(elapsed_game_time, float) and not elapsed_game_time.is_integer():
            elapsed_game_time = round(elapsed_game_time * 1000)
        new_game._elapsed_game_time = int(elapsed_game_time)
        new_game._is_simulating = data["is_simulating"]
        new_game._cue = Cue.from_dict(data["cue"])
        new_game._is_paused = data["is_paused"]
        new_game._elapsed_turn_time = float(data["elapsed_turn_time"])
        new_game._turn_time_limit = float(data["turn_time_limit"])
        new_game._bet = data["bet"]

        return new_game
