# this page shows the actual game 
# it only assembles each components together.

# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from typing import TYPE_CHECKING, override

from PySide6.QtWidgets import QVBoxLayout, QWidget
from widgets.components.profile_label import QProfileContainer
from engine.player_profile import Profile, ProfileManager
from widgets.components.aspect_ratio_label import QAspectRatioWidget
from widgets.pages.abstract_page import QPage
from widgets.components.input_label import QInputLabel
from widgets.components.page_title import QPageTitle
from widgets.components.return_btn import QReturnBtn

if TYPE_CHECKING:
    from main import QPageHandler

class QGamePage(QPage):
    return_id = "main_page"
    page_id = "game_page"

    def __init__(self, parent: 'QPageHandler'):
        super().__init__(parent)
        self.__profile_manager: ProfileManager
        
    
    @override
    def _render_ui(self):
        # this renders only general components.

        from __feature__ import snake_case, true_property # pyright: ignore
        
        self.__main_layout = QVBoxLayout(self)
        
        self.__pool_label = QAspectRatioWidget(self,":/pool_table")
        

        self.__main_layout.add_widget(self.__pool_label)
        
    def __clear_game(self):
        # TODO: implement a function that clears the objects to the point it will be ready to restart
        pass
    
    def init_game(self,pm: ProfileManager):
        self.__clear_game()
        self.__profile_manager = pm
        # TODO: update the UI's so that it matches the player's name.

        # creating the profile UI
        self.__profile_container = QProfileContainer(self,pm)
        
        self.__main_layout.insert_widget(0,self.__profile_container)

    @override
    def _handle_widgets(self):
        pass
