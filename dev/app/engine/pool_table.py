from itertools import combinations
from typing import Final

import numpy as np
from PySide6.QtCore import QLineF
from shibokensupport import feature  # type: ignore[import-not-found]

feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

from engine.collisions import Collision
from engine.physics_objects import Ball, Cue
from engine.managers.settings_manager import SettingsManager
from engine.managers.sound_manager import SoundManager


class Pocket:
    POCKET_RADIUS: float = 0.04

    def __init__(self, position: np.ndarray) -> None:
        self._pocket_position: np.ndarray = position

    @property
    def pocket_position(self):
        return self._pocket_position

    def to_dict(self) -> dict:
        pocket_dict = {"pocket_pos": self.pocket_position.tolist()}
        return pocket_dict

    @classmethod
    def from_dict(cls, data: dict) -> "Pocket":
        return cls(np.array(data["pocket_pos"]))


class WallSegment:
    def __init__(self, p1: np.ndarray, p2: np.ndarray) -> None:
        self._p1: np.ndarray = p1
        self._p2: np.ndarray = p2
        wall_vector = p2 - p1
        perp_vector = np.array([-wall_vector[1], wall_vector[0]])
        self._normal = perp_vector / np.linalg.norm(perp_vector)

    @property
    def p1(self) -> np.ndarray:
        return self._p1

    @property
    def p2(self) -> np.ndarray:
        return self._p2

    @property
    def normal(self) -> np.ndarray:
        return self._normal

    def distance_to_wall(
        self, point: np.ndarray
    ) -> float:  # distance between a point and the closest point on the segment
        segment_vector = self.p2 - self.p1
        point_vector = point - self._p1
        segment_length = np.linalg.norm(segment_vector)
        segment_vector_unit = segment_vector / segment_length
        point_vector_scaled = point_vector / segment_length
        t = np.dot(
            segment_vector_unit, point_vector_scaled
        )  # projection of point on segment, which point on the segment the ball is aligned with
        # (t=0, at p1 / t=0.5, at middle of segment (halfway between p1 and p2) / t=1, at p2)
        t = np.clip(t, 0, 1)
        closest_point = self._p1 + t * segment_vector
        distance = float(np.linalg.norm(point - closest_point))
        return distance

    def to_dict(self):
        wall_segments_dict = {
            "p1": self._p1.tolist(),
            "p2": self._p2.tolist(),
        }
        return wall_segments_dict

    @classmethod
    def from_dict(cls, data: dict):
        return cls(np.array(data["p1"]), np.array(data["p2"]))


