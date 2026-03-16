import jax.numpy as jnp
from physics_objects import Ball
from collisions import Collision

class Pocket:
    POCKET_RADIUS : float = 0.0 # ??? look at graph of dimensions -> pocket mouth != pocket radius, corner pocket != side pocket
    def __init__(self) -> None:
        self.__pocket_position : jnp.ndarray = jnp.zeros # better to have a pocket_number which is an index in a list of positions?

    @property
    def pocket_position(self):
        return self.__pocket_position
    

class Table:
    FRICTION_COEFF = 1.0 # pas vraie valeur -> voir document Dr. Dave Pool pour vraies constantes physiques
    def __init__(self)  -> None:
        self._width : float = 200 # 2:1 ratio of width:height
        self._height : float = 100
        self._balls : list[Ball] = []
        self._pockets : list[Pocket] = []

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
            self._balls.pop(ball.number)

    def to_dict(self) -> dict:
        table_dict = {
            "width" : self.width,
            "height" : self.height,
            "balls" : self.balls,
            "pockets" : self.pockets
        }
        return table_dict
    
    @classmethod
    def from_dict(cls, data : dict) -> Table:
        new_table = cls()
        new_table._width = data["width"]
        new_table._height = data["height"]
        new_table._balls = data["balls"]
        new_table._pockets = data["pockets"]

        return new_table