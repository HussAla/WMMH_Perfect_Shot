# must be parented to an overlay taking the whole screen for both classes
from typing import TYPE_CHECKING, override

from PySide6.QtCore import QMargins, QPointF, QSize, QSizeF, Signal
from PySide6.QtGui import QMouseEvent
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QHBoxLayout
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.components.aspect_ratio_label import QAspectRatioLabel


class QSettingsBtn(QAbsolutePositionWidget):
    onClicked: Signal = Signal()

    def __init__(self, parent: QQuickWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.absolute_size = QSize(35, 35)
        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__label = QAspectRatioLabel(self, ":/settings_btn")

        self.__main_layout.add_widget(self.__label)

    @override
    def mouse_press_event(self, event: QMouseEvent):
        self.onClicked.emit()
        event.accept()


class QSettingsWidget(QAbsolutePositionWidget):
    RELATIVE_SIZE = QSizeF(0.5, 0.3)
    RELATIVE_POSITION = QPointF(0.5, 0.5)

    CONTENT_RELATIVE_SIZE = QSizeF()
    CONTENT_RELATIVE_POSITION = QPointF()

    def __init__(self, parent: "QQuickWidget"):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.anchor_point = QPointF(0.5, 0.5)
        self.relative_position = self.RELATIVE_POSITION
        self.relative_size = self.RELATIVE_SIZE

        self.__render_ui()

    def __render_ui(self):

        self.__content = QAbsolutePositionWidget(self)

        self.__content.relative_size = self.CONTENT_RELATIVE_SIZE
        self.__content.relative_position = self.CONTENT_RELATIVE_POSITION
