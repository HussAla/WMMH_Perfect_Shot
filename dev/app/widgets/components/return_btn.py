from __future__ import annotations

from typing import TYPE_CHECKING
from PySide6.QtCore import QSize, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget

if TYPE_CHECKING:
    from main import QPageHandler


class QReturnBtn(QWidget):
    onClicked: Signal = Signal()
    def __init__(self,parent,page_handler: QPageHandler):
        from __feature__ import snake_case, true_property

        super().__init__(parent)
        self.__parent = parent
        self.__page_handler = page_handler
        self.__render_ui()

    def __render_ui(self):

        self.__main_layout = QHBoxLayout(self)

        # creating an image button (hacky)
        self.__image_btn = QPushButton(self)
        self.__image_btn.icon = QIcon(":/return_img")
        self.__image_btn.icon_size = QSize(200,60)
        self.__image_btn.flat = True

        # adding the childs

        self.__main_layout.add_widget(self.__image_btn)

        # linking the signal
        self.__image_btn.clicked.connect(lambda: self.__page_handler.go_to_page_from_id(self.__parent.return_id))
        
