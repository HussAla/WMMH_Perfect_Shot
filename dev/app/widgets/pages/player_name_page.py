# this file handles the player naming


from typing import TYPE_CHECKING, override
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QSizePolicy, QVBoxLayout, QWidget

# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from widgets.components.create_btn import QCreateButton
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
        from __feature__ import snake_case, true_property # pyright: ignore

        self.__main_layout = QVBoxLayout(self)

        # title

        self.__page_title = QPageTitle(self,":/nouvelle_partie_title")
        
        # player container
        self.__player_name_container = QWidget(self)
        self.__player_name_container_layout = QHBoxLayout(self.__player_name_container)

        self.__player_1_label = QInputLabel(self.__player_name_container,":/joueur_1_label","")
        self.__player_2_label = QInputLabel(self.__player_name_container,":/joueur_2_label","")
        
        # create button

        self.__create_widget = QCreateButton(self)

        # return button

        self.__return_btn = QReturnBtn(self,self._parent)
                       
        # handling the player names widget
        self.__player_name_container_layout.add_stretch(2)
        self.__player_name_container_layout.add_widget(self.__player_1_label)
        self.__player_name_container_layout.add_stretch(1)
        self.__player_name_container_layout.add_widget(self.__player_2_label)
        self.__player_name_container_layout.add_stretch(2)
        
        # adding player container parents
        self.__main_layout.add_widget(self.__page_title)
        self.__main_layout.add_widget(self.__player_name_container,1)
        # handling the player names container
        # stretch needs to be added in order for it to be centered

        self.__main_layout.add_widget(self.__create_widget)
        # lastly add the return button
        self.__main_layout.add_widget(self.__return_btn)

        # remove the margins
        self.set_contents_margins(0,0,0,0)

