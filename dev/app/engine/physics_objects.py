import re
import jax.numpy as np
from typing import Final
from enum import Enum, auto

class BallColor(Enum):
    WHITE = "white"
    YELLOW = "yellow"
    TEAL = "teal"
    RED = "red"
    PURPLE = "purple"
    ORANGE = "orange"
    GREEN = "green"
    BROWN = "brown"
    BLACK = "black"

    def __str__(self) -> str:
        return self.value


class BallStyle:
    def __init__(self,ball_color: BallColor,is_striped: bool) -> None:
        super().__init__()

        self.__ball_color = ball_color
        self.__is_striped = is_striped

    # read-only
    @property
    def ball_color(self) -> BallColor:
        return self.__ball_color

    # read-only
    @property 
    def is_striped(self) -> bool:
        return self.__is_striped
        
    # read-only
    @property
    def image(self) -> str:
        return f":/ball_color_{self.ball_color}"
    


class Ball:
    MASS : Final[float] = 0.165
    BALL_RADIUS : Final[float] = 0.057
    def __init__(self, ball_position, ball_style: BallStyle):
        self._position : np.ndarray = ball_position
        self._velocity : np.ndarray = np.zeros(2)
        self._angular_velocity : np.ndarray = np.zeros(2)
        self._hit_offset : float = 0.0
        self._is_pocketed : bool = False
        self._is_draggable : bool = False
        self._ball_style = ball_style


    @property
    def ball_color(self) -> BallColor:
        return self._ball_style.ball_color
    
    @property
    def position(self) -> np.ndarray:
        return self._position
    
    @position.setter
    def position(self, pos : np.ndarray) -> None:
        self._position = pos
    
    @property
    def velocity(self) -> np.ndarray:
        return self._velocity
    
    @velocity.setter
    def velocity(self, velocity : np.ndarray) -> None:
        self._velocity = velocity
    
    @property
    def angular_velocity(self) -> np.ndarray:
        return self._angular_velocity
    
    @angular_velocity.setter
    def angular_velocity(self, ang_velocity : np.ndarray) -> None:
        self._angular_velocity = ang_velocity
    
    @property
    def spin(self) -> float:
        return self._hit_offset
    
    @spin.setter
    def spin(self, spin : float) -> None:
        self._hit_offset = spin
    
    @property
    def is_pocketed(self) -> bool:
        return self._is_pocketed
    
    @is_pocketed.setter
    def is_pocketed(self, boolean : bool) -> None:
        self._is_pocketed = boolean

    @property
    def is_draggable(self, boolean : bool) -> bool:
        self._is_draggable = boolean

    def apply_force(self, force: np.ndarray) -> None:
        # force, energie, transfer, conservation, etc
        pass

    def apply_spin(self, hit_offset: np.ndarray) -> None:
        # spin based on hit offset, spin amount, etc.
        pass

    def apply_friction(self, friction_coeff : float) -> None:
        # friction from table (need cinetic and static? 2 coeffs?)
        pass

    def to_dict(self) -> dict:
        ball_dict = {
            "number" : self.number,
            "position" : self.position.tolist(),
            "velocity" : self.velocity.tolist(),
            "angular_velocity" : self.angular_velocity.tolist(),
            "spin" : self.spin,
            "is_pocketed" : self.is_pocketed
        }
        return ball_dict
    
    @classmethod
    def from_dict(cls, data : dict) -> "Ball":
        new_ball = cls(data["number"], np.array(data["position"]))
        new_ball._velocity = np.array(data["velocity"])
        new_ball._angular_velocity = np.array(data["angular_velocity"])
        new_ball._hit_offset = data["spin"]
        new_ball._is_pocketed = data["is_pocketed"]

        return new_ball

class Cue: 
    def __init__(self) -> None:
        self.__force : float = 0.0
        self.__orientation : np.ndarray = np.zeros(2)
        self.__hit_offset : np.ndarray = np.zeros(2)

    @property
    def force(self):
        return self.__force # with the bar gauge
    
    @property
    def orientation(self):
        return self.__orientation
    
    @property
    def hit_offset(self):
        return self.__hit_offset
    
    def strike(self, ball : Ball):
        ball.apply_force(self.force)
        ball.apply_spin(self.hit_offset)
