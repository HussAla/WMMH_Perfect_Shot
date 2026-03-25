

from PySide6.QtCore import QMargins, QSize, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from widgets.components.aspect_ratio_label import QAspectRatioLabel


class QPageTitle(QWidget):
    def __init__(self,parent: QWidget,image_url: str):
        super().__init__(parent)
        from __feature__ import snake_case, true_property

        self.__image_url = image_url
        self.__render_ui()
        self.set_property("class","debug")
    def __render_ui(self):
        
        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0,0,0,0)
        # making the title label
        self.__label = QAspectRatioLabel(self,self.__image_url)
        self.__label.set_property("class","page_title") # setting the class for the qss
        # adding the widget
        self.minimum_height = 100
        self.__main_layout.add_widget(self.__label,alignment=Qt.AlignmentFlag.AlignCenter)
