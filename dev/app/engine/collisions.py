import jax.numpy as jnp
from physics_objects import Ball
from table import Table, Pocket
from settings_manager import SettingsManager, Realism



class Collision: #VOIR DOC DRDAVEPOOL (ds conception) -> Pseudo code et formules, etc.
    def __init__(self, ball : Ball, other_object : object, table : Table, settings_manager : SettingsManager) -> None:
        self._ball : Ball = ball
        self._other_object : object = other_object
        self._position : jnp.ndarray = jnp.zeros(2) # point in space where the collision happens
        self._orientation : jnp.ndarray = jnp.zeros(2) # angle at which the objects meet
        self._penetration : jnp.ndarray = jnp.zeros(2) # how much one object is "inside" the other
        self._table : Table = table
        self._settings : SettingsManager = settings_manager


    def handle_pocketed(self) -> None:
        self._table.handle_ball_pocketed(self._ball)


    def handle_realistic_collision(self) -> None:
        if isinstance(self._other_object, Ball):
            # equations RK4 collision balle-balle
            pass
        elif isinstance(self._other_object, Table):
            # equations RK4 collision balle-table
            pass
        elif isinstance(self._other_object, Pocket):
            self.handle_pocketed()


    def handle_fast_collision(self) -> None:
        if isinstance(self._other_object, Ball):
            # equations Verlet collision balle-balle
            pass
        elif isinstance(self._other_object, Table()._wall_segments):
            # equations Verlet collision balle-table
            pass
        elif isinstance(self._other_object, Pocket):
            self.handle_pocketed()


    def handle_collision(self) -> None:
        match self._settings.realism:
            case Realism.REALISTIC:
                self.handle_realistic_collision()
            case Realism.FAST:
                self.handle_fast_collision()

    def to_dict(self) -> dict:
        collision_dict = {
            "other_object" : self._other_object,
            "position" : self._position.tolist(),
            "time_of_collision" : 0 #time_elapsed from game
        }
        return collision_dict
    
    @classmethod
    def from_dict(cls, data : dict) -> "Collision":
        new_collision = cls()
        new_collision._other_object = data["other_object"]
        new_collision._position = data["position"]
        new_collision._time_of_collision = data["time_of_collision"]
        
        return new_collision