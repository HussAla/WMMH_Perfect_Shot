# this widget handles the player's GUI stats



from PySide6.QtCore import QMargins
from PySide6.QtWidgets import QVBoxLayout, QWidget

from engine.managers.profile_manager import Profile


class QProfileWidget(QWidget):
    def __init__(self,parent:QWidget, profile: Profile):
        super().__init__(parent);
        
        self._render_ui();

    def _render_ui(self):
        
        # creating the main layout
        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0,0,0,0); # pyright: ignore
        self.__main_layout.spacing = 0 # no gap between widgets

        
class QProfileContainer(QWidget):
    
    def __init__(self,parent: QWidget):
        super().__init__(parent);

        self.__render_ui();


    def __render_ui(self):
        pass


