# Wassim, le widget qui controle le spin de la bille blanche
from sys import argv
from typing import override, reveal_type

from PySide6.QtCore import QObject, QPoint, QPointF, QRect, QSize, Signal, Slot
from PySide6.QtGui import (
    QCursor,
    QMouseEvent,
    QPainter,
    QPaintEvent,
    QPixmap,
    Qt,
    QTransform,
    QVector2D,
)
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

# local imports
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.components.aspect_ratio_label import QAspectRatioLabel, QAspectRatioWidget


class QSpinBall(QAbsolutePositionWidget):
    onCursorPositionChanged: Signal = Signal(QPointF)
    SPIN_BALL_RELATIVE_SIZE: float = (
        0.5  # the size of the spin ball relatively to its background
    )
    CURSOR_RELATIVE_SIZE: float = (
        0.1  # the size of the cursor relative to its background
    )

    def __init__(self, parent: "QSpinBallContainer"):
        super().__init__(parent)

        self.__spin_ball_pixmap = QPixmap(":/spin_ball")
        self.__cursor_pixmap = QPixmap(":/cursor")
        self.__render_ui()
        self.__cursor_position = (
            QPointF()
        )  # a  position of the cursor relative to the middle of the widget

        self.__is_mouse_hold: bool = False

        self.set_cursor_position(
            QPoint(self.width / 2, self.parent().pixmap.height() / 2)
        )

    @property
    def cursor_position(self) -> QPointF:
        return self.__cursor_position

    @Slot()
    def set_cursor_position(self, pos: QPoint):
        diff = pos - self.map_to_global(
            QPoint(int(self.width / 2), int(self.parent().pixmap.height() / 2))
        )
        vec = QVector2D(diff.x(), diff.y())

        # clamp the vector
        max_length = self.width * self.SPIN_BALL_RELATIVE_SIZE / 2
        ratio = min(vec.length() / max_length, 1.0)

        vec = ratio * vec.normalized()
        self.__cursor_position = vec.to_point_f()
        self.onCursorPositionChanged.emit(self.__cursor_position)
        self.update()

    @cursor_position.setter
    def cursor_position(self, value: QPoint):
        self.set_cursor_position(value)

    def __render_ui(self):
        self.relative_size = QSize(1, 1)  # make it take the full parent's size

    @override
    def mouse_press_event(self, event: QMouseEvent):
        parent_pixmap: QPixmap = self.parent().pixmap
        middle = QPoint(self.width // 2, parent_pixmap.width() // 2)
        diagonal = QPoint(parent_pixmap.width() // 2, parent_pixmap.height() // 2)
        rect = QRect(middle - diagonal, middle + diagonal)
        if not rect.contains(event.pos()):
            event.ignore()
            return
        self.__is_mouse_hold = True
        self.set_cursor_position(event.global_pos())
        event.accept()

    @override
    def mouse_move_event(self, event: QMouseEvent):
        if self.__is_mouse_hold:
            self.set_cursor_position(event.global_pos())
            event.accept()
            return

        super().mouse_move_event(event)

    @override
    def mouse_release_event(self, event: QMouseEvent):
        self.__is_mouse_hold = False
        event.accept()

    @override
    def paint_event(self, event: QPaintEvent):

        painter = QPainter(self)

        painter.set_render_hint(QPainter.RenderHint.SmoothPixmapTransform, True)

        painter.save()
        # resize the spin ball
        width = self.width * self.SPIN_BALL_RELATIVE_SIZE
        height = width

        # assuming the pixmap is located at the top
        parent_pixmap: QPixmap = self.parent().pixmap

        painter.translate(QPoint(int(self.width / 2), int(parent_pixmap.height() / 2)))
        painter.translate(QPoint(-int(width / 2), -int(width / 2)))

        painter.draw_pixmap(0, 0, width, height, self.__spin_ball_pixmap)

        painter.restore()

        # now draw the cursor

        self.draw_cursor(painter)

    def draw_cursor(self, painter: QPainter):
        # draws the cursor

        painter.save()
        width = self.width * self.CURSOR_RELATIVE_SIZE
        height = width
        radius = self.width * self.SPIN_BALL_RELATIVE_SIZE / 2

        # go to the middle
        painter.translate(self.width / 2, self.parent().pixmap.height() / 2)

        # go to the point
        painter.translate(self.__cursor_position * radius)

        # make  it center
        painter.translate(QPoint(-int(width / 2), -int(width / 2)))

        painter.draw_pixmap(0, 0, width, height, self.__cursor_pixmap)

        painter.restore()


class QSpinBallContainer(QAspectRatioLabel):
    onSpinPositionChanged: Signal = Signal(QPointF)

    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent, ":/spin_ball_bg")
        self.__spin_position = QPointF()  # the normalized direction of the spin

        self.__render_ui()

    def __render_ui(self):

        self.__spin_ball = QSpinBall(self)

    @property
    def spin_ball(self) -> QSpinBall:
        return self.__spin_ball

    @property
    def spin_position(self) -> QPointF:
        # @read-only attribute
        return self.__spin_position

    @Slot()
    def set_position(self, position: QPointF):
        self.__spin_position = position
        self.update()
        self.onSpinPositionChanged.emit(position)
