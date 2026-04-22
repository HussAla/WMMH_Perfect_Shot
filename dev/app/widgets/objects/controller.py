# this class handles the user's input including the ipad's controls.

from enum import Enum, auto
from typing import TYPE_CHECKING, cast, override
from PySide6.QtGui import QCursor, QMouseEvent, QVector2D
from jax.numpy import arccos, pi
import numpy as np
from PySide6.QtCore import QEvent, QObject, QPoint, QTimer, Signal, QPointF, Slot
from PySide6.QtWidgets import QWidget

from engine.physics_objects import QCue


if TYPE_CHECKING:
    from widgets.objects.game_overlay import QGameOverlay


class Device(Enum):
    IPAD = auto()
    KEYMOUSE = auto()



class QController(QObject):
    onDeviceChanged: Signal = Signal()
    onOrientationChanged: Signal = Signal(float)
    def __init__(self, parent: QObject):
        super().__init__(parent)
        from __feature__ import snake_case, true_property # pyright: ignore
        self.__cue: QCue
        self.__angle: float = 0.0
        self.__is_mouse_held = False

        self.parent().install_event_filter(self)
        
    


    @property
    def cue(self) -> "QCue":
        return self.__cue

    @cue.setter
    def cue(self, value: "QCue"):
        self.__cue = value
        self._handle_widgets()



    @property
    def cue_ball_center(self) -> QPoint:
        return self.cue.pivot_point

    @cue_ball_center.setter
    def cue_ball_center(self, value: QPoint):
        self.cue.pivot_point = value

    @Slot()
    def set_cue_ball_center(self, value):
        self.cue_ball_center = value


    def _handle_widgets(self):
        # we are going to handle the events of the overlay
        self.onOrientationChanged.connect(self.__cue.set_orientation)
    

    @override
    def event_filter(self, watched: QObject, event: QEvent, /) -> bool:
        result = super().event_filter(watched, event)
        if watched is not self.parent():
            return result

        event_type = event.type()

        if event_type == QEvent.Type.MouseButtonPress:
            self.__is_mouse_held = True
            self.__delta_angle = 0.0

            initial_vec = QVector2D(QCursor.pos() - self.cue_ball_center)
            if initial_vec.length() == 0.0:
                return result

            self.__initial_direction = initial_vec

        elif event_type == QEvent.Type.MouseButtonRelease:
            if self.__is_mouse_held:
                self.__angle += self.__delta_angle
                self.__delta_angle = 0.0
                self.__is_mouse_held = False
            return result

        if event_type != QEvent.Type.MouseMove or not self.__is_mouse_held:
            return result

        current_vec = QVector2D(QCursor.pos() - self.cue_ball_center)

        if current_vec.length() == 0.0 or self.__initial_direction.length() == 0.0:
            return result

        # take the angle
        a1 = np.atan2(self.__initial_direction.y(), self.__initial_direction.x())
        a2 = np.atan2(current_vec.y(), current_vec.x())

        delta = a2 - a1

        self.__delta_angle = cast(float, delta)
        self.__delta_angle *= -1 
        self.onOrientationChanged.emit(self.__angle + self.__delta_angle)

        return result
