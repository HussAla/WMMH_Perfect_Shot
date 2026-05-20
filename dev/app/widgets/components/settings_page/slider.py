# custom slider
from typing import TYPE_CHECKING, override

from numpy import clip
from PySide6.QtCore import QPoint, QRect, QSize, Signal, Slot
from PySide6.QtGui import QMouseEvent, QPainter, QPaintEvent, QPixmap, QResizeEvent, Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget
from widgets.components.settings_page.switch import QSwitchWidget

if TYPE_CHECKING:
    from widgets.components.settings_page.settings_section import QSettingsSection


class QCustomSliderWidget(QWidget):
    onValueChanged: Signal = Signal(float)
    onValueCommitted: Signal = Signal(float)
    ROW_HEIGHT = 74

    def __init__(
        self,
        parent: "QWidget",
        text: str,
        default_value: int = 0,
        is_percentage: bool = True,
        minimum: int = 0,
        maximum: int = 1,
        step: int = 0,
        is_float=False,
    ):

        from __feature__ import snake_case, true_property

        super().__init__(parent)

        # properties
        self.__min = minimum
        self.__max = maximum
        self.__is_percentage = is_percentage
        self.__step = step
        self.__default_value = default_value
        self.__is_float = is_float

        self.__text = text

        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QHBoxLayout(self)

        self.__buddy = QLabel(self)
        self.__buddy.set_property("class", "settings_buddy")  # pyright: ignore
        self.__slider = QCustomSlider(
            self, self.__is_percentage, self.__min, self.__max, self.__step
        )
        # set the default value
        distance = self.__max - self.__min
        self.__slider.value = (
            self.__default_value / 100
            if self.__is_percentage
            else (self.__default_value - self.__min) / distance
            if distance
            else 0.0
        )  # needed conversion

        self.__main_layout.add_stretch(1)
        self.__main_layout.add_widget(self.__buddy)
        self.__main_layout.add_widget(self.__slider)
        self.__main_layout.add_stretch(1)

        self.set_text(self.__text)

        self.__slider.onValueChanged.connect(self.__on_slider_value_changed)
        self.__slider.onValueCommitted.connect(self.__on_slider_value_committed)

    @Slot(float)
    def __on_slider_value_changed(self, _value: float):
        self.set_text(self.__text)
        self.onValueChanged.emit(self.value)

    @Slot(float)
    def __on_slider_value_committed(self, _value: float):
        self.onValueCommitted.emit(self.value)

    @property
    def value(self) -> float:
        if self.__slider.is_percentage:
            return self.__slider.value

        distance = self.__max - self.__min
        return self.__min + distance * self.__slider.value

    @value.setter
    def value(self, value: float):
        if self.__slider.is_percentage:
            self.__slider.value = value
            return

        distance = self.__max - self.__min
        self.__slider.value = (value - self.__min) / distance if distance else 0.0

    @Slot(str)
    def set_text(self, value: str):
        self.text = value

    @property
    def text(self) -> str:
        return self.__text

    @text.setter
    def text(self, value: str):
        if self.__slider.is_percentage:
            value = f"{value} [{(self.__slider.value * 100):.2f} %]"
        else:
            # this is not a percentage
            distance = self.__max - self.__min
            value_to_show = self.__min + distance * self.__slider.value
            shown_value = (
                f"{value_to_show:.2f}" if self.__is_float else str(round(value_to_show))
            )
            value = f"{value} [{shown_value}]"

        self.__buddy.text = value

    def link(self, switch: QSwitchWidget):
        switch.onValueChanged.connect(self.on_switched)

    @Slot(bool)
    def on_switched(self, value: bool):
        # executes each time a linked switch toggles
        self.enabled = value


