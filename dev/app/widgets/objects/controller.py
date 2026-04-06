# this class handles the user's input including the ipad's controls.

from enum import Enum, auto
from typing import TYPE_CHECKING
import numpy as np
from PySide6.QtCore import QObject, Signal, QPointF
from PySide6.QtWidgets import QWidget

from widgets.components.game.pool_table import QPoolTable
from engine.physics_objects import QCue
from engine.table import Table


if TYPE_CHECKING:
    from widgets.objects.game_overlay import QGameOverlay


class Device(Enum):
    IPAD = auto()
    KEYMOUSE = auto()



class QController(QObject):
    onDeviceChanged: Signal = Signal()

    def __init__(self, parent: QObject, cue : QCue):
        super().__init__(parent)
        from __feature__ import snake_case, true_property # pyright: ignore

        self.__cue = cue
        self.__cue_ball_center = QPointF(0.0, 0.0)
        self.__prev_angle = 0.0 # degrees
        self.__cummulative_angle = 0.0 # degrees

    @property
    def cue_ball_center(self) -> QPointF:
        return self.__cue_ball_center

    @cue_ball_center.setter
    def cue_ball_center(self, pos: QPointF):
        self.__cue_ball_center = pos


    def on_mouse_press(self, mouse_pos: QPointF):
        dx = mouse_pos.x() - self.cue_ball_center.x()
        dy = mouse_pos.y() - self.cue_ball_center.y()
        self.__prev_angle = np.atan2(dy, dx)


    def on_mouse_move(self, mouse_pos: QPointF):
        dx = mouse_pos.x() - self.cue_ball_center.x()
        dy = mouse_pos.y() - self.cue_ball_center.y()
        new_angle = np.atan2(dy, dx)
        delta =  new_angle - self.__prev_angle

        # allows for smooth rotation. if angle more than 180, cue rotates (full rotation if necessary) instead of teleporting
        if delta > np.pi:
            delta += 2*np.pi
        elif delta < np.pi:
            delta -= 2*np.pi

        self.__cummulative_angle += delta
        self.__prev_angle = new_angle

        self.__cue.set_orientation(np.degrees(self.__cummulative_angle))


    #TODO: connect to strike() and physics
    def on_mouse_release(self):
        pass 
 
    # TODO: implement ipad support
    def connect_ipad(self):
        pass

