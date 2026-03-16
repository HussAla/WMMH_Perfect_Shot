# this class implements a custom styled QLineEdit

from PySide6.QtWidgets import QLineEdit


class QInputLabel(QLineEdit):
    def __init__(self,parent):
        super().__init__()
        
        from __feature__ import snake_case, true_property
        
        self.frame = False
        self.__render_ui()

    def __render_ui(self):
        pass
    
