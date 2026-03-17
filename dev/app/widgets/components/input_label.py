# this class implements a custom styled QLineEdit

from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QSizePolicy, QVBoxLayout, QWidget

from widgets.components.aspect_ratio_label import QAspectRatioLabel


class QInputLabel(QWidget):
    def __init__(self,parent,text: str, placeholder: str):
        super().__init__(parent)
        
        from __feature__ import snake_case, true_property

        # private properties
        self.__text = text
        self.__placeholder_text = placeholder
        self.__parent = parent

        # rendering the ui
        self.__render_ui()

    def __render_ui(self):
        self.__main_layout = QVBoxLayout(self)

        # the tag near it
        self.__label = QLabel(self.__text,self
                              );
        
        # the parent of the input will be a normal label
        self.__input_container = QWidget(self)
        self.__input_container.set_property("class","image_container")
        self.__input_container_layout = QHBoxLayout(self.__input_container)       
        self.__input_bg = QAspectRatioLabel(":/input_bg",self.__input_container)
        self.__input_container_layout.add_widget(self.__input_bg)
        
        # now for the qline edit
        self.__input_bg_layout = QHBoxLayout(self.__input_bg)
        self.__line_edit = QLineEdit(self.__placeholder_text,self.__input_bg)
        self.__line_edit.frame = False
        self.__input_bg_layout.add_widget(self.__line_edit)
       

        # we got to cheat to set the size policy because __features__ does not let us set an attriubute with 2 arguments
        QLineEdit.size_policy.fset(self.__line_edit,QSizePolicy.Expanding,QSizePolicy.Expanding)
#        self.__line_edit.size_policy = QSizePolicy.Expanding

        self.__main_layout.add_widget(self.__label)
        self.__main_layout.add_widget(self.__input_container)


        
