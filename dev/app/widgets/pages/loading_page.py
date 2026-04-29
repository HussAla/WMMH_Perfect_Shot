from typing import TYPE_CHECKING, override

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QLabel, QProgressBar, QVBoxLayout

from widgets.components.aspect_ratio_label import QAspectRatioLabel
from widgets.pages.abstract_page import QPage

if TYPE_CHECKING:
    from main import QPageHandler


class QLoadingPage(QPage):
    return_id = "player_name_page"
    page_id = "loading_page"

    def __init__(self, parent: "QPageHandler"):
        super().__init__(parent)

    @override
    def _render_ui(self):
        from __feature__ import snake_case, true_property  # pyright: ignore

        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.set_alignment(Qt.AlignmentFlag.AlignCenter)
        self.__main_layout.spacing = 24

        self.__logo_label = QAspectRatioLabel(self, ":/main_logo")
        self.__logo_label.fixed_size = QSize(520, 220)
        self.__logo_label.alignment = Qt.AlignmentFlag.AlignCenter

        self.__loading_label = QLabel("Chargement...", self)
        self.__loading_label.alignment = Qt.AlignmentFlag.AlignCenter
        self.__loading_label.set_property("class", "loading_label")  # pyright: ignore

        self.__progress_bar = QProgressBar(self)
        self.__progress_bar.minimum = 0
        self.__progress_bar.maximum = 0
        self.__progress_bar.text_visible = False
        self.__progress_bar.fixed_width = 360

        self.__main_layout.add_widget(self.__logo_label)
        self.__main_layout.add_widget(self.__loading_label)
        self.__main_layout.add_widget(self.__progress_bar)

    @override
    def _handle_widgets(self):
        pass
