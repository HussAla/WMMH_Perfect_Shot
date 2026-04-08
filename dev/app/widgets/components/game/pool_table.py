
from PySide6.QtCore import QPoint
from PySide6.QtWidgets import QHBoxLayout, QWidget
from PySide6.QtGui import QMouseEvent, Qt

from widgets.components.spin_ball import QSpinBall, QSpinBallContainer
from widgets.components.aspect_ratio_label import QAspectRatioWidget
from widgets.objects.controller import QController


class QPoolTable(QAspectRatioWidget):

    def to_object_position(self,position: QPoint) -> QPoint:
        return position + QPoint(int(self.width * .5), int(self.height * .5))

    def __init__(self, parent: QWidget, controller : QController):
        super().__init__(parent,":/pool_table")
        self._render_ui()
        self._is_dragging : bool = False
        self._controller : QController = controller

    def _render_ui(self):
       pass 
    
    def mouse_press_event(self, event: QMouseEvent):
        self._is_dragging = True
        self._controller.on_mouse_press(event.position())
    
    def mouse_move_event(self, event: QMouseEvent):
        if self._is_dragging:
            self._controller.on_mouse_move(event.position())
            self.update()
    
    def mouse_release_event(self, event: QMouseEvent):
        self._is_dragging = False
        self._controller.on_mouse_release() 



class QPoolTableContainer(QWidget):

    def __init__(self, parent: QWidget,controller: QController):
        from __feature__ import snake_case, true_property # pyright: ignore

        super().__init__(parent);
        self.__controller = controller
        self.__render_ui();

    def __render_ui(self):

        self.__main_layout = QHBoxLayout(self)

        # creating childrens

        self.__pool_table = QPoolTable(self,self.__controller)
        
        self.__spin_ball = QSpinBallContainer(self)
        self.__spin_ball.alignment = Qt.AlignmentFlag.AlignTop

        self.__main_layout.add_widget(self.__pool_table,7)
        self.__main_layout.add_widget(self.__spin_ball,1)

    @property
    def spin_ball(self) -> QSpinBallContainer:
        return self.__spin_ball
