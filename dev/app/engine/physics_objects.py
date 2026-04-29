from enum import Enum, auto
from typing import Final

import numpy as np
from numpy import cos, floor, pi, sin
from PySide6.QtCore import Property, QObject, QPoint, QPointF, QTimer, Signal, Slot
from PySide6.QtGui import QPainter, QPixmap, QVector3D, QQuaternion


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

    def __init__(
        self,
        ball_color: BallColor,
        is_striped: bool,
        sprite_sheet: QPixmap | None = None,
    ) -> None:
        super().__init__()

        self.__SPRITE_SHEET: QPixmap | None = sprite_sheet
        self.__ball_color = ball_color
        self.__is_striped = is_striped

        if ball_color == BallColor.EMPTY:
            self.__is_striped = True  # force the "stripes" for the empty slot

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
        return (
            self.ball_color.value
            - 1
            + (8 if self.__is_striped else 0)
            - (1 if self.ball_color == BallColor.EMPTY else 0)
        )

    # read-only
    @property
    def slot_pixmap(self) -> QPixmap:
        if self.__SPRITE_SHEET is None:
            return QPixmap()
        # it should return a pixmap of its corresponding slot image
        row = self.number // 4  # the row of the sprite-sheet, from 0-3
        column = self.number % 4  # the current column ranging from 0-3

        # I know it is over complicated due to it having an asymetrical padding
        X = int(
            column * BallStyle.SLOT_WIDTH
            + floor(column / 2) * BallStyle.PADDING_1
            + round(column / 3) * BallStyle.PADDING_2
        )
        Y = int(row * BallStyle.SLOT_HEIGHT + BallStyle.PADDING_Y * row)

        return self.__SPRITE_SHEET.copy(
            X, Y, BallStyle.SLOT_WIDTH, BallStyle.SLOT_HEIGHT
        )


class QCamera(QObject):
    onPositionChanged: Signal = Signal(QVector3D)
    onRotationChanged: Signal = Signal(QVector3D)

    def __init__(self, parent: QObject):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        # initial transforms
        self.__position = QVector3D(0, 2.5, 0)
        self.__rotation = QVector3D(270, 0, 0)  # order : ZXY

    @Property(QVector3D, notify=onRotationChanged)
    def rotation(self) -> QVector3D:  # pyright: ignore
        return self.__rotation

    @rotation.setter
    def rotation(self, value: QVector3D) -> None:
        if self.__rotation == value:
            return
        self.__rotation = value
        self.onRotationChanged.emit(value)

    @Property(QVector3D, notify=onPositionChanged)
    def position(self) -> QVector3D:  # pyright: ignore
        return self.__position

    @position.setter
    def position(self, value: QVector3D) -> None:
        if self.__position == value:
            return

        self.__position = value
        self.onPositionChanged.emit(value)


