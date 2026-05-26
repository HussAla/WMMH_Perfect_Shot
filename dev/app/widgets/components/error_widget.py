from enum import Enum
from typing import override

from PySide6.QtCore import QMargins, QPointF, QSizeF, QTimer, Slot
from PySide6.QtGui import QFont, QResizeEvent, Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
from widgets.components.absolute_position import (
    QAbsolutePositionTuner,
    QAbsolutePositionWidget,
)
from widgets.components.aspect_ratio_label import QAspectRatioLabel, QAspectRatioWidget
from widgets.components.image_button import QImageButton
from widgets.pages.abstract_page import QPage


class ErrorMessage(Enum):
    INVALID_NAME = "Nom de joueur invalide"
    INVALID_BET = "La mise est invalide"


class QErrorWidget(QAbsolutePositionWidget):
    RELATIVE_SIZE = QSizeF(0.767, 0.5)
    RELATIVE_POSITION = QPointF(0.123, 0.311)

    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.relative_size = QSizeF(0.5, 0.5)
        self.relative_position = QPointF(0.5, 0.5)
        self.anchor_point = QPointF(0.5, 0.5)

        # make it invisible by default
        self.visible = False

        self.__render_ui()

    def __render_ui(self):
        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__main_layout.spacing = 0

        # designing the background
        self.__bg = QAspectRatioLabel(self, ":/attention")  # TODO: add an image

        # creating the content container
        self.__content_container = QAbsolutePositionWidget(self.__bg)
        self.__content_container.relative_position = self.RELATIVE_POSITION
        self.__content_container.relative_size = self.RELATIVE_SIZE

        # now for the actual content

        self.__content_layout = QVBoxLayout(self.__content_container)

        self.__text_label = QLabel(self.__content_container)
        self.__text_label.text = "Hello World!"
        self.__ok_btn = QImageButton(self.__content_container, ":/ok_btn")

        # font

        self.__text_label.style_sheet = "color: white;"

        font = QFont()
        font.set_pixel_size(20)
        font.set_family("Cinzel")
        font.set_italic(True)

        self.__text_label.font = font

        self.__main_layout.add_widget(self.__bg)
        self.__content_layout.add_widget(self.__text_label)
        self.__content_layout.add_widget(
            self.__ok_btn, alignment=Qt.AlignmentFlag.AlignRight
        )

        QTimer.single_shot(0, self.update_layout)
        self.__ok_btn.clicked.connect(self.toggle_visibility)

    @Slot()
    def toggle_visibility(self):
        self.visible = not self.visible

    def pop_up(self, message: ErrorMessage):
        self.visible = True
        self.parent().raise_()
        self.raise_()
        self.__text_label.text = message.value

    def update_layout(self):
        pixmap = self.__bg.pixmap
        if pixmap is None or pixmap.is_null():
            return

        self.__content_container.reference_size = pixmap.size()
        self.__content_container.absolute_position = self.__bg.pixmap_position

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        QTimer.single_shot(0, self.update_layout)
