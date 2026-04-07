# this page shows the actual game 
# it only assembles each components together.

# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from typing import TYPE_CHECKING, override

from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget
from widgets.objects.controller import QController
from widgets.objects.game_overlay import QGameOverlay
from engine.physics_objects import QCue
from engine.player_profile import Profile, ProfileManager

# widgets imports

from widgets.components.game.pool_table import QPoolTable, QPoolTableContainer
from widgets.components.profile_label import QProfileContainer
from widgets.components.aspect_ratio_label import QAspectRatioWidget
from widgets.pages.abstract_page import QPage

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

        self.__profile_container = QProfileContainer(self,None)
        
        self.__pool_container = QPoolTableContainer(self)

        
    
        # CONTROLS
        self.__controller = QController(self,self.__pool_container) # TODO: second argument must a game overlay
        # CONTROLS
        self.__cue : QCue = QCue(self._parent)
        self.__controller = QController(self,self.__cue)
        self.__pool_label = QPoolTable(self, self.__controller)
        
        
        # MAIN LAYOUT
        self.__main_layout.add_widget(self.__profile_container)
        self.__main_layout.add_widget(self.__pool_container)

        # GAME OVERLAY (drawing)
        self.__game_overlay = QGameOverlay(self)
    def __clear_game(self):
        # TODO: implement a function that clears the objects to the point it will be ready to restart
        pass
    
    def init_game(self,pm: ProfileManager):
        self.__clear_game()
        self.__profile_manager = pm
        # TODO: update the UI's so that it matches the player's name.

        # creating the profile UI
        self.__profile_container.update_data(pm)

    @override
    def _handle_widgets(self):
        pass
