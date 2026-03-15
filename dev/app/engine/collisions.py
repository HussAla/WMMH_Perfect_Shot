import numpy as np
from physics_objects import Ball, Cue
from table import Table, Pocket


class Collision:
    def __init__(self) -> None:
        self.__ball : Ball = Ball(0, np.ndarray[(0, 0)])
        self.__other_object : object = None
        self.__collision_point : np.ndarray = np.zeros # point hit on the ball by the cue
        self.__orientation : np.ndarray = np.zeros # angle at which the objects meet
        self.__penetration : np.ndarray = np.zeros # for estimation, how much one object is "inside" the other
        self.__table : Table = Table

    def handle_collision(self) -> None:
        if isinstance(self.__other_object, Ball):
            # equation de collision entre 2 balles
            pass
        elif isinstance(self.__other_object, Table):
            # equation de collision entre la balle et le mur (prends juste la position et l'angle de la collision sur la balle (pas sur la table)(?))
            pass
        elif isinstance(self.__other_object, Pocket):
            self.__ball.is_pocketed = True
            self.__table.ball_pocketed(self.__ball)