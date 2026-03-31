import jax.numpy as jnp
from typing import Final
from enum import Enum, auto

class BallColors(Enum):
    WHITE = auto
    YELLOW = auto
    TEAL = auto
    RED = auto
    PURPLE = auto
    ORANGE = auto
    GREEN = auto
    BROWN = auto
    BLACk = auto


class Ball:
    MASS : Final[float] = 0.165
    BALL_RADIUS : Final[float] = 0.057
    def __init__(self, number, ball_position) -> None:
        self._number: int = number 
        self._position : jnp.ndarray = ball_position
        self._velocity : jnp.ndarray = jnp.zeros(2)
        self._angular_velocity : jnp.ndarray = jnp.zeros(2)
        self._hit_offset : float = 0.0
        self._is_pocketed : bool = False
        self._is_draggable : bool = False
        self._is_striped : bool = self._number >= 9

    @property
    def number(self) -> int:
        return self._number
    
    @property
    def position(self) -> jnp.ndarray:
        return self._position
    
    @position.setter
    def position(self, pos : jnp.ndarray) -> None:
        self._position = pos
    
    @property
    def velocity(self) -> jnp.ndarray:
        return self._velocity
    
    @velocity.setter
    def velocity(self, velocity : jnp.ndarray) -> None:
        self._velocity = velocity
    
    @property
    def angular_velocity(self) -> jnp.ndarray:
        return self._angular_velocity
    
    @angular_velocity.setter
    def angular_velocity(self, ang_velocity : jnp.ndarray) -> None:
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

    @property
    def is_striped(self, boolean : bool) -> bool:
        self._is_striped = boolean
    
    def apply_force(self, force: jnp.ndarray) -> None:
        # force, energie, transfer, conservation, etc
        pass

    def apply_spin(self, hit_offset: jnp.ndarray) -> None:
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
    def from_dict(cls, data : dict) -> Ball:
        new_ball = cls(data["number"], jnp.array(data["position"]))
        new_ball._velocity = jnp.array(data["velocity"])
        new_ball._angular_velocity = jnp.array(data["angular_velocity"])
        new_ball._hit_offset = data["spin"]
        new_ball._is_pocketed = data["is_pocketed"]

        return new_ball

class Cue: 
    def __init__(self) -> None:
        self.__force : float = 0.0
        self.__orientation : jnp.ndarray = jnp.zeros(2)
        self.__hit_offset : jnp.ndarray = jnp.zeros(2)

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