from typing import TYPE_CHECKING, override

from PySide6.QtCore import QSize, Signal, Slot
from PySide6.QtGui import QMouseEvent, QPainter, QPaintEvent, QPixmap, QResizeEvent, Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

if TYPE_CHECKING:
    from widgets.components.settings_page.settings_section import QSettingsSection


class QSwitchWidget(QWidget):
    ROW_HEIGHT = 74

    def __init__(self, parent: "QWidget", text: str):
        from __feature__ import snake_case, true_property

        super().__init__(parent)

        self.__text = text

        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QHBoxLayout(self)

        self.__buddy = QLabel(self)
        self.__buddy.set_property("class", "settings_buddy")  # pyright: ignore

        self.__switch = QSwitch(self)

        self.__main_layout.add_stretch(1)
        self.__main_layout.add_widget(self.__buddy)
        self.__main_layout.add_widget(self.__switch)
        self.__main_layout.add_stretch(1)

        self.set_text(self.__text)
        self.onValueChanged = self.__switch.onValueChanged

    @property
    def switch(self) -> "QSwitch":
        return self.__switch

    @Slot(str)
    def set_text(self, value: str):
        self.text = value

    @property
    def text(self) -> str:
        return self.__text

    @text.setter
    def text(self, value: str):
        self.__buddy.text = value
        self.__text = value


class QSwitch(QWidget):
    onValueChanged: Signal = Signal(bool)

    def __init__(self, parent: QSwitchWidget, default_value: bool = True):
        super().__init__(parent)

        self.__checked = default_value

        self.__off = QPixmap()
        self.__off_original = QPixmap(":/off")

        self.__on = QPixmap()
        self.__on_original = QPixmap(":/on")

    @override
    def size_hint(self, /) -> QSize:  # pyright: ignore
        if not self.__on.is_null():
            return self.__on.size()
        return QSize(120, 44)

    @override
    def resize_event(self, event: QResizeEvent):

        self.__on = self.__on_original.scaled(
            self.size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )  # pyright: ignore

        self.__off = self.__off_original.scaled(
            self.size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )  # pyright: ignore

    @override
    def paint_event(self, event: QPaintEvent):

        painter = QPainter(self)

        pixmap = self.__on if self.__checked else self.__off

        painter.translate(self.width // 2, self.height // 2)
        painter.translate(-pixmap.width() // 2, -pixmap.height() // 2)

        painter.draw_pixmap(0, 0, pixmap)

    @override
    def mouse_press_event(self, event: QMouseEvent):

        if event.buttons() & Qt.MouseButton.LeftButton:
            # change state
            self.checked = not self.checked
            sound_manager = self.__find_sound_manager()
            if sound_manager:
                sound_manager.play_sound("On_Off_Switched")
            event.accept()
            return
        event.ignore()

    def __find_sound_manager(self):
        widget = self.parent()
        while widget is not None:
            sound_manager = getattr(widget, "sound_manager", None)
            if sound_manager is not None:
                return sound_manager
            widget = widget.parent()
        return None

    @property
    def checked(self) -> bool:
        return self.__checked

    @checked.setter
    def checked(self, value: bool):
        self.__checked = value
        self.onValueChanged.emit(value)
        self.update()
