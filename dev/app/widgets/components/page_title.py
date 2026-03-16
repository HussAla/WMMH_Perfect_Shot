

from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget


class QPageTitle(QWidget):
    def __init__(self,parent: QWidget,image_url: str):
        super().__init__(parent)
        from __feature__ import snake_case, true_property

        self.__image_url = image_url
        self.__render_ui()
    def __render_ui(self):
        
        self.__main_layout = QVBoxLayout(self)

        # making the title label

        self.__label = QLabel("",self)
        self.__pix_map = QPixmap(self.__image_url)
        self.__label.pixmap = self.__pix_map
        self.__label.set_property("class","page_title") # setting the class for the qss

        # adding the widget

        self.__main_layout.add_widget(self.__label)

