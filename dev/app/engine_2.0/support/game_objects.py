import numpy as np
from typing import Final
from support.physics_utils import BALL_MASS, BALL_RADIUS, GRAVITY, MU_KINETIC, MU_ROLLING

class Ball:
    MASS: Final[float] = BALL_MASS
    RADIUS: Final[float] = BALL_RADIUS

    def __init__(self, number, ball_position) -> None:
        self._number: int = number
        self._position: np.ndarray = ball_position
        self._velocity: np.ndarray = np.zeros(2)
        self._angular_velocity: np.ndarray = np.zeros(3)
        self._spin: float = 0.0
        self._inertia: float =  (2/5) * self.MASS * self.RADIUS**2
        self._state: np.ndarray = np.concatenate([self._position, self._velocity, self._angular_velocity])
        self._is_moving: bool = False
        self._is_pocketed: bool = False

    @property
    def velocity(self): return self._velocity
    
    @velocity.setter
    def velocity(self, v: np.ndarray) -> None: self._velocity = v

    @property
    def angular_velocity(self): return self._angular_velocity
    
    @angular_velocity.setter
    def angular_velocity(self, v: np.ndarray) -> None: self._angular_velocity = v

    def apply_force(self, force: np.ndarray) -> None: pass
    def apply_spin(self, spin: np.ndarray) -> None: pass


    def calculate_forces(self, current_v: np.ndarray , current_w: np.ndarray ) -> tuple[np.ndarray, np.ndarray]:
        """
        Returns the net force and torque on the ball.
        Force includes gravity, normal, drag, and Magnus.
        Torque includes spin-induced effects.
        """
        v = self._velocity if current_v is None else current_v
        w = self._angular_velocity if current_w is None else current_w
        
        g = GRAVITY
        mu_s = MU_KINETIC
        mu_r = MU_ROLLING  

        v_relative = np.array([
            v[0] + BALL_RADIUS * w[1],
            v[1] - BALL_RADIUS * w[0]
        ])

        
        speed_rel = np.linalg.norm(v_relative)
        if speed_rel > 1e-3:
            # sliding state
            friction_scale = -mu_s * self.MASS * g
            force = friction_scale * (v_relative / speed_rel)

            # Torque calculation
            torque_x = -BALL_RADIUS * force[1]
            torque_y =  BALL_RADIUS * force[0]
            torque = np.array([torque_x, torque_y, 0.0])
            
        else:
            # rolling state
            v_speed = np.linalg.norm(v)
            if v_speed > 1e-3:
                friction_scale = -mu_r * self.MASS * g
                force = friction_scale * (v / v_speed)
                torque_x = -BALL_RADIUS * force[1]
                torque_y =  BALL_RADIUS * force[0]
                torque = np.array([torque_x, torque_y, 0.0])
            else:
                force = np.zeros(2)
                torque = np.zeros(3)

        return force, torque

    def to_dict(self) -> dict: 
        return {
            "number": self._number,
            "position": self._position.tolist(),
            "velocity": self._velocity.tolist(),
            "angular_velocity": self._angular_velocity.tolist(),
            "spin": self._spin,
            "is_pocketed": self._is_pocketed
        }
    
class Wall:
    def __init__(self, start: np.ndarray, end: np.ndarray) -> None:
        self._start = start
        self._end = end
        
        # Calculate normal
        d = end - start
        if np.linalg.norm(d) > 0:
            n = np.array([-d[1], d[0]])
            self._normal = n / np.linalg.norm(n)
        else:
            self._normal = np.zeros(2)

class pocket:
    def __init__(self, position: np.ndarray) -> None:
        self._position = position
        self._radius = 0.115 

class Table: 
    def __init__(self) -> None:
        self._width = 2.74
        self._height = 1.37
        self._balls: list[Ball] = []

        self._wall_segments = [
            Wall(np.array([0, 0]), np.array([self._width, 0])),  # Top
            Wall(np.array([self._width, 0]), np.array([self._width, self._height])),  # Right
            Wall(np.array([self._width, self._height]), np.array([0, self._height])),  # Bottom
            Wall(np.array([0, self._height]), np.array([0, 0]))   # Left
        ]

        self._pockets = [
            pocket(np.array([0, 0])),  # Top-Left
            pocket(np.array([self._width / 2, 0])),  # Top-Center
            pocket(np.array([self._width, 0])),  # Top-Right
            pocket(np.array([0, self._height])),  # Bottom-Left
            pocket(np.array([self._width / 2, self._height])),  # Bottom-Center
            pocket(np.array([self._width, self._height]))   # Bottom-Right
        ]

    def handle_ball_pocketed(self, ball: Ball) -> None: 
        ball._is_pocketed = True

class Cue:
    def __init__(self) -> None:
        self.__force: float = 0.0
        self.__orientation: np.ndarray = np.zeros(2)
        self.__hit_offset: np.ndarray = np.zeros(2)

    def set_shot_params(self, force: float, orientation: np.ndarray, hit_offset: np.ndarray) -> None:
        """
        Configures the impending strike.
        orientation: 2D vector for cue direction (should be normalized)
        hit_offset: 2D vector mapping [x_offset, z_offset] relative to center
        """
        self.__force = force
        self.__orientation = orientation
        self.__hit_offset = hit_offset

    def strike(self, ball: Ball):
        """
        Applies linear and angular impulse to the ball based on cue strike.
        """
        # Direction of strike
        ox, oy = self.__orientation
        
        # Impulse magnitude
        J = self.__force
        
        # Linear Velocity 
        delta_v = np.array([J * ox, J * oy]) / ball.MASS # J = m * delta_v
        ball.velocity += delta_v
        ball._is_moving = True # Let the simulation know we started
        
        # Angular Velocity (Spin)
        hx = self.__hit_offset[0] # Right
        hz = self.__hit_offset[1] # Top
        delta_wx =  J * hz * oy / ball._inertia
        delta_wy = -J * hz * ox / ball._inertia
        delta_wz = -J * hx / ball._inertia
        
        ball.angular_velocity += np.array([delta_wx, delta_wy, delta_wz])