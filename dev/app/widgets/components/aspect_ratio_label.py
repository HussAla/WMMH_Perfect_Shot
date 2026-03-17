# i had trouble making an image without it stretching and thus losing its quality

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QLabel


class QAspectRatioLabel(QLabel):
    def __init__(self, image_url: str, parent):
        super().__init__(parent)

        from __feature__ import snake_case, true_property

        self.pixmap_original = QPixmap(image_url)
        self.__parent = parent
    def resize_event(self, event):
        if not self.pixmap_original.is_null():
            scaled = self.pixmap_original.scaled(
                    self.__parent.size,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
            self.pixmap = scaled


