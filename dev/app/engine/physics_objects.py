from PySide6.QtCore import QObject, QPoint, QPointF, Signal, Slot
from PySide6.QtGui import QPainter, QPixmap
import jax.numpy as np
from typing import Final
from enum import Enum, auto

from numpy import cos, floor, pi, sin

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
        X = column * BallStyle.SLOT_WIDTH + floor(column/2) * BallStyle.PADDING_1 + round(column/3) * BallStyle.PADDING_2
        Y = row * BallStyle.SLOT_HEIGHT + BallStyle.PADDING_Y * row

        return self.__SPRITE_SHEET.copy(X,Y,BallStyle.SLOT_WIDTH,BallStyle.SLOT_HEIGHT)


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
    def from_dict(cls, data : dict) -> "Ball":
        new_ball = cls.__new__(cls)
        new_ball._velocity = np.array(data["velocity"])
        new_ball._angular_velocity = np.array(data["angular_velocity"])
        new_ball._spin = data["spin"]
        new_ball._is_pocketed = data["is_pocketed"]

        return new_ball

class QCue(QObject): 
    onOrientationChanged: Signal = Signal(float)


    def __init__(self,parent: QObject) -> None:
        super().__init__(parent)
        self.__force : float = 0.0 # normalized floating point number [0-1]
        self.__orientation : float = 30.0 # changed the orientation from 2D to 1D
        self.__pivot_point = QPoint(300,300) # the position of the cue around which it rotates/spin
        self.__visible = True
        self.__cue_pm = QPixmap(":/cue")
    
    # properties

    @property
    def pivot_point(self) -> QPoint:
        return self.__pivot_point

    @pivot_point.setter
    def pivot_point(self, value: QPoint):
        self.__pivot_point = value

    @property
    def force(self):
        return self.__force # with the bar gauge
    
    @property
    def orientation(self):
        return self.__orientation

    @Slot()
    def set_orientation(self,value: float):
        self.__orientation = value
        self.onOrientationChanged.emit(value)
    
    def draw(self,painter: QPainter):
        # draws the cue when needed
        if not self.__visible:
            return

        painter.save()
        painter.draw_rect(self.__pivot_point.x(),self.__pivot_point.y(),20,20)
        painter.translate(self.pivot_point)
        painter.rotate(self.orientation)
        painter.translate(-self.__cue_pm.width(),-self.__cue_pm.height()/2)
        painter.draw_pixmap(0,0,self.__cue_pm)
        painter.restore()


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