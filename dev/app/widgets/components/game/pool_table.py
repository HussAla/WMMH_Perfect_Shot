
from PySide6.QtCore import QPoint
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QMouseEvent

from widgets.components.spin_ball import QSpinBallContainer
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
