


from PySide6.QtCore import QPoint, QPointF
from PySide6.QtGui import Qt
from PySide6.QtWidgets import QHBoxLayout, QWidget

from widgets.components.spin_ball import QSpinBallContainer
from widgets.components.aspect_ratio_label import QAspectRatioWidget


class QPoolTable(QAspectRatioWidget):

    def to_object_position(self,position: QPoint) -> QPoint:
        return position + QPoint(int(self.width * .5), int(self.height * .5))

    def __init__(self,parent: QWidget):
        from __feature__ import snake_case, true_property # pyright: ignore
        super().__init__(parent,":/pool_table")


class QPoolTableContainer(QWidget):

    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property # pyright: ignore

        super().__init__(parent);

        self.__render_ui();

    def __render_ui(self):

        self.__main_layout = QHBoxLayout(self)

        # creating childrens

        self.__pool_table = QPoolTable(self)
        
        self.__spin_ball = QSpinBallContainer(self)

        self.__main_layout.add_widget(self.__pool_table,7)
        self.__main_layout.add_widget(self.__spin_ball,1)
