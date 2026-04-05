


from PySide6.QtCore import QPoint, QPointF
from PySide6.QtWidgets import QWidget

from widgets.components.aspect_ratio_label import QAspectRatioWidget


class QPoolTable(QAspectRatioWidget):

    def to_object_position(self,position: QPoint) -> QPoint:
        return position + QPoint(int(self.width * .5), int(self.height * .5))

    def __init__(self,parent: QWidget):
        super().__init__(parent,":/pool_table")
        self._render_ui()

    def _render_ui(self):
       pass 
    
