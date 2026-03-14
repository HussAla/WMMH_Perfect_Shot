from __future__ import annotations

from typing import TYPE_CHECKING
from PySide6.QtCore import QMargins, QSize, Qt, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QWidget

if TYPE_CHECKING:
    from main import QPageHandler


class QReturnBtn(QFrame):
    onClicked: Signal = Signal()
    def __init__(self,parent: QWidget,page_handler: QPageHandler):
        from __feature__ import snake_case, true_property

        super().__init__(parent) 
        self.__parent = parent
        self.__page_handler = page_handler
        self.__render_ui()

    def __render_ui(self):
        self.__parent.layout().contents_margins = QMargins(0,0,0,0)
        self.__main_layout = QHBoxLayout(self)
        
        self.object_name = "return_bg"


        # creating an image button (hacky)
        self.__image_btn = QPushButton(self)
        self.__image_btn.icon = QIcon(":/return_img")
        self.__image_btn.icon_size = QSize(200,60)
        self.__image_btn.flat = True
        self.__image_btn.focus_policy = Qt.NoFocus
        self.__image_btn.object_name = "return_btn"
        # adding the childs
        
        self.__main_layout.add_widget(self.__image_btn)
        self.__main_layout.add_stretch()
        # linking the signal
        self.__image_btn.clicked.connect(lambda: self.__page_handler.go_to_page_from_id(self.__parent.return_id))
        
