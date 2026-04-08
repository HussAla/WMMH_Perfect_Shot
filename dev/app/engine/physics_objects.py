import numpy as np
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
    BLACK = auto


class Ball:
    MASS : Final[float] = 0.165
    BALL_RADIUS : Final[float] = 0.057
    GRAVITY : Final[float] = 9.81
    def __init__(self, ball_position) -> None:
        self._position : np.ndarray = ball_position
        self._velocity : np.ndarray = np.zeros(2)
        self._angular_velocity : np.ndarray = np.zeros(2)
        self._inertia : float = 0.0
        self._state : np.ndarray = np.concatenate([self._position, self._velocity, self._angular_velocity])
        self._is_moving : bool = False
        self._is_pocketed : bool = False
        self._is_draggable : bool = False

    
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
        return self._spin
    
    @spin.setter
    def spin(self, spin : float) -> None:
        self._spin = spin

    @property
    def inertia(self) -> float:
        self._inertia = 0.4 * self.MASS * self.BALL_RADIUS**2

    @property
    def state(self, state : np.ndarray) -> float:
        self._state = state
    
    @property
    def is_pocketed(self) -> bool:
        return self._is_pocketed
    
    @is_pocketed.setter
    def is_pocketed(self, boolean : bool) -> None:
        self._is_pocketed = boolean

    @property
    def is_draggable(self, boolean : bool) -> bool:
        self._is_draggable = boolean


    def calculate_forces(self, current_v: np.ndarray | None, current_w: np.ndarray | None, mu_s : float, mu_r : float) -> tuple[np.ndarray, np.ndarray]:
        """
        Returns the net force and torque on the ball.
        Force includes gravity, normal, drag, and Magnus.
        Torque includes spin-induced effects.
        """
        v = self._velocity if current_v is None else current_v
        w = self._angular_velocity if current_w is None else current_w
        
        g = self.GRAVITY

        v_relative = np.array([
            v[0] + self.BALL_RADIUS * w[1],
            v[1] - self.BALL_RADIUS * w[0]
        ])

        
        speed_rel = np.linalg.norm(v_relative)
        if speed_rel > 1e-3:
            # sliding state
            friction_scale = -mu_s * self.MASS * g
            force = friction_scale * (v_relative / speed_rel)

            # Torque calculation
            torque_x = -self.BALL_RADIUS * force[1]
            torque_y =  self.BALL_RADIUS * force[0]
            torque = np.array([torque_x, torque_y, 0.0])
            
        else:
            # rolling state
            v_speed = np.linalg.norm(v)
            if v_speed > 1e-3:
                friction_scale = -mu_r * self.MASS * g
                force = friction_scale * (v / v_speed)
                torque_x = -self.BALL_RADIUS * force[1]
                torque_y =  self.BALL_RADIUS * force[0]
                torque = np.array([torque_x, torque_y, 0.0])
            else:
                force = np.zeros(2)
                torque = np.zeros(3)

        return force, torque


    def to_dict(self) -> dict:
        ball_dict = {
            "position" : self.position.tolist(),
            "velocity" : self.velocity.tolist(),
            "angular_velocity" : self.angular_velocity.tolist(),
            "spin" : self.spin,
            "is_pocketed" : self.is_pocketed
        }
        return ball_dict
    
    @classmethod
    def from_dict(cls, data : dict) -> Ball:
        new_ball = cls(np.array(data["position"]))
        new_ball._velocity = np.array(data["velocity"])
        new_ball._angular_velocity = np.array(data["angular_velocity"])
        new_ball._spin = data["spin"]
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
        o_x, o_y = self.__orientation
        
        # Impulse magnitude
        J = self.__force
        
        # Linear Velocity 
        delta_v = np.array([J * o_x, J * o_y]) / ball.MASS # J = m * delta_v
        ball.velocity += delta_v
        ball._is_moving = True # Let the simulation know we started
        
        # Angular Velocity (Spin)
        hx = self.__hit_offset[0] # Right
        hz = self.__hit_offset[1] # Top
        delta_wx =  J * hz * o_y / ball._inertia
        delta_wy = -J * hz * o_x / ball._inertia
        delta_wz = -J * hx / ball._inertia
        
        ball.angular_velocity += np.array([delta_wx, delta_wy, delta_wz])