import numpy as np
from typing import Final

from PySide6.QtCore import QLineF

from shibokensupport import feature # type: ignore[import-not-found]
feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

from physics_objects import Ball
from collisions import Collision
from settings_manager import SettingsManager

class Pocket:
    POCKET_RADIUS : float = 0.0 # ??? look at graph of dimensions -> pocket mouth != pocket radius, corner pocket != side pocket
    def __init__(self) -> None:
        self._pocket_position : np.ndarray = np.zeros(2) # better to have a pocket_number which is an index in a list of positions?

    @property
    def pocket_position(self):
        return self._pocket_position
    
    def to_dict(self) -> dict:
        pocket_dict = {
            "pocket_pos" : self.pocket_position.tolist()
        }
        return pocket_dict

    @classmethod
    def from_dict(cls, data : dict) -> Pocket:
        new_pocket = cls()
        new_pocket._pocket_position = np.array(data["pocket_pos"])

        return new_pocket
    

class WallSegment:
    def __init__(self, p1: np.ndarray, p2: np.ndarray) -> None:
        self._p1: np.ndarray = p1
        self._p2: np.ndarray = p2

    @property
    def p1(self) -> np.ndarray:
        return self._p1

    @property
    def p2(self) -> np.ndarray:
        return self._p2
    
    def create_segment(self):
        return QLineF(self._p1, self._p2)
    
    @staticmethod
    def _closest_point_on_segment(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        ab = b - a
        t = np.dot(p - a, ab) / np.dot(ab, ab) # t = at which fraction of the wall segment the closest point is (0 to 1)
        # t = 0 : at point A, t = 0.5 : halfway between A and B, t = 1 : at point B
        t = np.clip(t, 0.0, 1.0)
        return a + t * ab
    
    @staticmethod
    def _wall_normal(wall : WallSegment, table_center : np.ndarray) -> np.ndarray:
        d = wall.p2 - wall.p1
        n = np.array([-d[1], d[0]])
        n = n / np.linalg.norm(n)
        midpoint = (wall.p1 + wall.p2) / 2
        if np.dot(n, table_center - midpoint) < 0:
            n = -n
        return n
    
    def to_dict(self):
        wall_segments_dict = {
            "p1" : self._p1,
            "p2" : self._p2,
        }
        return wall_segments_dict

    @classmethod
    def from_dict(cls, data : dict):
        new_wall_segments = cls(data["p1"], data["p2"])

        return new_wall_segments

    

class Table:
    FRICTION_COEFF : Final[float] = 1.0 # pas vraie valeur -> voir document Dr. Dave Pool pour vraies constantes physiques
    def __init__(self)  -> None:
        self._width : float = 200 # 2:1 ratio of width:height
        self._height : float = 100
        self._balls : list[Ball] = []
        self._pockets : list[Pocket] = []
        self._wall_segments : list[WallSegment] = []

    @property
    def width(self):
        return self._width

    @property
    def height(self):
        return self._height

    @property
    def balls(self):
        return self._balls

    @property
    def pockets(self):
        return self._pockets
    
    @property
    def wall_segments(self):
        return self._wall_segments

    def detect_collision(self) -> list[Collision]:
        collisions = []
        active_balls = [b for b in self.balls if not b.is_pocketed]

        # Ball-Ball
        for i in range(len(active_balls)):
            for j in range(i + 1, len(active_balls)):
                a, b = active_balls[i], active_balls[j]
                ab_vector = b.position - a.position
                ab_norm = np.linalg.norm(ab_vector)
                if 0 < ab_norm < 2 * Ball.BALL_RADIUS:
                    c = Collision(a, b)
                    c._orientation = ab_vector / ab_norm
                    c._penetration = 2 * Ball.BALL_RADIUS - ab_norm
                    c._position = a.position + c._orientation * Ball.BALL_RADIUS
                    collisions.append(c)

        # Ball-Wall
        for ball in active_balls:
            for wall in self.wall_segments:
                closest_point = wall._closest_point_on_segment(ball.position, wall.p1, wall.p2)
                bw_vector = ball.position - closest_point
                bw_norm = np.linalg.norm(bw_vector)
                if 0 < bw_norm < ball.BALL_RADIUS:
                    c = Collision(ball, wall)
                    c._orientation = bw_vector / bw_norm
                    c._penetration = Ball.BALL_RADIUS - bw_norm
                    c._position = closest_point
                    collisions.append(c)

        # Ball-Pocket
        for ball in active_balls:
            for pocket in self._pockets:
                bp_vector = ball.position - pocket.pocket_position
                bp_norm = np.linalg.norm(bp_vector)
                if bp_norm < pocket.POCKET_RADIUS:
                    c = Collision(ball, pocket)
                    c._position = pocket.pocket_position
                    collisions.append(c)

        return collisions


    def update(self, dt : float) -> None:
        for b in self.balls:
            if not b.is_pocketed:
                b.apply_friction(dt)

                if np.linalg.norm(b.velocity) < Ball.LIMIT:
                    b.velocity = np.zeros(2)

                if abs(b.angular_velocity[0]) < Ball.LIMIT:
                    b.angular_velocity[0] = 0.0
                if abs(b.angular_velocity[1]) < Ball.LIMIT:
                    b.angular_velocity[1] = 0.0


    def handle_impacts(self, collisisons : list[Collision]):
        for c in collisisons:
            c.handle_collision()


    def all_balls_stopped(self) -> bool:
        for b in self.balls:
            if not b.is_pocketed:
                if np.linalg.norm(b.velocity) > Ball.LIMIT:
                    return False
                if abs(b.angular_velocity[0]) > Ball.LIMIT: 
                    return False
        return True


    def to_dict(self) -> dict:
        table_dict = {
            "width" : self.width,
            "height" : self.height,
            "balls" : [b.to_dict() for b in self.balls],
            "pockets" : [p.to_dict() for p in self.pockets],
            "wall_segments" : [w.to_dict() for w in self._wall_segments],
        }
        return table_dict
    
    @classmethod
    def from_dict(cls, data : dict) -> Table: 
        new_table = cls.__new__(cls)
        new_table._width = data["width"]
        new_table._height = data["height"]
        new_table._balls = [Ball.from_dict(b) for b in data["balls"]]
        new_table._pockets = [Pocket.from_dict(p) for p in data["pockets"]]
        new_table._wall_segments = [WallSegment.from_dict(w) for w in data["wall_segments"]]

        return new_table