class QCustomSlider(QWidget):
    onValueChanged: Signal = Signal(float)
    onValueCommitted: Signal = Signal(float)

    START_POSITION: float = 0.1
    END_POSITION: float = 0.9

    def __init__(
        self,
        parent: QCustomSliderWidget,
        is_percentage: bool = True,
        minimum: int = 0,
        maximum: int = 1,
        step: int = 0,
    ):
        # if you want to show a percentage, the other arguments are useless
        super().__init__(parent)

        self.__value = 0
        self.__is_grabbing = False
        self.__drag_offset_x = 0

        self.__min = minimum
        self.__max = maximum
        self.__is_percentage = is_percentage
        self.__step = step

        self.__original_bg = QPixmap(":/slider_bg")
        self.__original_handle = QPixmap(":/slider_handle")
        self.__bg = QPixmap()
        self.__handle: QPixmap = QPixmap()

        self.__handle_rect: QRect = QRect()

        self.update()

    @override
    def size_hint(self, /) -> QSize:  # pyright: ignore
        return QSize(360, 56)

    @override
    def resize_event(self, event: QResizeEvent, /) -> None:
        super().resize_event(event)

        self.__bg = self.__original_bg.scaled(
            self.size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        handle_size = QSize(self.__bg.height(), self.__bg.height())
        self.__handle = self.__original_handle.scaled(
            handle_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    @override
    def paint_event(self, event: QPaintEvent):
        super().paint_event(event)

        painter = QPainter(self)
        # first draw the background

        painter.save()

        painter.translate(self.width / 2, self.height / 2)
        painter.translate(-self.__bg.width() / 2, -self.__bg.height() / 2)

        painter.draw_pixmap(0, 0, self.__bg)  # pyright: ignore

        painter.restore()

        # then the handle

        painter.save()

        middle = QPoint(self.width // 2, self.height // 2)

        start_point = (
            middle
            - QPoint(self.__bg.width() // 2, 0)
            + QPoint(self.__handle.width() // 2, 0)
        )
        end_point = (
            middle
            + QPoint(self.__bg.width() // 2, 0)
            - QPoint(self.__handle.width() // 2, 0)
        )
        current_x = start_point.x() + int(
            (end_point.x() - start_point.x()) * self.__value
        )
        current_pos = QPoint(current_x, middle.y())

        self.__handle_rect = QRect(
            current_pos
            - QPoint(self.__handle.width() // 2, self.__handle.height() // 2),
            self.__handle.size(),
        )

        painter.translate(current_pos)
        painter.translate(-self.__handle.width() / 2, -self.__handle.height() / 2)

        painter.draw_pixmap(0, 0, self.__handle)

        painter.restore()

    @override
    def mouse_press_event(self, event: QMouseEvent, /) -> None:

        if event.buttons() & Qt.MouseButton.LeftButton:
            if self.__handle_rect.contains(event.pos()):
                self.__drag_offset_x = event.pos().x() - self.__handle_rect.center().x()
            else:
                self.__drag_offset_x = 0
                self.__set_value_from_x(event.pos().x())
            self.__is_grabbing = True
            self.grab_mouse()
            event.accept()
            return

        event.ignore()

    @override
    def mouse_release_event(self, event: QMouseEvent):

        if self.__is_grabbing:
            self.__is_grabbing = False
            self.__drag_offset_x = 0
            self.release_mouse()
            self.onValueCommitted.emit(self.__value)
            event.accept()
            return

        event.ignore()

    @override
    def mouse_move_event(self, event: QMouseEvent):
        # this event gets fired by default only when the a mouse button is pressed
        if event.buttons() & Qt.MouseButton.LeftButton and self.__is_grabbing:
            self.__set_value_from_x(event.pos().x() - self.__drag_offset_x)
            event.accept()
            return
        event.ignore()

    def __set_value_from_x(self, x: int):
        track_left = self.width // 2 - self.__bg.width() // 2
        track_right = track_left + self.__bg.width()
        minimum = track_left + self.__handle.width() // 2
        maximum = track_right - self.__handle.width() // 2

        new_value = (x - minimum) / (maximum - minimum)
        new_value = clip(new_value, 0, 1)

        if not self.__is_percentage and self.__step > 0:
            # snap to the nearest step
            step = 1 / self.__step
            n_step = round(new_value / step)
            new_value = n_step * step

        self.value = new_value

    @property
    def value(self) -> float:
        return self.__value

    @value.setter
    def value(self, value: float):
        self.__value = value
        self.onValueChanged.emit(value)
        self.update()

    @property
    def is_percentage(self) -> bool:
        return self.__is_percentage

    @property
    def minimum(self) -> int:
        return self.__min

    @property
    def maximum(self) -> int:
        return self.__max
