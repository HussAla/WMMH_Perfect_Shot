import jax.numpy as jnp
from typing import Final

class Ball:
    MASS : Final[float] = 0.165
    BALL_RADIUS : Final[float] = 0.057
    def __init__(self, number, ball_position) -> None:
        self._number: int = number # number = colors -> 0 = white (cue ball), 8 = black (8-ball), etc.
        self._position : jnp.ndarray = ball_position
        self._velocity : jnp.ndarray = jnp.zeros(2)
        self._angular_velocity : jnp.ndarray = jnp.zeros(2)
        self._spin : float = 0.0
        self._is_pocketed : bool = False

    @property
    def number(self):
        return self._number
    
    @property
    def position(self):
        return self._position
    
    @position.setter
    def position(self, pos : jnp.ndarray) -> None:
        self.position = pos
    
    @property
    def velocity(self):
        return self._velocity
    
    @velocity.setter
    def velocity(self, velocity : jnp.ndarray) -> None:
        self.velocity = velocity
    
    @property
    def angular_velocity(self):
        return self._angular_velocity
    
    @angular_velocity.setter
    def angular_velocity(self, ang_velocity : jnp.ndarray) -> None:
        self.angular_velocity = ang_velocity
    
    @property
    def spin(self):
        return self._spin
    
    @property
    def is_pocketed(self):
        return self._is_pocketed
    
    @is_pocketed.setter
    def is_pocketed(self, bool : bool) -> None:
        self.is_pocketed = bool
    
    def apply_force(self, force: jnp.ndarray) -> None:
        # équations de la force (transfert, conservation, énergie, etc.)
        pass

    def apply_spin(self, spin: jnp.ndarray) -> None:
        # équations de l'inertie, conservation du mouvement, etc.
        pass

    def apply_friction(self, friction_coeff : float) -> None:
        # friction_coeff - besoin de statique et cinétique?
        # équations de l'amortissement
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
        new_ball = cls()
        new_ball._number = data["number"]
        new_ball._position = jnp.array(data["position"])
        new_ball._velocity = jnp.array(data["velocity"])
        new_ball._angular_velocity = jnp.array(data["angular_velocity"])
        new_ball._spin = data["spin"]
        new_ball._is_pocketed = data["is_pocketed"]

        return new_ball

class Cue:
    def __init__(self) -> None:
        self.__force : float = 0.0
        self.__orientation : jnp.ndarray = jnp.zeros(2)
        self.__hit_offset : jnp.ndarray = jnp.zeros(2)

    @property
    def force(self):
        return self.__force
    
    @property
    def orientation(self):
        return self.__orientation
    
    def strike(self, ball : Ball):
        # handle the hit on the ball (apply_force, apply_spin, apply_friction) based on the force, orientation, hit_offset
        pass