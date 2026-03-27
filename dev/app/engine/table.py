import jax.numpy as jnp

from PySide6.QtCore import QLineF

from shibokensupport import feature # type: ignore[import-not-found]
feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

from physics_objects import Ball
from collisions import Collision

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
        self.__x1 : float = self.clamp(x1)
        self.__x2 : float = self.clamp(x2)
        self.__y1 : float = self.clamp(y1)
        self.__y2 : float = self.clamp(y2)

    def clamp(self, value : float) -> float:
        return max(1, min(value, -1))
    
    def create_segment(self):
        return QLineF(self.__x1, self.__x2, self.__y1, self.__y2)
    
    def to_dict(self):
        wall_segments_dict = {
            "wall_segments" : self.create_segment()
        }
        return wall_segments_dict

    @classmethod
    def from_dict(cls, data : dict):
        new_wall_segments = cls()
        new_wall_segments = data["wall_segments"]

        return new_wall_segments

    

class Table:
    FRICTION_COEFF = 1.0 # pas vraie valeur -> voir document Dr. Dave Pool pour vraies constantes physiques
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


    def update(self, dt : float) -> None:
        pass


    def detect_collision(self) -> list[Collision]:
        pass


    def handle_impacts(self, collisisons : list[Collision]):
        pass


    def handle_ball_pocketed(self, ball : Ball) -> None:
        if ball.number == 0:
            # faire revenir la cue ball??? 
            ball.position = jnp.zeros(2) #???
        elif ball.number == 8:
            # fin de la partie (?)
            # à gérer dans game?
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
        new_table = cls()
        new_table._width = data["width"]
        new_table._height = data["height"]
        new_table._balls = [Ball.from_dict(b) for b in data["balls"]]
        new_table._pockets = [Pocket.from_dict(p) for p in data["pockets"]]
        new_table._wall_segments = [WallSegment.from_dict(w) for w in data["walls"]]

        return new_table