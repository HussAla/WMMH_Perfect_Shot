
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QWidget

from widgets.components.image_button import QImageButton


class QCreateButton(QWidget):
    onClick: Signal = Signal()
    def __init__(self,parent: QWidget):
        super().__init__(parent)

        self.__render_ui()

    def __render_ui(self):
        from __feature__ import snake_case, true_property # pyright: ignore
        
        self.__main_layout = QHBoxLayout(self)
        
        self.__button = QImageButton(self,":/create_btn")
        
        self.__main_layout.add_stretch(1)
        self.__main_layout.add_widget(self.__button)
        self.__button.clicked.connect(self.onClick.emit)
