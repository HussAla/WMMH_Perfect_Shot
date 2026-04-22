# the widget that handles the shot's power

from typing import override
from PySide6.QtCore import QPoint, QPointF
from PySide6.QtGui import QPaintEvent, QPainter, QPixmap, QResizeEvent, QVector2D, Qt
from PySide6.QtWidgets import QWidget


class QShootWidgetContainer(QWidget):
    # THESE POSITIONS WERE GUESSED BY TRYING/ERROR
    bottom_position: float = .6
    top_position: float = .1
    middle_position: float = .6

    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property # pyright: ignore
        super().__init__(parent)

        self.__handle_px = QPixmap(":/power_handle")
        self.__bg_px_original = QPixmap(":/power_bg")
        self.__bg_px = QPixmap(":/power_bg")
        self.__power = 0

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



    def draw_background(self,painter: QPainter):
        painter.save() 
        x = (self.width - self.__bg_px.width()) // 2
        y = (self.height - self.__bg_px.height()) // 2
        painter.draw_pixmap(x,y, self.__bg_px)
        painter.restore()


    def draw_handle(self,painter: QPainter):

        painter.save()
        width = self.width
        height = self.__handle_px.height()/self.__handle_px.width() * self.width # keeping the same aspect ratio

        def relative_to_pixmap(point: QPointF) -> QPoint:
            # converts position in relative value to pixels
            middle_position = QVector2D(self.width/2,self.height/2)
            top_position = middle_position - QVector2D(self.__bg_px.width()/2,self.__bg_px.height()/2) # top-left corner
            bottom_position = middle_position + QVector2D(self.__bg_px.width()/2,self.__bg_px.height()/2) # bottom-right corner

            return (top_position + (bottom_position - top_position) * QVector2D(point)).to_point()

        top = relative_to_pixmap(QPointF(.5,self.top_position))
        bottom = top + QPoint(0,self.__bg_px.height())
        current_pos =  top + (bottom - top) * (1-self.__power)

        painter.translate(current_pos)
        painter.translate(-width/2,-height/2)
        painter.draw_pixmap(0,0,width,int(height), self.__handle_px)


        painter.restore()
        
        

        
        
    

