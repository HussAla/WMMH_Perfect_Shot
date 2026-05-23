# this page handles the loading game logic
# basically you can pick up where you were once you started the game


# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from typing import TYPE_CHECKING, override

from engine.managers.save_manager import GameStats, SaveManager
from PySide6.QtCore import QTimer, Signal, Slot
from PySide6.QtWidgets import QVBoxLayout
from widgets.components.input_label import QInputLabel
from widgets.components.load_page.scrolling_frame import QScrollingFrame
from widgets.components.page_title import QPageTitle
from widgets.components.return_btn import QReturnBtn
from widgets.pages.abstract_page import QPage

if TYPE_CHECKING:
    from main import QPageHandler


class QLoadGamePage(QPage):
    # gets fired once a user wants to load a game.
    onLoadRequest: Signal = Signal(GameStats)
    return_id = "main_page"
    page_id = "load_game_page"

    def __init__(self, parent: "QPageHandler"):
        self.__save_manager = SaveManager()
        super().__init__(parent)

    @override
    def _render_ui(self):
        from __feature__ import snake_case, true_property  # pyright: ignore

        self.__main_layout = QVBoxLayout(self)

        # adding the page title first
        self.__page_title = QPageTitle(self, ":/load_title")

        # adding the scrolling frame

        self.__scrolling_frame = QScrollingFrame(self, self.__save_manager)
        self.__scrolling_frame.onLoadRequest.connect(self.onLoadRequest.emit)

        # adding the return component
        self.__return_comp = QReturnBtn(self, self._parent)

        # finally adding to the layout

        self.__main_layout.add_widget(self.__page_title)
        self.__main_layout.add_widget(self.__scrolling_frame, 1)
        self.__main_layout.add_widget(self.__return_comp)

        # connecting
        self.onLoadRequest.connect(self.load_game)

    @Slot(GameStats)
    def load_game(self, game_stats: GameStats):
        self.go_to_page_from_id("loading_page")

        self.get_page_from_id("game_page").init_game(
            game_stats.player_1_stats.profile,
            game_stats.player_2_stats.profile,
            game_stats,
        )

        QTimer.single_shot(1000, self.get_page_from_id("player_name_page").change_page)

    def refresh_games(self):
        self.__save_manager.load_games()
        self.__scrolling_frame.refresh_games()

    @override
    def _handle_widgets(self):
        pass
