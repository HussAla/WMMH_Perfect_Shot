from PySide6.QtCore import QMargins
from PySide6.QtWidgets import QVBoxLayout, QWidget
from widgets.components.aspect_ratio_label import QAspectRatioLabel
from widgets.components.settings_page.slider import QCustomSliderWidget


class QSettingsSection(QWidget):
    def __init__(self, parent: QWidget, title_url: str):
        from __feature__ import snake_case, true_property

        super().__init__(parent)

        self.__title_url = title_url

        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__title_label = QAspectRatioLabel(self, self.__title_url)
        self.__title_label.set_fixed_height(60)

        self.__main_layout.add_widget(self.__title_label)

    @property
    def main_layout(self) -> QVBoxLayout:
        return self.__main_layout
