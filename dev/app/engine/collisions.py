import jax.numpy as jnp
from physics_objects import Ball
from table import Table, Pocket
from settings_manager import SettingsManager, Realism


class Collision:
    def __init__(self) -> None:
        self.__ball : Ball = Ball(0, jnp.ndarray[(0, 0)])
        self.__other_object : object = None
        self.__collision_point : jnp.ndarray = jnp.zeros(2) # point hit on the ball by the cue
        self.__orientation : jnp.ndarray = jnp.zeros(2) # angle at which the objects meet
        self.__penetration : jnp.ndarray = jnp.zeros(2) # for estimation, how much one object is "inside" the other
        self.__table : Table = Table


    def handle_pocketed(self) -> None:
        self.__ball.is_pocketed = True
        self.__table.handle_ball_pocketed(self.__ball)


    def handle_realistic_collision(self) -> None:
        if isinstance(self.__other_object, Ball):
            # equations RK4 collision balle-balle
            pass
        elif isinstance(self.__other_object, Table):
            # equations RK4 collision balle-table
            pass
        elif isinstance(self.__other_object, Pocket):
            self.handle_pocketed()


    def handle_fast_collision(self) -> None:
        if isinstance(self.__other_object, Ball):
            # equations Verlet collision balle-balle
            pass
        elif isinstance(self.__other_object, Table):
            # equations Verlet collision balle-table
            pass
        elif isinstance(self.__other_object, Pocket):
            self.handle_pocketed()


    def handle_collision(self) -> None:
        match SettingsManager.realism:
            case Realism.REALISTIC:
                self.handle_realistic_collision()
            case Realism.FAST:
                self.handle_fast_collision