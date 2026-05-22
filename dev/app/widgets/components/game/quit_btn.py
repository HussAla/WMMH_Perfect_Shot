from typing import TYPE_CHECKING, cast

from PySide6.QtCore import QMargins, QPointF, QSize
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QHBoxLayout
from widgets.components.absolute_position import (
    QAbsolutePositionTuner,
    QAbsolutePositionWidget,
)
from widgets.components.aspect_ratio_label import QAspectRatioLabel
from widgets.components.image_button import QImageButton

if TYPE_CHECKING:
    from widgets.pages.game_page import QGamePage


class QQuitButton(QAbsolutePositionWidget):
    def __init__(self, parent: QQuickWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)

        self.__render_ui()

    def __render_ui(self):

        self.anchor_point = QPointF(0, 1)
        self.relative_position = QPointF(0, 1)
        self.absolute_size = QSize(200, 100)

        self.__tuner = QAbsolutePositionTuner(self)

        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__btn = QAspectRatioLabel(self, ":/quit_btn2")

        self.__main_layout.add_widget(self.__btn)

        # connecting the slots
        self.__btn.onClicked.connect(
            cast("QGamePage", self.parent().parent().parent()).save_and_quit
        )
