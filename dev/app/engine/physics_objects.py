import numpy as np
from table import Table

class Ball:
    MASS = 0.165
    BALL_RADIUS = 0.057
    def __init__(self, number, ball_position) -> None:
        self.__number: int = number #number = index in list of colors -> 0 = white (cue ball), 8 = black (8-ball), etc.
        self.__position : np.ndarray = ball_position
        self.__velocity : np.ndarray = np.zeros(2)
        self.__angular_velocity : np.ndarray = np.zeros(2)
        self.__spin : float = 0
        self.__is_pocketed : bool = False

    @property
    def number(self):
        return self.__number
    
    @property
    def position(self):
        return self.__position
    
    @property
    def velocity(self):
        return self.__velocity
    
    @property
    def angular_velocity(self):
        return self.__angular_velocity
    
    @property
    def spin(self):
        return self.__spin
    
    @property
    def is_pocketed(self):
        return self.__is_pocketed
    
    def apply_force(self, force: np.ndarray) -> None:
        # équations de la force (transfert, conservation, énergie, etc.)
        pass

    def apply_spin(self, spin: np.ndarray) -> None:
        # équations de l'inertie, conservation du mouvement, etc.
        pass

    def apply_friction(self) -> None:
        # friction_coeff = Table().FRICTION_COEFF - besoin de statique et cinétique?
        # équations de l'amortissement
        pass

class Cue:
    def __init__(self) -> None:
        self.__force : float = 0
        self.__orientation : np.ndarray = np.zeros(2)
        self.__hit_offset : np.ndarray = np.zeros(2)

    @property
    def force(self):
        return self.__force
    
    @property
    def orientation(self):
        return self.__orientation
    
    def strike(ball : Ball):
        # handle the hit on the ball (apply_force, apply_spin, apply_friction) based on the force, orientation, hit_offset
        pass