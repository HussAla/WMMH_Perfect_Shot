from PySide6.QtCore import QPointF, QSizeF
from PySide6.QtWidgets import QWidget
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.components.game.shoot_widget import QShootWidgetContainer
from widgets.components.spin_ball import QSpinBall, QSpinBallContainer


class QCentralWidget(QAbsolutePositionWidget):
    SHOOT_SIZE = QSizeF(0.10, 0.42)
    SHOOT_POSITION = QPointF(0.015, 0.43)
    SPIN_SIZE = QSizeF(0.12, 0.24)
    SPIN_POSITION = QPointF(0.865, 0.39)

    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        self.relative_size = QSizeF(1, 1)
        self.__render_ui()

    def __render_ui(self):

        self.__shoot_widget = QShootWidgetContainer(self)
        self.__shoot_widget.relative_size = self.SHOOT_SIZE
        self.__shoot_widget.relative_position = self.SHOOT_POSITION

        self.__spin_ball = QSpinBallContainer(self)
        self.__spin_ball.relative_size = self.SPIN_SIZE
        self.__spin_ball.relative_position = self.SPIN_POSITION

    @property
    def power_widget(self):
        return self.__shoot_widget
    
    @property
    def spin(self) -> QSpinBall:
        return self.__spin_ball.spin_ball

    @property
    def spin_container(self) -> QSpinBallContainer:
        return self.__spin_ball
