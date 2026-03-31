import jax.numpy as jnp
from typing import Final

from PySide6.QtCore import QLineF

from shibokensupport import feature # type: ignore[import-not-found]
feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

from physics_objects import Ball
from collisions import Collision
from settings_manager import SettingsManager
from game_rules import RuleSet

class Pocket:
    POCKET_RADIUS : float = 0.0 # ??? look at graph of dimensions -> pocket mouth != pocket radius, corner pocket != side pocket
    def __init__(self) -> None:
        self._pocket_position : jnp.ndarray = jnp.zeros(2) # better to have a pocket_number which is an index in a list of positions?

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
        new_pocket._pocket_position = jnp.array(data["pocket_pos"])

        return new_pocket
    

class WallSegment:
    def __init__(self, x1: float, x2: float, y1: float, y2: float) -> None:
        self._x1 : float = self.clamp(x1)
        self._x2 : float = self.clamp(x2)
        self._y1 : float = self.clamp(y1)
        self._y2 : float = self.clamp(y2)

    def clamp(self, value : float) -> float:
        return min(1, max(value, -1))
    
    def create_segment(self):
        return QLineF(self._x1, self._x2, self._y1, self._y2)
    
    def to_dict(self):
        wall_segments_dict = {
            "x1" : self._x1,
            "x2" : self._x2,
            "y1" : self._y1,
            "y2" : self._y2,
        }
        return wall_segments_dict

    @classmethod
    def from_dict(cls, data : dict):
        new_wall_segments = cls(data["x1"], data["x2"], data["y1"], data["y2"])

        return new_wall_segments

    

class Table:
    FRICTION_COEFF : Final[float] = 1.0 # pas vraie valeur -> voir document Dr. Dave Pool pour vraies constantes physiques
    def __init__(self, settings_manager : SettingsManager, rule_set : RuleSet)  -> None:
        self._width : float = 200 # 2:1 ratio of width:height
        self._height : float = 100
        self._balls : list[Ball] = []
        self._pockets : list[Pocket] = []
        self._wall_segments : list[WallSegment] = []
        self._settings_manager : SettingsManager = settings_manager
        self._rule_set : RuleSet = rule_set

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


    def update(self, dt : float) -> None:
        for b in self.balls:
            b.apply_friction(self.FRICTION_COEFF)
        # update positions, velocities, etc.


    def detect_collision(self) -> list[Collision]: #use settings to tell Collision which collision type it is
        collisions = []
        # collision detection with penetration, radius, position, etc.
        collision = Collision(self.balls[0], object, self, self._settings_manager) 
        # ball would be the cue ball (self.balls[0] ?), other object would be 
        # the one its colliding with(need to change (how?)) /
        # settings tells it the realism
        collisions.append(collision)
        return collisions


    def handle_impacts(self, collisisons : list[Collision]): #use settings to tell Collision which collision type it is
        for c in collisisons:
            c.handle_collision()


    def handle_ball_pocketed(self, ball : Ball) -> None:
        if ball.number == 0:
            # faire revenir la cue ball??? avec RuleSet
            ball.position = jnp.zeros(2) #???
        elif ball.number == 8:
            # fin de la partie (dépends des autres balles/tours/etc.)
            # avec RuleSet / Game
            pass
        else:
            ball.is_pocketed = True # encore utile?
            self._balls.remove(ball)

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