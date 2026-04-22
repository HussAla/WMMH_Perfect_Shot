# the widget that handles the shot's power

from typing import override
from PySide6.QtCore import QPoint, QPointF
from PySide6.QtGui import QPaintEvent, QPainter, QPixmap, QResizeEvent, QVector2D, Qt
from PySide6.QtWidgets import QWidget


class QShootWidgetContainer(QWidget):
    # THESE POSITIONS WERE GUESSED BY TRYING/ERROR
    bottom_position: float = .83
    top_position: float = .20
    handle_width: float = .7
    left_margin: float = .6

    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property # pyright: ignore
        super().__init__(parent)
        
        # debug
        self.style_sheet = "background: red;"

        self.__handle_px_original = QPixmap(":/power_handle")
        self.__handle_px = self.__handle_px_original
        self.__bg_px_original = QPixmap(":/power_bg")
        self.__bg_px = QPixmap(":/power_bg")
        self.__power = 0

    @property
    def power(self) -> float:
        return self.__power
    
    @power.setter
    def power(self, value: float):
        self.__power = value

    @override
    def paint_event(self, event: QPaintEvent):
        super().paint_event(event)

        painter = QPainter(self)

        self.draw_background(painter)
        self.draw_handle(painter)

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        self.__bg_px = self.__bg_px_original.scaled(self.size,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation) # pyright: ignore
        self.__handle_px = self.__handle_px_original.scaled_to_width(int(self.width * self.handle_width),Qt.TransformationMode.SmoothTransformation)



    def draw_background(self,painter: QPainter):
        painter.save() 
        x = (self.width - self.__bg_px.width()) // 2
        y = (self.height - self.__bg_px.height()) // 2
        painter.draw_pixmap(x,y, self.__bg_px)
        painter.restore()


    def draw_handle(self,painter: QPainter):

        painter.save()
        width = self.width
        height = self.height

        relative_position = self.top_position + (self.bottom_position - self.top_position) * (1 - self.power)

        # tranforming to absolute positioning

        absolute_position = QPoint(int(self.__bg_px.width()*self.left_margin),int(self.__bg_px.height() * relative_position)) 
        # go to the left corner of the background pixmap
        painter.translate(width//2,height//2)
        painter.translate(-self.__bg_px.width()//2,-self.__bg_px.height()//2)
        painter.translate(absolute_position)
        painter.translate(-self.__handle_px.width()/2,-self.__handle_px.height()/2)
        painter.draw_pixmap(0,0, self.__handle_px)
        painter.restore()
        
        

        
        
    

