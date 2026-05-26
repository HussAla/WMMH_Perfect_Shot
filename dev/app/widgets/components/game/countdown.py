from pathlib import Path
from sys import path
from typing import override

from PySide6.QtCore import (
    QMargins,
    QPoint,
    QPointF,
    QRectF,
    QSize,
    QSizeF,
    QTimer,
    Signal,
    Slot,
)
from PySide6.QtGui import (
    QColor,
    QPainter,
    QPainterPath,
    QPaintEvent,
    QPixmap,
    QResizeEvent,
    Qt,
)
from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.components.aspect_ratio_label import QAspectRatioWidget

TIMER_LOW_THRESHOLD = 5.0


class QCountdown(QWidget):
    onTimerEnd: Signal = Signal()

    # geometry
    RELATIVE_POS = QPointF(0.13, 0.51)
    RELATIVE_SIZE = QSizeF(0.58, 0.14)

    MAX_TIME = 30  # max time allowed per turn in seconds (hardcoded)
    INNER_CIRCLE_MAX = 0.1  # in % of the QWidget size
    GREEN_VALUE = 120

    def __init__(self, parent: QWidget, betting_amount: int):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        self.__original_empty = QPixmap(":/empty_timer")
        self.__original_full = QPixmap(":/full_timer")
        self.__empty_pm = QPixmap()
        self.__full_pm = QPixmap()
        self.__ammount = betting_amount

        # handling the timer
        self.__timer = QTimer(self)
        self.__remaining_time = self.MAX_TIME
        self.__has_ended = False
        self.__timer_low_played = False
        self.sound_manager = None
        self.__timer.timeout.connect(self.update_timer)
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
        self.__text_label.style_sheet = (
            "color: white; font-weight: bold; font-size: 20px;"
        )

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
        if (
            not self.__timer_low_played
            and self.__remaining_time <= TIMER_LOW_THRESHOLD
        ):
            self.__timer_low_played = True
            if self.sound_manager:
                self.sound_manager.play_sound("Timer_Low")
        if self.__remaining_time == 0:
            self.end_count()
            return
        self.update()

    def start_count(self):

        self.__remaining_time = self.MAX_TIME
        self.__has_ended = False
        self.__timer_low_played = False
        if not self.__timer.active:
            self.__timer.start(int(1 / 60 * 1000))
        self.update()

    def stop_count(self):
        self.__timer.stop()
        self.update()

    def reset_count(self):
        self.__timer.stop()
        self.__has_ended = True
        self.__remaining_time = self.MAX_TIME
        self.__timer_low_played = False
        self.update()

    def end_count(self):
        if self.__has_ended:
            return

        self.__has_ended = True
        self.__remaining_time = self.MAX_TIME
        self.__timer.stop()
        self.update()
        self.onTimerEnd.emit()

    @override
    def size_hint(self) -> QSize:
        return QSize(270, 270)

    @property
    def radius(self) -> int:
        return min(self.width, self.height) // 2

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)

        # the empty image
        self.__empty_pm = self.__original_empty.scaled(
            self.size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        # the full image
        self.__full_pm = self.__original_full.scaled(
            self.size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        pixmap_position = QPoint(
            int((self.width - self.__empty_pm.width()) / 2),
            int((self.height - self.__empty_pm.height()) / 2),
        )
        self.__text_container.reference_size = self.__empty_pm.size()
        self.__text_container.absolute_position = pixmap_position

    @override
    def paint_event(self, event: QPaintEvent):

        painter = QPainter(self)
        painter.set_render_hint(QPainter.RenderHint.SmoothPixmapTransform)

        # draw the empty image
        pixmap_position = QPoint(
            int((self.width - self.__empty_pm.width()) / 2),
            int((self.height - self.__empty_pm.height()) / 2),
        )
        pixmap_rect = self.__empty_pm.rect().translated(pixmap_position)

        painter.draw_pixmap(pixmap_position, self.__empty_pm)

        # since they have the same dimensions we won't have to translate again !!

        center = QPointF(pixmap_rect.center())

        # refer to Qt Docs
        path = QPainterPath()
        path.move_to(center)
        path.arc_to(
            QRectF(pixmap_rect), 90, -360 * (1 - self.__remaining_time / self.MAX_TIME)
        )

        path.close_subpath()
        painter.set_clip_path(path)
        painter.draw_pixmap(pixmap_position, self.__full_pm)

        painter.end()


if __name__ == "__main__":
    app_root = Path(__file__).resolve().parents[3]
    path.insert(0, str(app_root))

    from resource import compiled_resource_rc  # pyright: ignore  # noqa: F401

    app = QApplication([])

    widget = QCountdown(None, 1000)
    widget.resize(260, 260)
    widget.show()

    exit(app.exec())
