# this file handles the player naming


from typing import TYPE_CHECKING, override
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QVBoxLayout, QWidget

# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from widgets.pages.abstract_page import QPage
from widgets.components.input_label import QInputLabel
from widgets.components.page_title import QPageTitle
from widgets.components.return_btn import QReturnBtn


if TYPE_CHECKING:
    from main import QPageHandler

class QPlayerNamePage(QPage):
    page_id: str = "player_name_page" # unique id
    return_id: str = "main_page" # return id

    def __init__(self,parent: 'QPageHandler'):
        super().__init__(parent)
    
    @override
    def _handle_widgets(self):
        pass

    def _render_ui(self):
        from __feature__ import snake_case, true_property

        self.__main_layout = QVBoxLayout(self)
        
        # player container
        self.__player_name_container = QWidget(self)
        self.__player_name_container_layout = QHBoxLayout(self.__player_name_container)

        self.__player_1_label = QInputLabel(self.__player_name_container,"Joueur 1 : ","")
        self.__player_2_label = QInputLabel(self.__player_name_container,"Joueur 2 : ","")

        # return button

        self.__return_btn = QReturnBtn(self,self._parent)
                       
        # title
        
        self.__page_title = QPageTitle(self,":/nouvelle_partie_title")
        
        # adding player container parents
        self.__main_layout.add_widget(self.__page_title)
        self.__main_layout.add_stretch()
        self.__main_layout.add_widget(self.__player_name_container)
        
        # handling the player names container
        # stretch needs to be added in order for it to be centered
        self.__player_name_container_layout.add_stretch(1)
        self.__player_name_container_layout.add_widget(self.__player_1_label,3)
        self.__player_name_container_layout.add_stretch(2)
        self.__player_name_container_layout.add_widget(self.__player_2_label,3)
        self.__player_name_container_layout.add_stretch(1)
        self.__main_layout.add_stretch()

        # lastly add the return button
        self.__main_layout.add_widget(self.__return_btn)

        # remove the margins
        self.set_contents_margins(0,0,0,0)

