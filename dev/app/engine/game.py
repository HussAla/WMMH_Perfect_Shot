from __future__ import annotations

import json

import numpy as np
from itertools import combinations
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
from engine.pool_table import Table, WallSegment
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
        self._qgame.cue.visible = True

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
        # dt_seconds is in seconds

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

    def get_predicted_trajectories(self) -> dict:
        from engine.physics_objects import SimBall

        empty = {
            "cue_path" : [],
            "hit_path" : [],
            "contact_frame" : -1
            }
        
        if not hasattr(self, "_qballs"):
            return empty

        try:
            white_qb = next(qb for qb in self._qballs if qb.ball_style.ball_color == BallColor.EMPTY)
            cue_index = self.table.balls.index(white_qb.ball_object)
        except (StopIteration, ValueError):
            return empty
        
        sim_balls = [SimBall(b) for b in self.table.balls]
        sim_to_real = {id(sim): real for sim, real in zip(sim_balls, self.table.balls)}
        walls = self.table._wall_segments
        sim_cue_ball = sim_balls[cue_index]
        ball_paths = {id(sb): [sb.position.copy()] for sb in sim_balls}
        
        # Use real power curve trajectory dynamically with spin
        sim_power = max(0.4, self._cue.power) # min 40% power so trajectory always shows up even when just aiming
        prediction_speed = sim_power * PhysicsBall.MAX_SHOT_SPEED
        
        sim_cue_ball.velocity = self._cue.orientation * prediction_speed
        sim_cue_ball.apply_spin(self._cue.hit_offset, self._cue.orientation, sim_power * PhysicsBall.MASS)
        sim_cue_ball.is_moving = True

        tail_steps = self._qgame.trajectory._max_cue_frames if hasattr(self, '_qgame') else 40
            
        dt = 0.015
        cue_path = [sim_cue_ball.position.copy()]
        ghost_position = None
        contact_frame = -1
        post_contact_steps = 0
        all_paths = {id(sim_cue_ball): {"path": [], "color": BallColor.EMPTY}}
        
        for _ in range(1000):
            next_toi = dt
            next_col = None

            # find next collision
            for b in sim_balls:
                if b.is_pocketed or not b.is_moving: continue
                for wall in walls:
                    toi = Collision.find_toi_ball_wall(b, wall)
                    if 0 <= toi < next_toi:
                        next_toi = toi
                        next_col = (b, wall, "wall")
                for other in sim_balls:
                    if other is b or other.is_pocketed: continue
                    toi = Collision.find_toi_ball_ball(b, other)
                    if 0 <= toi < next_toi:
                        next_toi = toi
                        next_col = (b, other, "ball")

            # advance all moving balls to next collisison
            for b in sim_balls:
                if b.is_pocketed or not b.is_moving: continue
                b.position += b.velocity * next_toi
                b.apply_friction(next_toi)
                
                if b is sim_cue_ball:
                    cue_path.append(b.position.copy())
                else:
                    if id(b) not in all_paths:
                        orig = sim_to_real[id(b)]
                        qb = next((q for q in self._qballs if q._ball is orig), None)
                        all_paths[id(b)] = {"path": [], "color": qb.ball_style.ball_color if qb else BallColor.YELLOW}
                    all_paths[id(b)]["path"].append(b.position.copy())

            # handle collision
            if next_col:
                if next_col[2] == "wall":
                    Collision.handle_ball_wall(next_col[0], next_col[1])
                elif next_col[2] == "ball":
                    b1, b2 = next_col[0], next_col[1]
                    # first ball hit, ghost balla and branching
                    if contact_frame == -1 and (b1 is sim_cue_ball or b2 is sim_cue_ball):
                        contact_frame = len(cue_path) - 1
                        n = b2.position - b1.position
                        dist = np.linalg.norm(n)
                        if dist > 1e-6:
                            ghost_position = (b2.position - (n / dist) * (2 * Ball.BALL_RADIUS)).copy()
                        Collision.handle_ball_ball(b1, b2)
                    else:
                        # second ball hit, end trajectory
                        break

            if contact_frame != -1:
                post_contact_steps += 1
                if post_contact_steps >= tail_steps:
                    break
            if all(not b.is_moving for b in sim_balls):
                break

        return {
            "cue_path": cue_path,
            "contact_frame": contact_frame,
            "ghost_position": ghost_position,
            "all_paths": all_paths
        }
    
    
    @staticmethod
    def _sim_step(sim_balls : list[SimBall], walls : list[WallSegment], dt : float, cue_ball = None):
        remaining = dt
        first_hit, first_hit_index = None, -1
        max_iterations = 80
        collision_events = []

        for _ in range(max_iterations):
            if remaining <= 1e-6:
                break
            min_toi = remaining
            first_collision_pair = None
            first_collision_type = None

            # find earliest simulated ball-ball collision
            for b1, b2 in combinations(sim_balls, 2):
                if b1.is_pocketed or b2.is_pocketed:
                    continue
                if not b1.is_moving and not b2.is_moving:
                    continue
                toi = Collision.find_toi_ball_ball(b1, b2)
                if 0 <= toi < min_toi:
                    min_toi = toi
                    first_collision_pair = (b1, b2)
                    first_collision_type = "ball-ball"

            # find earliest simulated ball-wall collision
            for ball in sim_balls:
                if ball.is_pocketed or not ball.is_moving:
                    continue
                for wall in walls:
                    toi = Collision.find_toi_ball_wall(ball, wall)
                    if 0 <= toi < min_toi:
                        min_toi = toi
                        first_collision_pair = (ball, wall)
                        first_collision_type = "ball-wall"

            # advance all by min_toi
            for ball in sim_balls:
                if ball.is_pocketed or not ball.is_moving:
                    continue
                ball.apply_friction(min_toi)
                if np.linalg.norm(ball.velocity) < 0.005 and np.linalg.norm(ball.angular_velocity) < 0.005:
                    ball.velocity = np.zeros(2)
                    ball.angular_velocity = np.zeros(3)
                    ball.is_moving = False

            if first_collision_pair:
                if first_collision_type == "ball-ball":
                    b1, b2 = first_collision_pair
                    Collision.handle_ball_ball(b1, b2)
                    collision_events.append((b1, b2))

                    if first_hit is None and cue_ball is not None:
                        if b1 is cue_ball:
                            first_hit = b2
                            first_hit_index = sim_balls.index(b2)
                        elif b2 is cue_ball:
                            first_hit = b1
                            first_hit_index = sim_balls.index(b1)

                else:
                    Collision.handle_ball_wall(first_collision_pair[0], first_collision_pair[1])

            remaining -= max(min_toi, 1e-5) if first_collision_pair else min_toi

            # print({first_collision_type})

        return first_hit, first_hit_index, collision_events


    def get_heatmap_data(self) -> list:
        return [c.to_dict() for c in self._all_collisions]

    def to_dict(self) -> dict:
        game_dict = {
            "players": [p.to_dict() for p in self.players],
            "table": self.table.to_dict(),
            "current_turn": self.current_turn,
            "all_collisions": self.get_heatmap_data(),
            "is_finished": self.is_finished, 
            "time_of_save": QDateTime.current_date_time().to_string(
                "dd-MM-yyyy HH:mm:ss"
            ),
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
        new_game._all_collisions = [
            Collision.from_dict(c) for c in data["all_collisions"]
        ]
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
