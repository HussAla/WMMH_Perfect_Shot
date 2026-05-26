from typing import override

from PySide6.QtCore import QMargins, QMarginsF, QPoint, QPointF, QSizeF, Qt, QTimer
from PySide6.QtGui import QFont, QResizeEvent
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from widgets.components.absolute_position import (
    QAbsolutePositionTuner,
    QAbsolutePositionWidget,
)
from widgets.components.aspect_ratio_label import QAspectRatioLabel, QAspectRatioWidget

MAX_NAME_SIZE = 10  # the maximum supported name length (in characters)


class QCustomInput(QAspectRatioLabel):
    # valeur obtenus par essai erreur
    RELATIVE_SIZE = QSizeF(0.709, 0.45)
    RELATIVE_POSITION = QPointF(0.16, 0.241)

    def __init__(self, parent: QWidget, placeholder: str):
        super().__init__(parent, ":/input_bg")
        self.alignment = Qt.AlignmentFlag.AlignTop
        self.__container = QAbsolutePositionWidget(self)
        self.__container_layout = QVBoxLayout(self.__container)
        self.__container_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__container_layout.spacing = 0

        self.__input = QLineEdit(self.__container)
        self.__input.font = QFont("Cinzel", weight=3)
        self.__input.frame = False
        self.__input.size_policy = QSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )  # pyright: ignore
        self.__input.placeholder_text = placeholder

        self.__container.relative_size = self.RELATIVE_SIZE
        self.__container.relative_position = self.RELATIVE_POSITION
        self.__container_layout.add_widget(self.__input)
        self.update_overlay()
        QTimer.single_shot(0, self.update_overlay)

    @property
    def profile_name(self) -> str:
        return self.__input.text

    def update_overlay(self):
        pixmap = self.pixmap
        if pixmap is None or pixmap.is_null():
            return

        self.__container.reference_size = pixmap.size()
        self.refresh_font()
        self.__container.absolute_position = QPoint(0, 0)

    def refresh_font(self):
        pixmap = self.pixmap
        if pixmap is None or pixmap.is_null():
            return

        font = self.__input.font
        font.set_pixel_size(max(12, int(pixmap.height() * 0.18)))
        self.__input.font = font

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        self.update_overlay()


class QInputLabel(QWidget):
    def __init__(self, parent, image_url: str, placeholder: str):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        # private properties
        self.__image_url = image_url
        self.__placeholder = placeholder or "Votre nom ici"
        # rendering the ui
        self.__render_ui()

    def __render_ui(self):
        self.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.spacing = 0
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright:ignore
        # debug
        # the tag near it
        self.__label_container = QAspectRatioLabel(self, self.__image_url)
        self.__label_container.alignment = (
            Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter
        )
        # i didn't use qss so that i could keep the aspect ratio of the image.
        # the parent of the input will be a normal widget

        self.__input = QCustomInput(self, self.__placeholder)
        # finally adding the widgets
        self.__main_layout.add_widget(self.__label_container, 1)
        self.__main_layout.add_widget(self.__input, 1)

    def validate_name(self) -> bool:
        # a method that validates if the input matches the name constraint
        # we won't need regex for now since we are only accepting alpha characters (Aa-Zz)
        return self.__input.profile_name.isalpha()

    @property
    def profile_name(self) -> str:
        return self.__input.profile_name

    def refresh_font(self):
        self.__input.refresh_font()

    def _suggest_profile_names(self, profile_pattern: str) -> list[str]:
        pass

    def _update_suggestions(self):
        pass
