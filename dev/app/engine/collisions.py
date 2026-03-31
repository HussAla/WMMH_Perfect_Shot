import jax.numpy as jnp
from physics_objects import Ball, Cue
from table import Table, WallSegment, Pocket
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
        self._time_of_collision : int = 0 # in ms (time elapsed since start of the game)

    @property
    def ball(self) -> Ball:
        return self._ball
    
    @property
    def other_object(self) -> object:
        return self._other_object
    
    @property
    def position(self) -> jnp.ndarray:
        return self._position
    
    @property
    def orientation(self) -> jnp.ndarray:
        return self._orientation
    
    @property
    def penetration(self) -> jnp.ndarray:
        return self._penetration

    @property
    def time_of_collision(self) -> int:
        return self._time_of_collision
    
    @time_of_collision.setter
    def time_of_collision(self, time : int) -> None:
        self._time_of_collision = time


    def handle_realistic_collision(self) -> None:
        if isinstance(self._other_object, Ball):
            # equations RK4 collision balle-balle
            pass
        elif isinstance(self._other_object, WallSegment):
            # equations RK4 collision balle-table
            pass
        elif isinstance(self._other_object, Pocket):
            self._table.handle_ball_pocketed(self._ball)
        elif isinstance(self._other_object, Cue):
            self.other_object.strike(self.ball)


    def handle_fast_collision(self) -> None:
        if isinstance(self._other_object, Ball):
            # equations Verlet collision balle-balle
            pass
        elif isinstance(self._other_object, WallSegment):
            # equations Verlet collision balle-table
            pass
        elif isinstance(self._other_object, Pocket):
            self._table.handle_ball_pocketed(self.ball)
        elif isinstance(self._other_object, Cue):
            self.other_object.strike(self.ball)


    def handle_collision(self) -> None:
        match self._settings.realism:
            case Realism.REALISTIC:
                self.handle_realistic_collision()
            case Realism.FAST:
                self.handle_fast_collision()

    def to_dict(self) -> dict:
        collision_dict = {
            "other_object" : type(self._other_object).__name__,
            "position" : self._position.tolist(),
            "time_of_collision" : self._time_of_collision
        }
        return collision_dict
    
    @classmethod
    def _create_heatmap_data(cls, other_object : str, position : jnp.ndarray, time_of_collision : int) -> Collision:
        new_collision = cls.__new__(cls)
        new_collision._other_object = other_object
        new_collision._position = position
        new_collision._time_of_collision = time_of_collision

        return new_collision
    
    @classmethod
    def from_dict(cls, data : dict) -> Collision:
        return cls._create_heatmap_data(
            data["other_object"],
            jnp.ndarray(data["position"]),
            data["time_of_collision"]
        )