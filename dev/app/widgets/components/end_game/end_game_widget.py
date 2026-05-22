from typing import TYPE_CHECKING, cast

from PySide6.QtCore import QMargins, QPointF, QSize, QSizeF
from PySide6.QtWidgets import QHBoxLayout, QWidget
from widgets.components.absolute_position import (
    QAbsolutePositionTuner,
    QAbsolutePositionWidget,
)
from widgets.components.aspect_ratio_label import QAspectRatioLabel
from widgets.components.end_game.heatmaps import QTableHeatmapOverlay

if TYPE_CHECKING:
    from widgets.objects.game_overlay import QGame


class QHeatmapTitle(QAbsolutePositionWidget):
    RELATIVE_POSITION = QPointF(0.5, 0.1)
    HIDDEN_POSITION = QPointF(0.5, -0.1)
    RELATIVE_SIZE = QSizeF(0.2, 0.1)

    def __init__(self, parent: QWidget):
        super().__init__(parent)

        self.__render_ui()

    def __render_ui(self):

        # assigning position and size
        self.relative_size = self.RELATIVE_SIZE
        self.relative_position = self.RELATIVE_POSITION

        self.anchor_point = QPointF(0.5, 0)

        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__logo = QAspectRatioLabel(self, ":/heat_map_title")

        self.__main_layout.add_widget(self.__logo)


class QQuitButton(QAbsolutePositionWidget):
    RELATIVE_POSITION = QPointF(0.5, 0.1)
    HIDDEN_POSITION = QPointF(0.5, -0.1)
    RELATIVE_SIZE = QSizeF(0.2, 0.1)

    def __init__(self, parent: QWidget):
        super().__init__(parent)

        self.__render_ui()

    def __render_ui(self):

        # assigning position and size
        self.relative_size = self.RELATIVE_SIZE
        self.relative_position = self.RELATIVE_POSITION

        self.anchor_point = QPointF(0.5, 0)

        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__logo = QAspectRatioLabel(self, ":/heat_map_title")

        self.__main_layout.add_widget(self.__logo)


class QHeatmapWidget(QAbsolutePositionWidget):
    RELATIVE_POSITION = QPointF(0.5, 0.1)
    HIDDEN_POSITION = QPointF(0.5, -0.1)
    RELATIVE_SIZE = QSizeF(0.2, 0.1)

    def __init__(self, parent: QWidget):
        super().__init__(parent)

        self.__render_ui()

    def __render_ui(self):
        self.__main_layout = QHBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__bg = QAspectRatioLabel(self, ":/heat_map_background")
        self.__content = QAbsolutePositionWidget(self)


class QEndGameWidget(QAbsolutePositionWidget):
    def __init__(self, parent: "QGame"):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        self.__render_ui()

    def __render_ui(self):

        # make it take the whole screen
        self.relative_size = QSizeF(1, 1)

        self.__heat_map_title = QHeatmapTitle(self)
        self.__temp = QAbsolutePositionTuner(self.__heat_map_title)
        self.__heat_map = QTableHeatmapOverlay(cast("QGame", self.parent()))

    def open_ui(self):
        pass
