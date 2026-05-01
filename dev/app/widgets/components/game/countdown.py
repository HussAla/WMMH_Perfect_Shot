from pathlib import Path
from sys import path
from typing import override

from PySide6.QtCore import (
    QMargins,
    QPoint,
    QPointF,
    QSize,
    QSizeF,
    QTimer,
    Signal,
    Slot,
)
from PySide6.QtGui import QColor, QPainter, QPaintEvent, QPixmap, QResizeEvent, Qt
from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.components.aspect_ratio_label import QAspectRatioWidget


class QCountdown(QWidget):
    onTimerEnd: Signal = Signal()

    # geometry
    RELATIVE_POS = QPointF(0.16, 0.545)
    RELATIVE_SIZE = QSizeF(0.51, 0.12)

    MAX_TIME = 30  # max time allowed per turn in seconds (hardcoded)
    INNER_CIRCLE_MAX = 0.1  # in % of the QWidget size
    GREEN_VALUE = 120

    def __init__(self, parent: QWidget, betting_amount: int):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        self.__original_pm = QPixmap(":/timer_bg")
        self.__pixmap = QPixmap()
        self.__ammount = betting_amount

        # handling the timer
        self.__timer = QTimer(self)
        self.__remaining_time = self.MAX_TIME
        self.__timer.timeout.connect(self.update_timer)
        self.start_count()

        self.__render_ui()

    def __render_ui(self):
        self.minimum_size = self.size_hint()  # pyright: ignore

        # rendering the text

        self.__text_container = QAbsolutePositionWidget(self)
        self.__text_layout = QVBoxLayout(self.__text_container)
        self.__text_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__text_label = QLabel(self.__text_container)
        self.__text_label.text = str(self.__ammount)
        self.__text_label.alignment = Qt.AlignmentFlag.AlignCenter
        self.__text_label.style_sheet = "color: white; font-weight: bold;"

        self.__text_container.relative_position = self.RELATIVE_POS
        self.__text_container.relative_size = self.RELATIVE_SIZE

        self.__text_layout.add_widget(self.__text_label, 1)

    @property
    def remaining_time(self) -> float:
        return self.__remaining_time

    @property
    def betting_amount(self) -> int:
        return self.__ammount

    @betting_amount.setter
    def betting_amount(self, value: int):
        self.__ammount = value
        self.__text_label.text = str(value)

    @Slot()
    def update_timer(self):
        self.__remaining_time = max(0, self.__remaining_time - 1 / 60)
        if self.__remaining_time == 0:
            self.end_count()
            return
        self.update()

    def start_count(self):

        self.__remaining_time = self.MAX_TIME
        if not self.__timer.active:
            self.__timer.start(int(1 / 60 * 1000))
        self.update()

    def end_count(self):
        self.__remaining_time = self.MAX_TIME
        self.__timer.stop()
        self.onTimerEnd.emit()
        self.update()

    @override
    def size_hint(self) -> QSize:
        return QSize(180, 180)

    @property
    def radius(self) -> int:
        return min(self.width, self.height) // 2

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)

        # reset the original pixmap so that it fits the new widget's dimensions
        pixmap_diameter = max(1, int(self.radius * 2 * (1 - self.INNER_CIRCLE_MAX)))
        self.__pixmap = self.__original_pm.scaled(
            QSize(pixmap_diameter, pixmap_diameter),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        pixmap_position = QPoint(
            int((self.width - self.__pixmap.width()) / 2),
            int((self.height - self.__pixmap.height()) / 2),
        )
        self.__text_container.reference_size = self.__pixmap.size()
        self.__text_container.absolute_position = pixmap_position

    @override
    def paint_event(self, event: QPaintEvent, /) -> None:
        from __feature__ import snake_case, true_property  # pyright: ignore

        painter = QPainter(self)
        painter.set_render_hint(QPainter.RenderHint.Antialiasing)
        painter.set_render_hint(QPainter.RenderHint.SmoothPixmapTransform)

        # first draw the ellipse
        painter.save()

        painter.set_pen(Qt.PenStyle.NoPen)
        painter.set_brush(
            QColor.from_hsv(
                int(max(0, self.GREEN_VALUE * self.__remaining_time / self.MAX_TIME)),
                130,
                186,
            )
        )

        center = QPoint(int(self.width / 2), int(self.height / 2))
        inner_radius = self.radius * self.INNER_CIRCLE_MAX
        r1 = self.radius - inner_radius
        current_radius = r1 + inner_radius * self.__remaining_time / self.MAX_TIME
        painter.draw_ellipse(center, current_radius, current_radius)

        painter.restore()

        # then the pixmap
        if not self.__pixmap.is_null():
            painter.translate(center)
            painter.translate(-self.__pixmap.width() / 2, -self.__pixmap.height() / 2)
            painter.draw_pixmap(0, 0, self.__pixmap)

        painter.end()

        return super().paint_event(event)


if __name__ == "__main__":
    app_root = Path(__file__).resolve().parents[3]
    path.insert(0, str(app_root))

    from resource import compiled_resource_rc  # pyright: ignore  # noqa: F401

    app = QApplication([])

    widget = QCountdown(None, 1000)
    widget.resize(260, 260)
    widget.show()

    exit(app.exec())
