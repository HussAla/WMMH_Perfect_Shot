from typing import TYPE_CHECKING

from PySide6.QtCore import (
    Property,
    QEasingCurve,
    QPropertyAnimation,
    QSequentialAnimationGroup,
    QSizeF,
    Qt,
)
from PySide6.QtGui import QColor, QPainter, QPaintEvent, QPen
from PySide6.QtQuickWidgets import QQuickWidget
from widgets.components.absolute_position import QAbsolutePositionWidget

if TYPE_CHECKING:
    from widgets.objects.ball import QBall


class BallHighlight(QAbsolutePositionWidget):
    def __init__(self, parent: QQuickWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.relative_size = QSizeF(1, 1)
        self.set_attribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.set_attribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.__balls: list[QBall] = []
        self.__ring_opacity = 0.0
        self.__animation: QSequentialAnimationGroup | None = None
        self.hide()

    def highlight(self, balls: list["QBall"]) -> None:
        if self.__animation:
            self.__animation.stop()
            self.__animation.delete_later()

        self.__balls = balls
        self.ring_opacity = 1.0
        self.show()
        self.raise_()

        self.__animation = QSequentialAnimationGroup(self)
        for start, end in ((1.0, 0.25), (0.25, 1.0), (1.0, 0.25), (0.25, 0.0)):
            pulse = QPropertyAnimation(self, b"ring_opacity")
            pulse.start_value = start
            pulse.end_value = end
            pulse.set_property("duration", 500)  # pyright: ignore
            pulse.easing_curve = QEasingCurve.Type.InOutSine
            self.__animation.add_animation(pulse)

        self.__animation.finished.connect(self.hide)
        self.__animation.start()

    def paint_event(self, event: QPaintEvent):
        if not self.__balls or self.__ring_opacity <= 0:
            return

        painter = QPainter(self)
        painter.set_render_hint(QPainter.RenderHint.Antialiasing)

        color = QColor(255, 255, 255, int(255 * self.__ring_opacity))
        pen = QPen(color, 3)
        painter.set_pen(pen)
        painter.set_brush(Qt.BrushStyle.NoBrush)

        for ball in self.__balls:
            if ball.is_pocketed:
                continue

            radius = max(8, int(ball.radius_2d * 1.55))
            center = ball.position_2d.to_point()
            painter.draw_ellipse(center, radius, radius)

        painter.end()

    def get_ring_opacity(self) -> float:
        return self.__ring_opacity

    def set_ring_opacity(self, value: float) -> None:
        self.__ring_opacity = value
        self.update()

    ring_opacity = Property(float, get_ring_opacity, set_ring_opacity)
