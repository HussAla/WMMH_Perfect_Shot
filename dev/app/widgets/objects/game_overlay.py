

# PySide imports
from typing import TYPE_CHECKING, override
from PySide6.QtCore import QElapsedTimer, QEvent, QMargins, QPoint, QPointF, QSize, QSizeF, QTime, QTimer, Signal, Slot
from PySide6.QtGui import QMouseEvent, QPaintEvent, QPainter, QPixmap, QResizeEvent, QTransform, Qt
from typing_extensions import ReadOnly
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from numpy import pi, sin,cos

# local imports

from widgets.objects.controller import QController
from widgets.components.aspect_ratio_label import QAspectRatioLabel
from widgets.components.absolute_position import QAbsolutePositionWidget
from engine.player_profile import Profile
from engine.physics_objects import QCue

if TYPE_CHECKING:
    from widgets.components.game.pool_table import QPoolTable

class QGameOverlay(QAbsolutePositionWidget):
    # the main drawing class

    
    def __init__(self, parent: QWidget,widget_limit_x: QWidget,widget_limit_y: QWidget):
        from __feature__ import snake_case, true_property # pyright: ignore
        super().__init__(parent)
        #self.relative_size = QSizeF(1.0,1.0) # make it take the whole screen

        # create the objects
        self.__cue = QCue(self)
        
        # overlay limitations
        self.__widget_limit_x = widget_limit_x
        self.__widget_limit_y = widget_limit_y

        # TESTING
        self.__timer = QTimer(self)
        self.__timer.start(16)
        #self.__timer.timeout.connect(self.update_orientation)

        self.__cue.onOrientationChanged.connect(self.update)
    def update_orientation(self):
        self.__cue.set_orientation(self.__cue.orientation + 5)
    
    @override
    def mouse_press_event(self, event: QMouseEvent):
        print(event.pos())

    @property
    def cue(self) -> QCue:
        # @read-only
        return self.__cue

    @override
    def paint_event(self, event: QPaintEvent):
        painter = QPainter(self)
        painter.set_render_hint(QPainter.RenderHint.SmoothPixmapTransform,True)
        # draw the cue
        self.__cue.draw(painter)

        return super().paint_event(event)
    
    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        
        x_limit = self.__widget_limit_x.map_to_global(QPoint()).x()
        y_limit = self.__widget_limit_y.map_to_global(QPoint()).y()
        print(x_limit,y_limit)
        self.absolute_size = QSize(x_limit,y_limit)
        event.accept()
