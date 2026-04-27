from enum import Enum, auto
from typing import Final

import numpy as np
from numpy import cos, floor, pi, sin
from PySide6.QtCore import Property, QObject, QPoint, QPointF, QTimer, Signal, Slot
from PySide6.QtGui import QPainter, QPixmap, QVector3D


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
        # it should return a pixmap of its corresponding slot image
        row = self.number // 4  # the row of the sprite-sheet, from 0-3
        column = self.number % 4  # the current column ranging from 0-3

        # I know it is over complicated due to it having an asymetrical padding
        X = (
            column * BallStyle.SLOT_WIDTH
            + floor(column / 2) * BallStyle.PADDING_1
            + round(column / 3) * BallStyle.PADDING_2
        )
        Y = row * BallStyle.SLOT_HEIGHT + BallStyle.PADDING_Y * row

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
    onPositionChanged: Signal = Signal()
    MASS: Final[float] = 0.165
    BALL_RADIUS: Final[float] = 0.057

    def __init__(self, ball_position, ball_style: BallStyle):
        self._position: np.ndarray = ball_position
        self._velocity: np.ndarray = np.zeros(2)
        self._angular_velocity: np.ndarray = np.zeros(2)
        self._hit_offset: float = 0.0
        self._is_pocketed: bool = False
        self._is_draggable: bool = False
        self._ball_style = ball_style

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
    def spin(self) -> float:
        return self._hit_offset

    @spin.setter
    def spin(self, spin: float) -> None:
        self._hit_offset = spin

    @property
    def is_pocketed(self) -> bool:
        return self._is_pocketed

    @is_pocketed.setter
    def is_pocketed(self, boolean: bool) -> None:
        self._is_pocketed = boolean

    @property
    def is_draggable(self) -> bool:
        return self._is_draggable

    def apply_force(self, force: float) -> None:
        # force, energie, transfer, conservation, etc
        pass

    def apply_spin(self, hit_offset: QPoint) -> None:
        # spin based on hit offset, spin amount, etc.
        pass

    def apply_friction(self, friction_coeff: float) -> None:
        # friction from table (need cinetic and static? 2 coeffs?)
        pass

    def to_dict(self) -> dict:
        ball_dict = {
            "position": self.position.tolist(),
            "velocity": self.velocity.tolist(),
            "angular_velocity": self.angular_velocity.tolist(),
            "spin": self.spin,
            "is_pocketed": self.is_pocketed,
        }
        return ball_dict

    @classmethod
    def from_dict(cls, data: dict) -> "QBall":
        new_ball = cls.__new__(cls)
        new_ball._velocity = np.array(data["velocity"])
        new_ball._angular_velocity = np.array(data["angular_velocity"])
        new_ball._hit_offset = data["spin"]
        new_ball._is_pocketed = data["is_pocketed"]

        return new_ball


class QCue(QObject):
    onOrientationChanged: Signal = Signal(float)

    def __init__(self, parent: QObject) -> None:
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        self.__force: float = 0.0  # normalized floating point number [0-1]
        self.__orientation: float = 30.0  # changed the orientation from 2D to 1D
        self.__pivot_point = QPoint(
            300, 300
        )  # the position of the cue around which it rotates/spin

    # properties

    @property
    def pivot_point(self) -> QPoint:
        return self.__pivot_point

    @pivot_point.setter
    def pivot_point(self, value: QPoint):
        self.__pivot_point = value

    @property
    def force(self):
        return self.__force  # with the bar gauge

    @property
    def orientation(self):
        return self.__orientation

    @Slot()
    def set_orientation(self, value: float):
        self.__orientation = value
        self.onOrientationChanged.emit(value)

    def strike(self, ball: QBall):
        ball.apply_force(self.force)
        ball.apply_spin(self.__pivot_point)