class Table:
    DEFAULT_WORLD_MIN_X: Final[float] = -1.1102
    DEFAULT_WORLD_MAX_X: Final[float] = 1.1155
    DEFAULT_WORLD_MIN_Z: Final[float] = -0.5855
    DEFAULT_WORLD_MAX_Z: Final[float] = 0.5886

    def __init__(
        self, sound_manager : SoundManager, width: float = 2.0, height: float = 1.0) -> None:  # 2:1 ratio of width:height
        self._width: float = width
        self._height: float = height
        self._balls: list[Ball] = []
        self._pockets: list[Pocket] = []
        self._wall_segments: list[WallSegment] = []
        self._elapsed_ms: int = 0
        self._sound_manager : SoundManager = sound_manager
        self.set_world_bounds(
            self.DEFAULT_WORLD_MIN_X,
            self.DEFAULT_WORLD_MAX_X,
            self.DEFAULT_WORLD_MIN_Z,
            self.DEFAULT_WORLD_MAX_Z,
        )

    @property
    def balls(self) -> list[Ball]:
        return self._balls

    @balls.setter
    def balls(self, value: list[Ball]):
        self._balls = value

    def update_table_dimensions(self, width: float, height: float):
        self._width = width
        self._height = height

    def set_world_bounds(
        self, min_x: float, max_x: float, min_z: float, max_z: float
    ) -> None:
        self._width = max_x - min_x
        self._height = max_z - min_z

        bottom_left = np.array([min_x, min_z])
        bottom_right = np.array([max_x, min_z])
        top_right = np.array([max_x, max_z])
        top_left = np.array([min_x, max_z])

        self._wall_segments = [
            WallSegment(bottom_left, bottom_right),
            WallSegment(bottom_right, top_right),
            WallSegment(top_right, top_left),
            WallSegment(top_left, bottom_left),
        ]

    def update(self, dt: float) -> list[Collision]:
        remaining_time = dt
        all_new_collisions = []

        iterations = 0
        MAX_ITERATIONS = 1000

        while remaining_time > 1e-6:
            iterations += 1
            min_toi = remaining_time
            target_collision = None

            if iterations >= MAX_ITERATIONS:
                for ball in self._balls:
                    if not ball.is_pocketed and ball.is_moving:
                        ball.apply_friction(remaining_time)

                        STOP_VELOCITY = 0.005
                        STOP_ANGULAR = 0.05

                        if np.linalg.norm(ball.velocity) < STOP_VELOCITY and np.linalg.norm(ball.angular_velocity) < STOP_ANGULAR:
                            ball.velocity = np.zeros(2)
                            ball.angular_velocity = np.zeros(3)
                            ball.is_moving = False

                self._elapsed_ms += int(remaining_time * 1000)
                break

            for ball in self._balls:
                if ball.is_pocketed or not ball.is_moving:
                    continue
                for pocket in self._pockets:
                    distance = np.linalg.norm(ball.position - pocket.pocket_position)
                    if distance < Pocket.POCKET_RADIUS:
                        ball.is_pocketed = True
                        ball.is_moving = False
                        ball.velocity = np.zeros(2)

            # Find earliest ball-ball collision in this time step
            for b1, b2 in combinations(self._balls, 2):
                if b1.is_pocketed or b2.is_pocketed:
                    continue
                toi = Collision.find_toi_ball_ball(b1, b2)
                if 0 <= toi <= remaining_time and 0 <= toi < min_toi:
                    min_toi = toi
                    target_collision = Collision(self._sound_manager, b1, b2, toi)

            # Find earliest ball-wall collision in this time step
            for ball in self._balls:
                if ball.is_pocketed or not ball.is_moving:
                    continue
                for wall in self._wall_segments:
                    toi = Collision.find_toi_ball_wall(ball, wall)
                    if 0 <= toi <= remaining_time and 0 <= toi < min_toi:
                        min_toi = toi
                        target_collision = Collision(self._sound_manager, ball, wall, toi)

            # Update positions to until impact and apply friction
            step_dt = min_toi
            for ball in self._balls:
                if ball.is_pocketed or not ball.is_moving:
                    continue

                ball.apply_friction(step_dt)

                STOP_VELOCITY = 0.005
                STOP_ANGULAR = 0.05

                if np.linalg.norm(ball.velocity) < STOP_VELOCITY and np.linalg.norm(ball.angular_velocity) < STOP_ANGULAR:
                    ball.velocity = np.zeros(2)
                    ball.angular_velocity = np.zeros(3)
                    ball.is_moving = False

            # Resolve collisions
            if target_collision:
                target_collision._time_of_collision = self._elapsed_ms + int(
                    step_dt * 1000
                )
                target_collision.handle_collision()
                all_new_collisions.append(target_collision)

            # if step_dt = 0, forces time to advance by small amount to avoid freezing / crash
            safe_dt = max(step_dt, 1e-5) if target_collision else step_dt
            remaining_time -= safe_dt
            self._elapsed_ms += int(safe_dt * 1000)
                        
        return all_new_collisions

    def all_balls_stopped(self) -> bool:
        return all(not b.is_moving for b in self._balls if not b.is_pocketed)

    def to_dict(self) -> dict:
        table_dict = {
            "width": self._width,
            "height": self._height,
            "balls": [b.to_dict() for b in self._balls],
            "pockets": [p.to_dict() for p in self._pockets],
            "wall_segments": [w.to_dict() for w in self._wall_segments],
            "elapsed_ms": self._elapsed_ms
        }
        return table_dict

    @classmethod
    def from_dict(cls, data: dict) -> "Table":
        new_table = cls.__new__(cls)
        new_table._width = data["width"]
        new_table._height = data["height"]
        new_table._balls = [Ball.from_dict(b) for b in data["balls"]]
        new_table._pockets = [Pocket.from_dict(p) for p in data["pockets"]]
        new_table._wall_segments = [
            WallSegment.from_dict(w) for w in data["wall_segments"]
        ]
        new_table._elapsed_ms = data["elapsed_ms"]

        return new_table
