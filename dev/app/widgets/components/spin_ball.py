# Wassim, le widget qui controle le spin de la bille blanche
from typing import override
from PySide6.QtCore import QObject, QPoint, QPointF, QSize, Signal, Slot
from PySide6.QtGui import QMouseEvent, QPaintEvent, QPainter, QPixmap, QTransform, Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget, QApplication
from sys import argv

# local imports
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.components.aspect_ratio_label import QAspectRatioLabel, QAspectRatioWidget


class QSpinBall(QAbsolutePositionWidget):
    onCursorPositionChanged: Signal = Signal(QPointF)

    def __init__(self,parent: "QSpinBallContainer"):
        super().__init__(parent)

        self.__spin_ball_pixmap = QPixmap(":/spin_ball")
        self.__render_ui()
        self.__cursor_position = QPointF() # normalized vector


    @property
    def cursor_position(self) -> QPointF:
        return self.__cursor_position

    @cursor_position.setter
    def cursor_position(self,value: QPointF):
        self.__cursor_position = value
        self.onCursorPositionChanged.emit(value)


    def __render_ui(self):
        self.relative_size = QSize(1,1) # make it take the full parent's size
    
    def mouse_press_event(self,event: QMouseEvent):
        super().mouse_press_event(event);

        print(event.pos)

    @override
    def paint_event(self, event: QPaintEvent):

        painter = QPainter(self)

        painter.set_render_hint(QPainter.RenderHint.SmoothPixmapTransform,True)

        # resize the spin ball
        width = self.width * .5
        height = width

        painter.translate(QPoint(int(self.width/2),int(self.height/2)))
        painter.translate(QPoint(-int(width/2),-int(width/2)))

        painter.draw_pixmap(0,0,width,height,self.__spin_ball_pixmap)

        # now draw the cursor




class QSpinBallContainer(QAspectRatioLabel):
    onSpinPositionChanged: Signal = Signal(QPointF)

    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property # pyright: ignore
        super().__init__(parent,":/spin_ball_bg")

        self.__spin_position = QPointF() # the normalized direction of the spin

        self.__render_ui()
    

    def __render_ui(self):

        self.__spin_ball = QSpinBall(self)



    @property
    def spin_position(self) -> QPointF:
        # @read-only attribute
        return self.__spin_position

    @Slot()
    def set_position(self, position: QPointF):
        self.__spin_position = position
        self.update()
        self.onSpinPositionChanged.emit(position)

    