class Ball(QObject):
    onPositionChanged : Signal = Signal(object)
    MASS : Final[float] = 0.165
    BALL_RADIUS : Final[float] = 0.0285
    RESTITUTION_BALL : Final[float] = 0.95 # how much kinetic energy is preserved in a collision 
    # (1 = perfectly elastic (complete enrgy transfer) and 0 = all energy lost)
    RESTITUTION_WALL : Final[float] = 0.85
    INERTIA : Final[float] = (2/5) * MASS * (BALL_RADIUS*2) # how hard is it to change the spin (2/5mr^2)
    MU_SLIDING : Final[float] = 0.2 # friction coeff between ball and cloth when sliding
    MU_ROLLING : Final[float] = 0.02 # friction coeff between ball and cloth when rolling
    GRAVITY : Final[float] = 9.82 # for normal force (N = mg)
    LIMIT : Final[float] = 1e-5 # small value close to 0 -> 0 slip = just rolling, no sliding / speed close to 0 = stop moving (no vibrating)
    MAX_SHOT_SPEED : Final[float] = 5.0 # m/s

    def __init__(self, ball_position, ball_style : BallStyle, parent = None) -> None:
        super().__init__(parent)
        self._position : np.ndarray = ball_position
        self._velocity : np.ndarray = np.zeros(2)
        self._angular_velocity : np.ndarray = np.zeros(3) # (roll (x), roll (y), spin (z))
        self._is_pocketed : bool = False
        self._is_draggable : bool = False
        self._is_moving : bool = False
        self._orientation : QQuaternion = QQuaternion()
        self._ball_style : BallStyle = ball_style

    @property
    def ball_color(self) -> BallColor:
        return self._ball_style.ball_color

    @property
    def position(self) -> np.ndarray:
        return self._position

    @position.setter
    def position(self, pos: np.ndarray) -> None:
        self._position = pos
        self.onPositionChanged.emit(self._position)

    @property
    def velocity(self) -> np.ndarray:
        return self._velocity

    @velocity.setter
    def velocity(self, velocity: np.ndarray) -> None:
        self._velocity = velocity

    @property
    def angular_velocity(self) -> np.ndarray:
        return self._angular_velocity

    @angular_velocity.setter
    def angular_velocity(self, ang_velocity: np.ndarray) -> None:
        self._angular_velocity = ang_velocity
    
    @property
    def is_pocketed(self) -> bool:
        return self._is_pocketed

    @is_pocketed.setter
    def is_pocketed(self, boolean: bool) -> None:
        self._is_pocketed = boolean

    @property
    def is_draggable(self) -> bool:
        return self._is_draggable
    
    @is_draggable.setter
    def is_draggable(self, boolean : bool) -> None:
        self._is_draggable = boolean

    @property
    def is_moving(self) -> bool:
        return self._is_moving
    
    @is_moving.setter
    def is_moving(self, boolean : bool) -> None:
        self._is_moving = boolean

    @property
    def orientation(self) -> QQuaternion:
        return self._orientation
    
    @orientation.setter
    def orientation(self, quaternion : QQuaternion) -> None:
        self._orientation = quaternion

    def _rotate(self, dt: float):
        omega_mag = np.linalg.norm(self.angular_velocity)
        if omega_mag > self.LIMIT:
            axis = QVector3D(self.angular_velocity[0], self.angular_velocity[1], self.angular_velocity[2]).normalized()
            angle = np.degrees(omega_mag * dt)
            delta_rotation = QQuaternion.from_axis_and_angle(axis, angle)
            self.orientation = delta_rotation * self.orientation


    def compute_friction(self, v: np.ndarray, omega: np.ndarray):
        v_contact = v + np.array([-omega[1] * self.BALL_RADIUS, omega[0] * self.BALL_RADIUS])
        slip_speed = np.linalg.norm(v_contact)
        normal = self.MASS * self.GRAVITY

        if slip_speed > self.LIMIT: # Sliding
            force = -(v_contact / slip_speed) * self.MU_SLIDING * normal

        else: # Rolling
            v_norm = np.linalg.norm(v)
            direction = -v / v_norm if v_norm > self.LIMIT else np.zeros(2)
            force = direction * self.MU_ROLLING * normal

        torque = np.array([self.BALL_RADIUS * force[1], -self.BALL_RADIUS * force[0], -np.sign(omega[2]) * 0.01 * normal * self.BALL_RADIUS]) # Rotational force
        return force, torque


    def to_dict(self) -> dict:
        ball_dict = {
            "position" : self.position.tolist(),
            "velocity" : self.velocity.tolist(),
            "angular_velocity" : self.angular_velocity.tolist(),
            "orientation" : [self.orientation.scalar(), self.orientation.x(), self.orientation.y(), self.orientation.z()],
            "is_pocketed" : self.is_pocketed,
            "is_draggable" : self.is_draggable,
            "is_moving" : self.is_moving,
            "ball_style" : self._ball_style
        }
        return ball_dict
    

    @classmethod
    def from_dict(cls, data : dict) -> Ball:
        new_ball = cls(np.array(data["position"]), data["ball_style"])
        new_ball.velocity = np.array(data["velocity"])
        new_ball.angular_velocity = np.array(data["angular_velocity"])
        quaternion = data["orientation"]
        new_ball.orientation = QQuaternion(quaternion[0], quaternion[1], quaternion[2], quaternion[3])
        new_ball.is_pocketed = data["is_pocketed"]
        new_ball.is_draggable = data["is_draggable"]
        new_ball.is_moving = data["is_moving"]

        return new_ball



class Cue: 
    def __init__(self) -> None:
        self.power : float = 0.0 # from power bar
        self.orientation : np.ndarray = np.array([1.0, 0.0]) # from aiming (turning the cue)
        self.hit_offset : np.ndarray = np.zeros(2) # from spin setter (ball with red dot)
    
    def strike(self, ball : Ball):
        speed = min(self.power, Ball.MAX_SHOT_SPEED)
        target_velocity = self.orientation * speed
        ball.velocity = target_velocity
        hx, hz = self.hit_offset
        impulse_mag = self.power * Ball.MASS
        torque = np.array([hz * Ball.BALL_RADIUS * impulse_mag * -self.orientation[1], 
                           hz * Ball.BALL_RADIUS * impulse_mag * self.orientation[0], 
                           hx * Ball.BALL_RADIUS * impulse_mag])
        ball.angular_velocity += torque / Ball.INERTIA
        ball.is_moving = True

    def to_dict(self) -> dict:
        cue_dict = {
            "power" : self.power,
            "orientation" : self.orientation.tolist(),
            "hit_offset" : self.hit_offset.tolist()
        }

        return cue_dict
    
    @classmethod
    def from_dict(cls, data: dict) -> Cue:
        new_cue = cls()
        new_cue.power = data["power"]
        new_cue.orientation = np.array(data["orientation"])
        new_cue.hit_offset = np.array(data["hit_offset"])

        return new_cue