from itertools import combinations
from typing import Final

import numpy as np
from PySide6.QtCore import QLineF, QObject, Signal
from shibokensupport import feature  # type: ignore[import-not-found]

feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

from engine.collisions import Collision
from engine.managers.settings_manager import SettingsManager
from engine.managers.sound_manager import SoundManager
from engine.physics_objects import Ball, Cue


class Pocket:
    POCKET_RADIUS: float = 0.07  # 0.07
    POCKET_RADIUS_SQUARE: float = 0.07**2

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
    ENDPOINT_EPSILON: Final[float] = 1e-6

    def __init__(self, p1: np.ndarray, p2: np.ndarray) -> None:
        self._p1: np.ndarray = p1
        self._p2: np.ndarray = p2

        # caching the walls geometry
        self._segment_vector = self.p2 - self.p1
        self._segment_length = np.linalg.norm(self._segment_vector)
        self._segment_vector_unit = self._segment_vector / self._segment_length
        perp_vector = np.array([-self._segment_vector[1], self._segment_vector[0]])
        self._normal = perp_vector / np.linalg.norm(perp_vector)
        self._min_x = min(float(p1[0]), float(p2[0]))
        self._max_x = max(float(p1[0]), float(p2[0]))
        self._min_y = min(float(p1[1]), float(p2[1]))
        self._max_y = max(float(p1[1]), float(p2[1]))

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
        closest_point, _ = self.closest_point(point)
        return float(np.linalg.norm(point - closest_point))

    def closest_point(self, point: np.ndarray) -> tuple[np.ndarray, float]:
        point_vector = point - self._p1
        point_vector_scaled = point_vector / self._segment_length
        t = np.dot(
            self._segment_vector_unit, point_vector_scaled
        )  # projection of point on segment, which point on the segment the ball is aligned with
        # (t=0, at p1 / t=0.5, at middle of segment (halfway between p1 and p2) / t=1, at p2)
        t = max(0.0, min(float(t), 1.0))
        closest_point = self._p1 + t * self._segment_vector
        return closest_point, t

    def can_intersect_swept_ball(self, position: np.ndarray, velocity: np.ndarray, dt: float) -> bool:
        end_position = position + velocity * dt
        radius = Ball.BALL_RADIUS
        sweep_min_x = min(float(position[0]), float(end_position[0])) - radius
        sweep_max_x = max(float(position[0]), float(end_position[0])) + radius
        sweep_min_y = min(float(position[1]), float(end_position[1])) - radius
        sweep_max_y = max(float(position[1]), float(end_position[1])) + radius

        return not (
            sweep_max_x < self._min_x
            or sweep_min_x > self._max_x
            or sweep_max_y < self._min_y
            or sweep_min_y > self._max_y
        )

    def normal_at(self, point: np.ndarray) -> np.ndarray:
        closest_point, t = self.closest_point(point)
        is_endpoint = (
            t <= self.ENDPOINT_EPSILON or t >= 1.0 - self.ENDPOINT_EPSILON
        )

        if not is_endpoint:
            return self._normal

        endpoint_normal = point - closest_point
        endpoint_normal_length = np.linalg.norm(endpoint_normal)
        if endpoint_normal_length < self.ENDPOINT_EPSILON:
            return self._normal
        return endpoint_normal / endpoint_normal_length

    def to_dict(self):
        wall_segments_dict = {
            "p1": self._p1.tolist(),
            "p2": self._p2.tolist(),
        }
        return wall_segments_dict

    @classmethod
    def from_dict(cls, data: dict):
        return cls(np.array(data["p1"]), np.array(data["p2"]))


