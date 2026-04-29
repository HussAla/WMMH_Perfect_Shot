from enum import Enum, auto
from typing import TYPE_CHECKING, Final, cast, override

import numpy as np
from numpy import floor
from PySide6.QtCore import (
    Property,
    QEvent,
    QObject,
    QPoint,
    QPointF,
    QTimer,
    Signal,
    Slot,
)
from PySide6.QtGui import QCursor, QMouseEvent, QPainter, QPixmap, QVector3D

if TYPE_CHECKING:
    from widgets.objects.game_overlay import QGame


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

    MAX_HORIZONTAL_ANGLE = 2
    MAX_VERTICAL_ANGLE = 1

    def __init__(self, parent: "QGame"):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        # initial transforms
        self.__position = QVector3D(0, 2.5, 0)
        self.__rotation = QVector3D(270, 0, 0)  # order : ZXY
        self.__follow_timer = QTimer(self)
        self.__follow_timer.timeout.connect(self.__update_from_cursor)
        self.__follow_timer.start(16)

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

    @override
    def event_filter(self, watched: QObject, event: QEvent):
        parent = cast("QGame", self.parent())
        if (
            watched is parent.quick_widget
            and parent.quick_widget
            and event.type() == QEvent.Type.MouseMove
        ):
            mouse_event = cast(QMouseEvent, event)
            self.__update_from_position(mouse_event.position())

        # always pass
        return False

    @Slot()
    def __update_from_cursor(self):
        from __feature__ import snake_case, true_property  # pyright: ignore

        parent = cast("QGame", self.parent())
        quick_widget = parent.quick_widget
        if not quick_widget:
            return

        local_pos = quick_widget.map_from_global(QCursor.pos())
        if not quick_widget.rect.contains(local_pos):
            return

        self.__update_from_position(QPointF(local_pos))

    def __update_from_position(self, position: QPointF):
        from __feature__ import snake_case, true_property  # pyright: ignore

        parent = cast("QGame", self.parent())
        quick_widget = parent.quick_widget
        if not quick_widget:
            return

        center = QPointF(quick_widget.width / 2, quick_widget.height / 2)
        if center.x() == 0 or center.y() == 0:
            return

        delta = position - center
        angle_x = max(
            -self.MAX_HORIZONTAL_ANGLE,
            min(
                self.MAX_HORIZONTAL_ANGLE,
                delta.x() / center.x() * self.MAX_HORIZONTAL_ANGLE,
            ),
        )
        angle_y = max(
            -self.MAX_VERTICAL_ANGLE,
            min(
                self.MAX_VERTICAL_ANGLE,
                delta.y() / center.y() * self.MAX_VERTICAL_ANGLE,
            ),
        )
        self.rotation = QVector3D(270 + angle_y, 0, -angle_x)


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


class Cue(QObject):
    def __init__(self, parent: QObject, position: QVector3D) -> None:
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        self.__force: float = 0.0  # normalized floating point number [0-1]
        self.__rotation: float = 0.0  # changed the orientation from 2D to 1D
        self.__position = position

    # properties

    @property
    def position(self) -> QVector3D:
        return self.__position

    @position.setter
    def position(self, value: QVector3D):
        self.__pivot_point = value

    @property
    def force(self):
        return self.__force  # with the bar gauge

    @property
    def rotation(self):
        return self.__rotation

    def strike(self, ball: Ball):
        ball.apply_force(self.force)
        ball.apply_spin(self.__pivot_point)
