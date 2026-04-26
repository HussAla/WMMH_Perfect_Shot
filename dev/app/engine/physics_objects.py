import numpy as np
from typing import Final
from enum import Enum, auto
from PySide6.QtGui import QPixmap, QQuaternion, QVector3D

from shibokensupport import feature # type: ignore[import-not-found]
feature.set_selection(feature.snake_case | feature.true_property)
assert "snake_case" in feature.info() and "true_property" in feature.info()

class BallColor(Enum):
    YELLOW = auto()
    BLUE = auto()
    RED = auto()
    PURPLE = auto()
    ORANGE = auto()
    GREEN = auto()
    DARK_RED = auto()
    BLACK = auto()
    EMPTY = auto()

class BallStyle:
    SLOT_WIDTH: int = 162
    SLOT_HEIGHT: int = 101
    PADDING_1: int = 3
    PADDING_2: int = 18
    PADDING_Y: int = 23


    def __init__(self,ball_color: BallColor,is_striped: bool,sprite_sheet: QPixmap) -> None:
        super().__init__()
        

        self.__SPRITE_SHEET: QPixmap =  sprite_sheet
        self.__ball_color = ball_color
        self.__is_striped = is_striped

        if ball_color == BallColor.EMPTY:
            self.__is_striped = True # force the "stripes" for the empty slot


    # read-only
    @property
    def ball_color(self) -> BallColor:
        return self.__ball_color

    # read-only
    @property 
    def is_striped(self) -> bool:
        return self.__is_striped
    
    @property
    def number(self) -> int:
        return self.ball_color.value - 1 + (8 if self.__is_striped else 0) - (1 if self.ball_color == BallColor.EMPTY else 0)

    # read-only
    @property
    def slot_pixmap(self) -> QPixmap:
        # it should return a pixmap of its corresponding slot image
        row = self.number // 4 # the row of the sprite-sheet, from 0-3
        column = self.number % 4 # the current column ranging from 0-3

        # I know it is over complicated due to it having an asymetrical padding
        X = column * BallStyle.SLOT_WIDTH + np.floor(column/2) * BallStyle.PADDING_1 + round(column/3) * BallStyle.PADDING_2
        Y = row * BallStyle.SLOT_HEIGHT + BallStyle.PADDING_Y * row

        return self.__SPRITE_SHEET.copy(X,Y,BallStyle.SLOT_WIDTH,BallStyle.SLOT_HEIGHT)



