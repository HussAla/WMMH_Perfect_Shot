# this page shows the actual game
# it only assembles each components together.

# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from typing import TYPE_CHECKING, override

from engine.player_profile import Profile, ProfileManager
from PySide6.QtCore import QMargins
from PySide6.QtGui import Qt
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget
from widgets.components.aspect_ratio_label import QAspectRatioWidget

# widgets imports
from widgets.components.game.pool_table import QCentralWidget
from widgets.components.profile_label import QProfileContainer
from widgets.objects.controller import QController
from widgets.objects.game_overlay import QGame
from widgets.pages.abstract_page import QPage

if TYPE_CHECKING:
    from main import QPageHandler


class QGamePage(QPage):
    return_id = "main_page"
    page_id = "game_page"

    def __init__(self, parent: "QPageHandler"):
        super().__init__(parent)
        self.__profile_manager: ProfileManager

    @override
    def _render_ui(self):
        # this renders only general components.

        from __feature__ import snake_case, true_property  # pyright: ignore
            
        # CONTROLS
        self.__pool_container = QCentralWidget(self)

        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore
        # GAME OVERLAY (3d)
        self.__game_overlay = QGame(self)
        self.__game_overlay.power_widget = self.__pool_container.power_widget
        self.__profile_container = QProfileContainer(self, None)
        self.__last_widget_test = QWidget(self)
        self.__last_widget_test.set_attribute(
            Qt.WidgetAttribute.WA_TranslucentBackground)
        # self.__controller = QController(self.__pool_container.pool_table)

        # MAIN LAYOUT
        self.__main_layout.add_widget(self.__game_overlay, 1)
        # GAME OVERLAY
        self.__game_overlay.quick_layout.add_widget(self.__profile_container)
        self.__game_overlay.quick_layout.add_widget(self.__pool_container)
        self.__game_overlay.quick_layout.add_widget(self.__last_widget_test)

    def __clear_game(self):
        # TODO: implement a function that clears the objects to the point it will be ready to restart
        pass

    def init_game(self, pm: ProfileManager):
        self.__clear_game()
        self.__profile_manager = pm
        # TODO: update the UI's so that it matches the player's name.

        # creating the profile UI
        self.__profile_container.update_data(pm)

    @property
    def quick_widget(self) -> QQuickWidget:
        return self.__game_overlay.quick_widget

    @override
    def _handle_widgets(self):
        pass
