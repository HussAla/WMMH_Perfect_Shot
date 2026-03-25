from PySide6.QtCore import QMargins, QMarginsF, Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QSizePolicy, QVBoxLayout, QWidget

from widgets.components.aspect_ratio_label import QAspectRatioLabel, QAspectRatioWidget


class QInputLabel(QWidget):
    def __init__(self,parent,image_url : str, placeholder: str):
        super().__init__(parent)
        
        from __feature__ import snake_case, true_property # pyright: ignore
        # private properties
        self.__image_url = image_url
        self.__placeholder_text = placeholder
        self.__parent = parent
        # rendering the ui
        self.__render_ui()

    def __render_ui(self):
        self.contents_margins = QMargins(0,0,0,0) # pyright: ignore
        self.__main_layout = QVBoxLayout(self)
        self.maximum_height = 200       
        # debug
        # the tag near it
        self.__label_container = QAspectRatioWidget(self,self.__image_url)

        # i didn't use qss so that i could keep the aspect ratio of the image.
        # the parent of the input will be a normal widget
        self.__input_container = QWidget(self)
        self.__input_container_layout = QVBoxLayout(self.__input_container)       
        self.__input_bg = QAspectRatioLabel(self.__input_container,":/input_bg")
        self.__input_container_layout.add_widget(self.__input_bg)
        self.__input_container_layout.contents_margins = QMargins(0,0,0,0)        # pyright: ignore
        
        # now for the qline edit
        self.__input_bg_layout = QHBoxLayout(self.__input_bg)
        self.__line_edit = QLineEdit(self.__placeholder_text,self.__input_bg)
        self.__line_edit.frame = False
        self.__line_edit.object_name = "line_edit_bg"
        self.__input_bg_layout.add_widget(self.__line_edit)
        self.__input_bg_layout.contents_margins = QMargins(50,0,50,0)        # pyright: ignore
        self.__line_edit.placeholder_text = self.__placeholder_text
        self.__main_layout.add_widget(self.__label_container)
        self.__main_layout.add_widget(self.__input_container)
