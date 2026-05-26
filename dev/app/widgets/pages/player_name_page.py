# this file handles the player naming


from typing import TYPE_CHECKING, cast, override

# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from engine.managers.profile_manager import Profile, ProfileManager
from PySide6.QtCore import QMargins, QPointF, QSizeF, Qt, QTimer, Slot
from PySide6.QtGui import QFont, QResizeEvent
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QSizePolicy, QVBoxLayout, QWidget
from widgets.components.absolute_position import (
    QAbsolutePositionTuner,
    QAbsolutePositionWidget,
)
from widgets.components.aspect_ratio_label import QAspectRatioLabel
from widgets.components.create_btn import QCreateButton
from widgets.components.error_widget import ErrorMessage, QErrorWidget
from widgets.components.input_label import QInputLabel
from widgets.components.page_title import QPageTitle
from widgets.components.return_btn import QReturnBtn
from widgets.pages.abstract_page import QPage
from widgets.pages.game_page import QGamePage

if TYPE_CHECKING:
    from main import QPageHandler


class QVersusLabel(QAspectRatioLabel):
    # valeur obtenus par essai erreur
    RELATIVE_SIZE = QSizeF(0.489, 0.1)
    RELATIVE_POSITION = QPointF(0.397, 0.721)

    def __init__(self, parent: QWidget):
        super().__init__(parent, ":/versus")
        self.__container = QAbsolutePositionWidget(self)
        self.__container_layout = QVBoxLayout(self.__container)
        self.__container_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        self.__mise_label = QLineEdit(self.__container)
        self.__mise_label.font = QFont("Cinzel", weight=3)
        self.__mise_label.frame = False
        self.__mise_label.text = "1000$"
        self.__container.relative_size = self.RELATIVE_SIZE
        self.__container.relative_position = self.RELATIVE_POSITION

        self.__container_layout.add_widget(self.__mise_label)
        self.update_overlay()

    def update_overlay(self):
        self.__container.reference_size = self.pixmap.size()
        self.__container.absolute_position = self.pixmap_position

    def refresh_font(self):
        # permet de refresh le font a partir du height du parent
        pixmap = self.pixmap
        if pixmap is None or pixmap.is_null():
            return

        font = self.__mise_label.font
        font.set_pixel_size(max(14, int(pixmap.height() * 0.10)))
        self.__mise_label.font = font

    @property
    def money(self) -> str | bool:
        # we could have used regex to handle the money parsing, but this is a school project so we don't need to be that concise
        text = self.__mise_label.text
        dollar_sign_index = text.find("$")
        if dollar_sign_index == -1:
            return False
        return text[0:dollar_sign_index]

    def validate_bet(self) -> bool:
        money = self.money

        if money is False:
            # money can be a number here, thats why we don't directly return it.
            return False
        return True

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        self.update_overlay()
        self.refresh_font()


class QPlayerNamePage(QPage):
    page_id: str = "player_name_page"  # unique id
    return_id: str = "main_page"  # return id

    def __init__(self, parent: "QPageHandler"):
        super().__init__(parent)

        self.__profile_manager = ProfileManager()

    @property
    def profile_manager(self) -> ProfileManager:
        return self.__profile_manager

    @override
    def _handle_widgets(self):
        pass

    @Slot()
    def create_game(self):
        # this slot handles the game creation.

        # first verify the inputs
        if (
            not self.__player_1_label.validate_name()
            or not self.__player_2_label.validate_name()
        ):
            self.__error_widget.pop_up(ErrorMessage.INVALID_NAME)
            return
        #

        # for the bets

        if not self.__versus_label.validate_bet():
            self.__error_widget.pop_up(ErrorMessage.INVALID_BET)
            return

        self.go_to_page_from_id("loading_page")

        player_1 = Profile(self.__player_1_label.profile_name)
        player_2 = Profile(self.__player_2_label.profile_name)
        self.__profile_manager.add_profile(player_1)
        self.__profile_manager.add_profile(player_2)
        self.__profile_manager.save_profiles()

        game_page: QGamePage = self.get_page_from_id("game_page")

        game_page.init_game(
            player_1,
            player_2,
        )

        QTimer.single_shot(1000, self.change_page)

    def change_page(self):
        self.go_to_page_from_id("game_page")
        self.get_page_from_id("game_page").post_init()  # calling the post init function

    def _render_ui(self):
        from __feature__ import snake_case, true_property  # pyright: ignore

        # creating an overlay
        self.__page_layout = QVBoxLayout(self)
        self.__page_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright:ignore
        self.__overlay = QWidget(self)
        self.__page_layout.add_widget(self.__overlay)

        self.__main_layout = QVBoxLayout(self.__overlay)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        # title

        self.__page_title = QPageTitle(self, ":/nouvelle_partie_title")

        # player container

        self.__player_name_container = QWidget(self)
        self.__player_name_container_layout = QHBoxLayout(self.__player_name_container)

        self.__player_1_label = QInputLabel(
            self.__player_name_container, ":/joueur_1_label", ""
        )
        self.__versus_label = QVersusLabel(self.__player_name_container)
        self.__player_2_label = QInputLabel(
            self.__player_name_container, ":/joueur_2_label", ""
        )

        # create button

        self.__create_widget = QCreateButton(self)
        self.__create_widget.onClick.connect(self.create_game)

        # return button

        self.__return_btn = QReturnBtn(self, self._parent)

        # handling the player names widget
        self.__player_name_container_layout.add_stretch(2)
        self.__player_name_container_layout.add_widget(self.__player_1_label, 3)
        self.__player_name_container_layout.add_widget(self.__versus_label, 2)
        self.__player_name_container_layout.add_widget(self.__player_2_label, 3)
        self.__player_name_container_layout.add_stretch(2)

        # adding player container parents
        self.__main_layout.add_widget(self.__page_title)
        self.__main_layout.add_widget(self.__player_name_container, 1)
        # handling the player names container
        # stretch needs to be added in order for it to be centered

        self.__main_layout.add_widget(self.__create_widget)
        # lastly add the return button
        self.__main_layout.add_widget(self.__return_btn)

        # remove the margins
        self.set_contents_margins(0, 0, 0, 0)

        # adding the error widget lastly
        self.__error_widget = QErrorWidget(self.__overlay)
        QTimer.single_shot(0, self.refresh_font)

        self.__overlay.raise_()

    def refresh_font(self):
        self.__player_1_label.refresh_font()
        self.__versus_label.refresh_font()
        self.__player_2_label.refresh_font()

    @override
    def resize_event(self, event: QResizeEvent):
        super().resize_event(event)
        self.refresh_font()

    @property
    def bet(self) -> str:
        # the game won't start until the bet is a valid amount, we can therefore cast it without any problem
        return cast(str, self.__versus_label.money)
