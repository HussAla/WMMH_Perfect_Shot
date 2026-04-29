# this file handles the player naming


from typing import TYPE_CHECKING, override
from PySide6.QtCore import QTimer, Qt, Slot
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QSizePolicy, QVBoxLayout, QWidget

# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from engine.player_profile import Profile, ProfileManager
from widgets.pages.game_page import QGamePage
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
    
    @Slot()
    def create_game(self):
        # this slot handles the game creation.
        
        # create first the profiles
        profile_manager: ProfileManager = self.create_profile_manager()
        
        self.go_to_page_from_id("loading_page")
        game_page: QGamePage = self.get_page_from_id("game_page")
        
        game_page.init_game(profile_manager)
        QTimer.single_shot(1000,lambda: self.go_to_page_from_id("game_page"))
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
        self.__create_widget.onClick.connect(self.create_game)

        # return button

        self.__return_btn = QReturnBtn(self,self._parent)
                       
        # handling the player names widget
        self.__player_name_container_layout.add_stretch(2)
        self.__player_name_container_layout.add_widget(self.__player_1_label,3)
        self.__player_name_container_layout.add_stretch(1)
        self.__player_name_container_layout.add_widget(self.__player_2_label,3)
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

    def create_profile_manager(self) -> ProfileManager:

        if not self.__player_2_label.validate_name() and not self.__player_2_label.validate_name():
            # TODO: warn the user that the name is not valid
            pass
            
        profile_1 = Profile(self.__player_1_label.profile_name)
        profile_2 = Profile(self.__player_2_label.profile_name)

        profile_manager = ProfileManager()

        # loading the profiles first
        profile_manager.load_profiles()

        # then add the new profiles
        profile_manager.add_profile(profile_1)
        profile_manager.add_profile(profile_2)

        return profile_manager




