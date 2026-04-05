# i had trouble making an image without it stretching and thus losing its quality

from PySide6.QtCore import QMargins, QSize, Qt
from PySide6.QtGui import QPixmap, QResizeEvent
from PySide6.QtWidgets import QLabel, QSizePolicy, QVBoxLayout, QWidget


# QLabels are hard to deal with, it is easier to use a container instead
class QAspectRatioWidget(QWidget):
    def __init__(self,parent,image_url: str):
        super().__init__(parent)
        from __feature__ import snake_case, true_property # pyright: ignore
        self.__layout = QVBoxLayout(self)
        self.__label = QAspectRatioLabel(self,image_url)

        self.__layout.add_widget(self.__label)

    @property
    def label(self):
        return self.__label



class QAspectRatioLabel(QLabel):
    def __init__(self, parent: QWidget,image_url: str):
        from __feature__ import snake_case, true_property
        super().__init__(parent)
        
        self.size_policy = QSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Expanding)
        self.alignment = Qt.AlignmentFlag.AlignCenter
        self.__pixmap_original = QPixmap(image_url)
        self.__parent = parent

    @property
    def pixmap_original(self) -> QPixmap:
        return self.__pixmap_original

    @pixmap_original.setter
    def pixmap_original(self,pixmap: QPixmap):
        self.__pixmap_original = pixmap
        self.resize_event(QResizeEvent(self.size,self.size))



    def resize_event(self, event: QResizeEvent):
        if not self.pixmap_original.is_null():
            scaled: QPixmap = None # pyright: ignore
            scaled =  self.pixmap_original.scaled(
                    self.__parent.size,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                    ) # pyright: ignore
            self.pixmap = scaled

        super().resize_event(event)
