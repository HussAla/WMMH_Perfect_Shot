




from PySide6.QtWidgets import QVBoxLayout
from widgets.components.absolute_position import QAbsolutePositionWidget
from widgets.components.aspect_ratio_label import QAspectRatioLabel
from widgets.pages.player_name_page import QPlayerNamePage


class QCustomDropdown(QAbsolutePositionWidget):

    def __init__(self, parent: QPlayerNamePage):
        from __feature__ import snake_case, true_property  # pyright: ignore
        super().__init__(parent)

        self.__render_ui()

    def __render_ui(self):

        # setting the background image
        self.__main_layout = QVBoxLayout(self)
        self.__bg = QAspectRatioLabel(self,":/dropdown_bg")

        self.__main_layout.add_widget(self.__bg)

        self.__content = QAbsolutePositionWidget()



