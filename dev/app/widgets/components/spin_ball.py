# Wassim, le widget qui controle le spin de la bille blanche
from sys import argv
from typing import override

from PySide6.QtCore import (
    QMargins,
    QObject,
    QPoint,
    QPointF,
    QRect,
    QSize,
    QSizeF,
    Signal,
    Slot,
)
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
        0.3  # the size of the cursor relative to its background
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

        self.reset_cursor_position()

    @property
    def cursor_position(self) -> QPointF:
        return self.__cursor_position

    @Slot()
    def set_cursor_position(self, pos: QPoint):
        radius = self.__spin_ball_radius
        if radius <= 0:
            self.reset_cursor_position()
            return

        center = self.__spin_ball_center
        center_global = self.map_to_global(QPoint(int(center.x()), int(center.y())))
        diff = pos - center_global
        vec = QVector2D(diff.x(), diff.y())

        if vec.length() == 0:
            self.__cursor_position = QPointF()
            self.update()
            self.onCursorPositionChanged.emit(self.__cursor_position)
            return

        ratio = min(vec.length() / radius, 1.0)
        vec = ratio * vec.normalized()
        self.__cursor_position = vec.to_point_f()
        self.update()
        self.onCursorPositionChanged.emit(self.__cursor_position)

    @cursor_position.setter
    def cursor_position(self, value: QPoint):
        self.set_cursor_position(value)

    def reset_cursor_position(self):
        self.__cursor_position = QPointF()
        self.update()
        self.onCursorPositionChanged.emit(self.__cursor_position)

    def __render_ui(self):
        self.relative_size = QSizeF(1, 1)  # make it take the full parent's size

    @property
    def __spin_ball_center(self) -> QPointF:
        pixmap = self.parent().pixmap
        if pixmap is None or pixmap.is_null():
            return QPointF(self.width / 2, self.height / 2)

        pixmap_pos = self.parent().pixmap_position
        return QPointF(
            pixmap_pos.x() + pixmap.width() / 2,
            pixmap_pos.y() + pixmap.height() / 2,
        )

    @property
    def __spin_ball_radius(self) -> float:
        pixmap = self.parent().pixmap
        if pixmap is None or pixmap.is_null():
            return min(self.width, self.height) * self.SPIN_BALL_RELATIVE_SIZE / 2

        return min(pixmap.width(), pixmap.height()) * self.SPIN_BALL_RELATIVE_SIZE / 2

    @override
    def mouse_press_event(self, event: QMouseEvent):
        center = self.__spin_ball_center
        radius = self.__spin_ball_radius
        diff = QVector2D(event.pos() - QPoint(int(center.x()), int(center.y())))

        if radius <= 0 or diff.length() > radius:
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
        diameter = self.__spin_ball_radius * 2
        center = self.__spin_ball_center

        painter.translate(center)
        painter.translate(QPointF(-diameter / 2, -diameter / 2))

        painter.draw_pixmap(0, 0, diameter, diameter, self.__spin_ball_pixmap)

        painter.restore()

        # now draw the cursor

        self.draw_cursor(painter)

    def draw_cursor(self, painter: QPainter):
        # draws the cursor

        painter.save()
        ball_radius = self.__spin_ball_radius
        width = ball_radius * 2 * self.CURSOR_RELATIVE_SIZE
        height = width

        # go to the middle
        painter.translate(self.__spin_ball_center)

        # go to the point
        painter.translate(self.__cursor_position * ball_radius)

        # make  it center
        painter.translate(QPoint(-int(width / 2), -int(width / 2)))

        painter.draw_pixmap(0, 0, width, height, self.__cursor_pixmap)

        painter.restore()


class QSpinBallContainer(QAbsolutePositionWidget):
    onSpinPositionChanged: Signal = Signal(QPointF)

    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        self.__spin_position = QPointF()  # the normalized direction of the spin

        self.__render_ui()

    def __render_ui(self):

        self.__layout = QHBoxLayout(self)
        self.__layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__bg = QAspectRatioLabel(self, ":/spin_ball_bg")
        self.__layout.add_widget(self.__bg)
        self.__spin_ball = QSpinBall(self)

    @property
    def pixmap(self) -> QPixmap:
        return self.__bg.pixmap

    @property
    def pixmap_position(self) -> QPoint:
        return self.__bg.pixmap_position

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
