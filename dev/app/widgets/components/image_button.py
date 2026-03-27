# this class is for implementing an image button
# it will be used in the starting uis

from typing import override
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QAbstractButton, QPushButton, QWidget


class QImageButton(QPushButton):
    def __init__(self,parent: QWidget, image_url: str):
        super().__init__(parent)

        from __feature__ import snake_case, true_property # pyright: ignore
        
        self.set_property("class","img_btn")
        
        # setting the image

        self.icon = QIcon(image_url)
        self.flat = True
        self.focus_policy = Qt.NoFocus
        self.icon_size = QSize(200,50)


