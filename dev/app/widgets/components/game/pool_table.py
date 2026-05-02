from PySide6.QtCore import QPoint
from PySide6.QtGui import QMouseEvent, Qt
from PySide6.QtWidgets import QHBoxLayout, QWidget
from widgets.components.aspect_ratio_label import QAspectRatioWidget
from widgets.components.game.shoot_widget import QShootWidgetContainer
from widgets.components.spin_ball import QSpinBall, QSpinBallContainer
from widgets.objects.controller import QController


class QCentralWidget(QWidget):
    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QHBoxLayout(self)

        # creating childrens

        self.__shoot_widget = QShootWidgetContainer(self)
        self.__spin_ball = QSpinBallContainer(self)
        self.__spin_ball.alignment = Qt.AlignmentFlag.AlignTop

        self.__main_layout.add_widget(self.__shoot_widget, 1)
        self.__main_layout.add_stretch(7)
        self.__main_layout.add_widget(self.__spin_ball, 1)

    @property
    def power_widget(self):
        return self.__shoot_widget
    
    @property
    def spin(self) -> QSpinBall:
        return self.__spin_ball.spin_ball