class Table(QObject):
    TOI_EPSILON: Final[float] = 1e-5
    MIN_COLLISION_STEP: Final[float] = 2e-3
    onBallPocketed: Signal = Signal(Ball)
    onBallStopped: Signal = Signal()
    onCollision: Signal = Signal(Collision)

    DEFAULT_WORLD_MIN_X: Final[float] = -1.15088
    DEFAULT_WORLD_MAX_X: Final[float] = 1.15133
    DEFAULT_WORLD_MIN_Z: Final[float] = -0.634354
    DEFAULT_WORLD_MAX_Z: Final[float] = 0.63589

    DEFAULT_POCKET_POSITIONS: Final[dict[str, tuple[float, float]]] = {
        "TR": (1.12001, 0.597866),
        "BR": (1.12001, -0.597032),
        "BC": (0.004439, -0.634354),
        "BL": (-1.1206, -0.60135),
        "TL": (-1.1206, 0.596585),
        "TC": (0.004439, 0.63589),
    }

    DEFAULT_WALL_POINTS: Final[dict[str, tuple[float, float]]] = {
        "BRT1": (1.14806, -0.547167),
        "BRT2": (1.11579, -0.514397),
        "BRB1": (1.07962, -0.626114),
        "BRB2": (1.03773, -0.585545),
        "BCR1": (0.057326, -0.626114),
        "BCR2": (0.097484, -0.586348),
        "BCL1": (-0.056499, -0.626114),
        "BCL2": (-0.097566, -0.586348),
        "BLB2": (-1.03863, -0.586348),
        "BLB1": (-1.07879, -0.626114),
        "BLT1": (-1.15088, -0.555035),
        "BLT2": (-1.11111, -0.513969),
        "TLL2": (-1.11262, 0.517314),
        "TLL1": (-1.14338, 0.551402),
        "TLR2": (-1.04, 0.588582),
        "TLR1": (-1.07927, 0.626835),
        "TCL2": (-0.095382, 0.588582),
        "TCL1": (-0.056979, 0.626835),
        "TCR2": (0.096122, 0.588582),
        "TCR1": (0.056845, 0.626835),
        "TRT1": (1.07914, 0.626835),
        "TRT2": (1.04074, 0.588582),
        "TRB2": (1.11731, 0.51692),
        "TRB1": (1.15133, 0.55071),
    }

    DEFAULT_WALL_SEGMENTS: Final[tuple[tuple[str, str], ...]] = (
        # Bottom rail and pocket jaws.
        ("BLB2", "BCL2"),
        ("BCR2", "BRB2"),
        ("BLB1", "BLB2"),
        ("BCL1", "BCL2"),
        ("BCR1", "BCR2"),
        ("BRB1", "BRB2"),
        # Top rail and pocket jaws.
        ("TLR2", "TCL2"),
        ("TCR2", "TRT2"),
        ("TLR1", "TLR2"),
        ("TCL1", "TCL2"),
        ("TCR1", "TCR2"),
        ("TRT1", "TRT2"),
        # Left and right rails and corner pocket jaws.
        ("TLL2", "BLT2"),
        ("BRT2", "TRB2"),
        ("BLT1", "BLT2"),
        ("TLL1", "TLL2"),
        ("BRT1", "BRT2"),
        ("TRB1", "TRB2"),
    )

    def __init__(
        self,
        parent,
        sound_manager: SoundManager,
        width: float = 2.0,
        height: float = 1.0,
    ) -> None:  # 2:1 ratio of width:height
        super().__init__(parent)
        self._width: float = width
        self._height: float = height
        self._balls: list[Ball] = []
        self._pockets: list[Pocket] = []
        self._wall_segments: list[WallSegment] = []
        self._elapsed_ms: int = 0
        self._sound_manager: SoundManager = sound_manager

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

        if self._uses_default_world_bounds(min_x, max_x, min_z, max_z):
            self._set_default_measured_geometry()
            return

        bottom_left = np.array([min_x, min_z])
        bottom_right = np.array([max_x, min_z])
        top_right = np.array([max_x, max_z])
        top_left = np.array([min_x, max_z])

        center_bottom = np.array([(min_x + max_x) / 2, min_z])
        center_top = np.array([(min_x + max_x) / 2, max_z])
        self._pockets = [
            Pocket(bottom_left),
            Pocket(center_bottom),
            Pocket(bottom_right),
            Pocket(top_left),
            Pocket(center_top),
            Pocket(top_right),
        ]
        self._wall_segments = [
            WallSegment(bottom_left, bottom_right),
            WallSegment(bottom_right, top_right),
            WallSegment(top_right, top_left),
            WallSegment(top_left, bottom_left),
        ]

    def _uses_default_world_bounds(
        self, min_x: float, max_x: float, min_z: float, max_z: float
    ) -> bool:
        return (
            np.isclose(min_x, self.DEFAULT_WORLD_MIN_X)
            and np.isclose(max_x, self.DEFAULT_WORLD_MAX_X)
            and np.isclose(min_z, self.DEFAULT_WORLD_MIN_Z)
            and np.isclose(max_z, self.DEFAULT_WORLD_MAX_Z)
        )

    def _set_default_measured_geometry(self) -> None:
        center = np.array([0.0, 0.0])

        self._pockets = [
            Pocket(np.array(position))
            for position in self.DEFAULT_POCKET_POSITIONS.values()
        ]
        # TODO: fix small segment having a wrong normal
        self._wall_segments = [
            self._make_inward_wall_segment(
                np.array(self.DEFAULT_WALL_POINTS[p1_key]),
                np.array(self.DEFAULT_WALL_POINTS[p2_key]),
                center,
                p1_key,
                p2_key,
            )
            for p1_key, p2_key in self.DEFAULT_WALL_SEGMENTS
        ]

    def _make_inward_wall_segment(
        self, p1: np.ndarray, p2: np.ndarray, center: np.ndarray, key1: str, key2: str
    ) -> WallSegment:
        is_small_segment = key1.endswith("1") and key2.endswith("2")
        segment = WallSegment(p1, p2)
        midpoint = (p1 + p2) / 2
        if is_small_segment:
            # find the nearest pocket
            nearest_pos = self.DEFAULT_POCKET_POSITIONS[key1[0:2]]
            # check if the direction is okay
            pocket_dir = nearest_pos - midpoint

            if np.dot(pocket_dir, segment.normal) <= 0:
                # they are not facing the same direction
                return WallSegment(p2, p1)
            return segment
        if np.dot(segment.normal, center - midpoint) < 0:
            return WallSegment(p2, p1)
        return segment

    def update(self, dt: float) -> list[Collision]:
        # calcule de 0 a dt la physique
        remaining_time = dt
        all_new_collisions = []

        iterations = 0
        MAX_ITERATIONS = 1000

        while remaining_time > 1e-6:
            iterations += 1
            min_toi = remaining_time
            target_collisions = []

            if iterations >= MAX_ITERATIONS:
                for ball in self._balls:
                    if not ball.is_pocketed and ball.is_moving:
                        ball.apply_friction(remaining_time)

                        STOP_VELOCITY = 0.005
                        STOP_ANGULAR = 0.05

                        if (
                            np.linalg.norm(ball.velocity) < STOP_VELOCITY
                            and np.linalg.norm(ball.angular_velocity) < STOP_ANGULAR
                        ):
                            ball.velocity = np.zeros(2)
                            ball.angular_velocity = np.zeros(3)
                            ball.is_moving = False

                self._elapsed_ms += int(remaining_time * 1000)
                break

            for ball in self._balls:
                # pocket logic, if the ball's distance is smaller than POCKET_RADIUS
                # it will therefore be considered pocketed
                if ball.is_pocketed or not ball.is_moving:
                    continue
                for pocket in self._pockets:
                    # square optimization
                    delta = ball.position - pocket.pocket_position
                    if np.dot(delta, delta) < Pocket.POCKET_RADIUS_SQUARE / 4:
                        ball.is_pocketed = True
                        ball.is_moving = False
                        ball.velocity = np.zeros(2)
                        if self._sound_manager:
                            self._sound_manager.play_sound("Ball_Pocketed")
                        self.onBallPocketed.emit(ball)

            # Find earliest ball-ball collision in this time step
            for b1, b2 in combinations(self._balls, 2):
                if b1.is_pocketed or b2.is_pocketed:
                    # if one of the balls are pocketed then we dont include it
                    continue
                toi = Collision.find_toi_ball_ball(b1, b2)
                if not 0 <= toi <= remaining_time:
                    continue

                if toi < min_toi - self.TOI_EPSILON:
                    min_toi = toi
                    target_collisions = [Collision(self._sound_manager, b1, b2, toi)]
                elif abs(toi - min_toi) <= self.TOI_EPSILON:
                    min_toi = min(min_toi, toi)
                    target_collisions.append(
                        Collision(self._sound_manager, b1, b2, toi)
                    )

            # Find earliest ball-wall collision in this time step
            for ball in self._balls:
                if ball.is_pocketed or not ball.is_moving:
                    continue
                for wall in self._wall_segments:
                    if not wall.can_intersect_swept_ball(
                        ball.position, ball.velocity, remaining_time
                    ):
                        continue
                    toi = Collision.find_toi_ball_wall(ball, wall)
                    if not 0 <= toi <= remaining_time:
                        continue

                    if toi < min_toi - self.TOI_EPSILON:
                        min_toi = toi
                        target_collisions = [
                            Collision(self._sound_manager, ball, wall, toi)
                        ]
                    elif abs(toi - min_toi) <= self.TOI_EPSILON:
                        min_toi = min(min_toi, toi)
                        target_collisions.append(
                            Collision(self._sound_manager, ball, wall, toi)
                        )

            # Update positions to until impact and apply friction
            step_dt = min_toi
            are_balls_stopped = True
            for ball in self._balls:
                if ball.is_pocketed or not ball.is_moving:
                    continue

                ball.apply_friction(step_dt)

                STOP_VELOCITY = 0.005
                STOP_ANGULAR = 0.05

                if (
                    np.linalg.norm(ball.velocity) < STOP_VELOCITY
                    and np.linalg.norm(ball.angular_velocity) < STOP_ANGULAR
                ):
                    # we will assume the balls are stopped.
                    ball.velocity = np.zeros(2)
                    ball.angular_velocity = np.zeros(3)
                    ball.is_moving = False
                    continue
                are_balls_stopped = False

            if are_balls_stopped:
                # emitting the ball stopped signal.
                # its useful for the rule set
                self.onBallStopped.emit()

            # Resolve collisions
            for collision in target_collisions:
                collision._time_of_collision = self._elapsed_ms + int(step_dt * 1000)
                collision.handle_collision()
                all_new_collisions.append(collision)
                self.onCollision.emit(collision)

            # if step_dt = 0, forces time to advance by small amount to avoid freezing / crash
            safe_dt = max(step_dt, self.MIN_COLLISION_STEP) if target_collisions else step_dt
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
            "elapsed_ms": self._elapsed_ms,
        }
        return table_dict

    @classmethod
    def from_dict(cls, data: dict) -> "Table":
        new_table = cls.__new__(cls)
        new_table._width = data["width"]
        new_table._height = data["height"]
        new_table._balls = [Ball.from_dict(b) for b in data["balls"]]
        new_table._elapsed_ms = data["elapsed_ms"]
        if "pockets" in data and "wall_segments" in data:
            new_table._pockets = [Pocket.from_dict(p) for p in data["pockets"]]
            new_table._wall_segments = [
                WallSegment.from_dict(w) for w in data["wall_segments"]
            ]
        else:
            new_table._set_default_measured_geometry()

        return new_table
