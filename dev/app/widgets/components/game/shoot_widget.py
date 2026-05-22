# the widget that handles the shot's power

from typing import TYPE_CHECKING, cast, override

from numpy import clip
from PySide6.QtCore import QPoint, QPointF, Signal
from PySide6.QtGui import (
    QMouseEvent,
    QPainter,
    QPaintEvent,
    QPixmap,
    QResizeEvent,
    Qt,
    QVector2D,
)
from PySide6.QtWidgets import QWidget
from widgets.components.absolute_position import QAbsolutePositionWidget

if TYPE_CHECKING:
    from engine.game_rules import RuleSet


class QShootWidgetContainer(QAbsolutePositionWidget):
    onPowerChanged: Signal = Signal(float)
    # THESE POSITIONS WERE GUESSED BY TRYING/ERROR
    bottom_position: float = 0.83
    top_position: float = 0.20
    handle_width: float = 0.7
    left_margin: float = 0.6

    MINUMUM_POWER = 0.01

    onHandleShoot: Signal = Signal(float)

    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.__handle_px_original = QPixmap(":/power_handle")
        self.__bg_px_original = QPixmap(":/power_bg")
        self.__bg_px = QPixmap(":/power_bg")
        self.__ruleset: "RuleSet | None" = None

        self.__power = 0
        self.__enabled = True
        self.__handle_position = QPoint()
        self.__is_holding = False

    def assign_rule_set(self):
        self.__ruleset: "RuleSet | None" = cast(
            "RuleSet",
            self.parent().parent().parent().rule_set,  # pyright: ignore
        )

    @property
    def enabled(self) -> bool:
        return self.__enabled

    @enabled.setter
    def enabled(self, value: bool):
        self.__enabled = value
        self.power = 0

    @property
    def power(self) -> float:
        return self.__power

    @power.setter
    def power(self, value: float):
        self.__power = value
        self.onPowerChanged.emit(value)
        self.update()

    def __is_in_handle(self, pos: QPoint) -> bool:
        # returns true if pos is inside the handle
        is_in_x: bool = pos.x() >= self.__handle_position.x() and pos.x() <= (
            self.__handle_position.x() + self.__handle_px.width()
        )
        is_in_y: bool = pos.y() >= self.__handle_position.y() and pos.y() <= (
            self.__handle_position.y() + self.__handle_px.height()
        )
        return is_in_x and is_in_y

    def __from_point_to_power(self, point: QPoint) -> float:
        # converts a point to a power scale
        # assuming the point is relative to this widget
        # the x axis is irrevelent here
        y_pos = point.y()

        top_position = self.height / 2 - self.__bg_px.height() / 2
        bottom_position = self.height / 2 + self.__bg_px.height() / 2
        size = bottom_position - top_position

        # adjust the margin
        bottom_position = top_position + size * self.bottom_position
        top_position += size * self.top_position

        delta = y_pos - top_position
        power = delta / (bottom_position - top_position)
        return clip(1 - power, 0, 1)

    # handling the mouse grabbing

    @override
    def mouse_press_event(self, event: QMouseEvent):
        if not self.enabled:
            super().mouse_press_event(event)
            return

        mouse_pos = event.local_pos().to_point()

        if self.__is_in_handle(mouse_pos):
            # start grabbing the handle
            self.grab_mouse()
            self.__is_holding = True
            event.accept()
            return

        super().mouse_press_event(event)

    @override
    def mouse_move_event(self, event: QMouseEvent):
        if self.__is_holding:
            self.power = self.__from_point_to_power(event.local_pos().to_point())
            event.accept()
            return

        super().mouse_move_event(event)

    @override
    def mouse_release_event(self, event: QMouseEvent):
        if not self.__is_holding:
            super().mouse_release_event(event)
            return

        power = self.__from_point_to_power(event.local_pos().to_point())

        # if you can release the cue, that implies that rule_set already exists.
        self.assign_rule_set()

        assert self.__ruleset is not None

        if power > self.MINUMUM_POWER and self.__ruleset.are_balls_stopped:
            # shoot only if the power is bigger than the minimum
            # and the balls arent moving
            self.onHandleShoot.emit(self.power)

        self.__is_holding = False
        # reset
        self.release_mouse()
        self.power = 0
        event.accept()

    @override
    def paint_event(self, event: QPaintEvent):
        super().paint_event(event)

        painter = QPainter(self)

        self.draw_background(painter)
        self.draw_handle(painter)

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        self.__bg_px = self.__bg_px_original.scaled(
            self.size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )  # pyright: ignore
        self.__handle_px = self.__handle_px_original.scaled_to_width(
            int(self.width * self.handle_width),
            Qt.TransformationMode.SmoothTransformation,
        )

    def resizeEvent(self, event: QResizeEvent):
        self.resize_event(event)

    def draw_background(self, painter: QPainter):
        painter.save()
        x = (self.width - self.__bg_px.width()) // 2
        y = (self.height - self.__bg_px.height()) // 2
        painter.draw_pixmap(x, y, self.__bg_px)
        painter.restore()

    def draw_handle(self, painter: QPainter):

        painter.save()
        width = self.width
        height = self.height

        relative_position = self.top_position + (
            self.bottom_position - self.top_position
        ) * (1 - self.power)

        # tranforming to absolute positioning

        absolute_position = QPoint(
            int(self.__bg_px.width() * self.left_margin),
            int(self.__bg_px.height() * relative_position),
        )
        # go to the left corner of the background pixmap
        painter.translate(width // 2, height // 2)
        painter.translate(-self.__bg_px.width() // 2, -self.__bg_px.height() // 2)
        painter.translate(absolute_position)
        painter.translate(-self.__handle_px.width() / 2, -self.__handle_px.height() / 2)
        self.__handle_position = painter.transform().map(QPoint(0, 0))
        painter.draw_pixmap(0, 0, self.__handle_px)
        painter.restore()
