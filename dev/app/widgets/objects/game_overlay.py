

# PySide imports
from typing import TYPE_CHECKING, override
from PySide6.QtCore import QElapsedTimer, QEvent, QMargins, QPoint, QPointF, QSize, QSizeF, QTime, QTimer, QUrl, Signal, Slot
from PySide6.QtGui import QMouseEvent, QPaintEvent, QPainter, QPixmap, QResizeEvent, QTransform, Qt
from typing_extensions import ReadOnly
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
from PySide6.QtQuickWidgets import QQuickWidget

from numpy import pi, sin,cos

# local imports

from widgets.objects.controller import QController
from widgets.components.aspect_ratio_label import QAspectRatioLabel
from widgets.components.absolute_position import QAbsolutePositionWidget
from engine.player_profile import Profile
from engine.physics_objects import QCue


class QGameOverlay(QAbsolutePositionWidget):
    # the main 3d game 

    
    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property # pyright: ignore
        super().__init__(parent)
        
        # create the objects
        self.__cue = QCue(self)

        # remove mouse interactions
        self.set_attribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        
        self.relative_size = QSizeF(1.0,1.0) # take the whole space available 

        self.__render_ui()


    def __render_ui(self):

        self.__main_layout = QVBoxLayout(self)

        self.__quick_widget = QQuickWidget(self)
        self.__quick_widget.resize = QQuickWidget.ResizeMode.SizeRootObjectToView
        self.__quick_widget.source = QUrl("qrc:/main_qml")

        self.__main_layout.add_widget(self.__quick_widget)

    @property
    def cue(self) -> QCue:
        # @read-only
        return self.__cue


