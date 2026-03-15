import numpy as np
from physics_objects import Ball, Cue

class Pocket:
    POCKET_RADIUS : float = 0.0 # ??? look at graph of dimensions -> pocket mouth != pocket radius, corner pocket != side pocket
    def __init__(self) -> None:
        self.__pocket_position : np.ndarray = np.zeros # better to have a pocket_number which is an index in a list of positions?

    @property
    def pocket_position(self):
        return self.__pocket_position
    

class Table:
    FRICTION_COEFF = 1.0 # pas vraie valeur -> voir document Dr. Dave Pool pour vraies constantes physiques
    def __init__(self)  -> None:
        self.__width : float = 200 # 2:1 ratio of width:height
        self.__height : float = 100
        self.__balls : list[Ball] = []
        self.__pockets : list[Pocket] = []

    def ball_pocketed(self, ball : Ball) -> None:
        if ball.number == 0:
            # faire revenir la cue ball??? 
            ball.position = np.ndarray[(0, 0)] #???
        elif ball.number == 8:
            # fin de la partie (?)
            # à gérer dans game?
            pass
        else:
            ball.is_pocketed = True # encore utile?
            self.__balls.pop(ball.number)