class Ball:
    MASS : Final[float] = 0.165
    BALL_RADIUS : Final[float] = 0.0285
    INERTIA : Final[float] = (2/5) * MASS * (BALL_RADIUS**2) # how hard is it to change the spin (2/5*m*r^2)
    RESTITUTION_BALL : Final[float] = 0.95 # how much kinetic energy is preserved in a collision 
    # (1 = perfectly elastic (complete enrgy transfer) and 0 = all energy lost)
    RESTITUTION_WALL : Final[float] = 0.75
    MU_SLIDING : Final[float] = 0.2 # friction coeff between ball and cloth when sliding
    MU_ROLLING : Final[float] = 0.02 # friction coeff between ball and cloth when rolling
    MU_SPIN : Final[float] = 0.05 # friction coeff at ball-ball collision point
    GRAVITY : Final[float] = 9.82 # for normal force (N = m*g)
    LIMIT : Final[float] = 1e-5 # small value close to 0 -> 0 slip = just rolling, no sliding / speed close to 0 = stop moving (no vibrating)
    MAX_SHOT_SPEED : Final[float] = 15.0 # m/s

    def __init__(self, number, ball_position) -> None:
        self._number: int = number 
        self._position : np.ndarray = ball_position
        self._velocity : np.ndarray = np.zeros(2)
        self._angular_velocity : np.ndarray = np.zeros(2) # [0]: rolling spin (topspin, backspin) / [1]: sidespin, english
        self._hit_offset : float = 0.0
        self._is_pocketed : bool = False
        self._is_draggable : bool = False
        self._orientation : QQuaternion = QQuaternion()

    @property
    def number(self) -> int:
        return self._number
    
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
    def rolling_spin(self) -> float:
        return self._angular_velocity[0]

    @property
    def side_spin(self) -> float:
        return self._angular_velocity[1]
    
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
    def is_draggable(self) -> bool:
        return self._is_draggable
    
    @is_draggable.setter
    def is_draggable(self, boolean : bool) -> None:
        self._is_draggable = boolean

    @property
    def orientation(self) -> np.ndarray:
        return self._orientation


    def get_state(self) -> np.ndarray:
        return np.array([
            self._position[0],
            self._position[1],
            self._velocity[0],
            self._velocity[1],
            self._angular_velocity[0],
            self._angular_velocity[1]
        ])
    
    def set_state(self, state: np.ndarray) -> np.ndarray:
        self._position = state[0:2]
        self._velocity = state[2:4]
        self._angular_velocity = state[4:6]

    def _derivative(self, state: np.ndarray) -> np.ndarray:
        vx = state[2]
        vy = state[3]
        omega_rolling = state[4]
        omega_side = state[5]
        speed = np.sqrt(vx**2 + vy**2)

        if speed < self.LIMIT and abs(omega_rolling) < self.LIMIT and abs(omega_side) < self.LIMIT:
            return np.zeros(6)

        v_slip = speed - (omega_rolling * self.BALL_RADIUS)

        if abs(v_slip) > self.LIMIT: # Sliding
            ax = -self.MU_SLIDING * self.GRAVITY * (vx / speed) if speed > 0 else 0
            ay = -self.MU_SLIDING * self.GRAVITY * (vy / speed) if speed > 0 else 0

            d_omega_rolling = (5 / 2) * (self.MU_SLIDING * self.GRAVITY / self.BALL_RADIUS) * np.sign(v_slip)

        else: # Rolling
            ax = -self.MU_ROLLING * self.GRAVITY * (vx / speed) if speed > 0 else 0
            ay = -self.MU_ROLLING * self.GRAVITY * (vy / speed) if speed > 0 else 0
            d_omega_rolling = np.sqrt(ax**2 + ay**2) / self.BALL_RADIUS * -np.sign(omega_rolling)

        d_omega_side = -np.sign(omega_side) * self.MU_SLIDING * self.GRAVITY / self.BALL_RADIUS if abs(omega_side) > self.LIMIT else 0

        return np.array([vx, vy, ax, ay, d_omega_rolling, d_omega_side])
    

    def _rotate(self, dt: float):
        speed = np.linalg.norm(self._velocity)
        omega_rolling = self.angular_velocity[0]
        omega_side = self.angular_velocity[1]

        if speed > self.LIMIT or abs(omega_rolling) > self.LIMIT:
            vx, vy = self.velocity
            if speed > self.LIMIT:
                rolling_axis = QVector3D(-vy, vx, 0.0).normalized() 
            else:
                rolling_axis = QVector3D(0.0, 0.0, 0.0)

            rolling_angle = np.degrees(omega_rolling * dt / self.BALL_RADIUS)
            delta_rolling = QQuaternion.from_axis_and_angle(rolling_axis, rolling_angle)
        else:
            delta_rolling = QQuaternion()

        if abs(omega_side) > self.LIMIT:
            side_axis = QVector3D(0.0, 0.0, 1.0)
            side_angle = np.degrees(omega_side * dt)
            delta_side = QQuaternion.from_axis_and_angle(side_axis, side_angle)
        else:
            delta_side = QQuaternion()
        
        self._orientation = delta_side * delta_rolling * self._orientation
     

    def _rk4_step(self, dt: float) -> np.ndarray:
        state = self.get_state()
        k1 = self._derivative(state)
        k2 = self._derivative(state + dt/2 * k1)
        k3 = self._derivative(state + dt/2 * k2)
        k4 = self._derivative(state + dt * k3)
        self.set_state(state + (dt/6) * (k1 + 2*k2 + 2*k3 + k4))
        self._rotate(dt)


    def apply_friction(self, dt: float) -> None:
        self._rk4_step(dt)
    

    def apply_force(self, impulse: float, direction: np.ndarray) -> None:
        self.velocity += (impulse / self.MASS) * direction


    def apply_spin(self, hit_offset: np.ndarray, impulse: float) -> None:
        self.angular_velocity[0] += (hit_offset[1] * impulse) / self.INERTIA
        self.angular_velocity[1] += (-hit_offset[0] * impulse) / self.INERTIA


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
        new_ball = cls(data["number"], np.array(data["position"]))
        new_ball._velocity = np.array(data["velocity"])
        new_ball._angular_velocity = np.array(data["angular_velocity"])
        new_ball._hit_offset = data["spin"]
        new_ball._is_pocketed = data["is_pocketed"]

        return new_ball



class Cue: 
    def __init__(self) -> None:
        self.__power : float = 0.0 # from power bar
        self.__orientation : np.ndarray = np.zeros(2) # from aiming (turning the cue)
        self.__hit_offset : np.ndarray = np.zeros(2) # from spin setter (ball with red dot)

    @property
    def power(self) -> float:
        return self.__power
    
    @power.setter
    def power(self, value: float) -> None:
        self.__power = value
        
    @property
    def orientation(self) -> np.ndarray:
        return self.__orientation
        
    @orientation.setter
    def orientation(self, value: np.ndarray) -> None:
        self.__orientation = value
    
    @property
    def hit_offset(self) -> np.ndarray:
        return self.__hit_offset
        
    @hit_offset.setter
    def hit_offset(self, value: np.ndarray) -> None:
        self.__hit_offset = value
    
    def strike(self, ball : Ball):
        direction = self.__orientation / np.linalg.norm(self.__orientation)
        ball.apply_force(self.power, direction)
        ball.apply_spin(self.hit_offset, self.power)