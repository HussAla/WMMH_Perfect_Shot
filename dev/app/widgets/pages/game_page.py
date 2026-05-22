# this page shows the actual game
# it only assembles each components together.

# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from typing import TYPE_CHECKING, override

# game physics imports
import numpy as np
from engine.game import Game
from engine.game_rules import RuleSet
from engine.managers.profile_manager import Profile, ProfileManager
from engine.managers.save_manager import SaveManager
from engine.managers.settings_manager import SettingsManager
from engine.managers.sound_manager import SoundManager

# widgets imports
from engine.pool_table import Table
from network.server import QBridge
from objects.ipad_controller import QIPadController
from PySide6.QtCore import QElapsedTimer, QMargins, QTimer, Signal, Slot
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QVBoxLayout
from widgets.components.end_game.end_game_widget import QEndGameWidget
from widgets.objects.game_overlay import QGame
from widgets.pages.abstract_page import QPage

if TYPE_CHECKING:
    from main import QPageHandler


class QGamePage(QPage):
    onFPSChanged: Signal = Signal(int)

    return_id = "main_page"
    page_id = "game_page"
    FRAME_INTERVAL_MS = 10
    FRAME_DT_SECONDS = FRAME_INTERVAL_MS / 1000

    def __init__(self, parent: "QPageHandler"):
        self.__save_manager = SaveManager()
        self.__profile_manager = ProfileManager()

        super().__init__(parent)

        self.__fps = 0
        self.__current_fps = 0
        self.__fps_timer = QElapsedTimer()
        self.__fps_timer.start()

    def _render_ui(self):
        # this renders only general components.

        from __feature__ import snake_case, true_property  # pyright: ignore

        self.__main_layout = QVBoxLayout(self)
        self.__main_layout.contents_margins = QMargins(0, 0, 0, 0)  # pyright: ignore

        # GAME OVERLAY (3d)
        self.__settings_manager: SettingsManager = SettingsManager()
        self.__sound_manager = SoundManager(self.__settings_manager)
        self.__game_overlay = QGame(self)
        self.__profile_container = self.__game_overlay.profile_container
        # self.__controller = QController(self.__pool_container.pool_table)
        self.prepare_game(self.__game_overlay)
        # MAIN LAYOUT
        self.__main_layout.add_widget(self.__game_overlay, 1)

    @Slot()
    def update_table_size(self):
        self.__table.set_world_bounds(
            Table.DEFAULT_WORLD_MIN_X,
            Table.DEFAULT_WORLD_MAX_X,
            Table.DEFAULT_WORLD_MIN_Z,
            Table.DEFAULT_WORLD_MAX_Z,
        )

    def prepare_game(self, game_overlay: QGame):
        # called only once, this function prepares the game's physics
        self.__timer = QTimer(self)

        self.__table = Table(self, self.__sound_manager)
        self.__table.balls = [
            ball.ball_object
            for ball in self.__game_overlay.balls_handler.get_all_balls()
        ]
        self.update_table_size()
        self.__game_overlay.onResized.connect(self.update_table_size)

        self.__rule_set: RuleSet = RuleSet(
            self.__table, self.__game_overlay, self.__sound_manager
        )
        self.__game_overlay.rule_set = self.__rule_set
        self.__table.onBallStopped.connect(
            self.__game_overlay.camera.stop_following_white_ball
        )
        # addiing the end game widget
        self.__end_game_widget = QEndGameWidget(self.__game_overlay)

        # connecting events
        self.__table.onCollision.connect(self.__end_game_widget.add_collision)

        game_overlay.hud.bind_settings(self.__settings_manager, game_overlay)
        self.onFPSChanged.connect(game_overlay.fps_widget.set_fps)

        self._game: Game = Game(
            self.profile_manager,
            self.save_manager,
            self.__rule_set,
            self.__table,
            game_overlay,
            self.__settings_manager,
            self.__sound_manager,
        )
        self._game.link_qballs(self.__game_overlay.balls_handler.get_all_balls())

        # connecting the ipad
        self.__bridge = QBridge(self)
        self.__ipad_controller = QIPadController(
            self,
            self.__game_overlay.cue,
            self.__bridge,
            self.__settings_manager,
        )

        self.__game_overlay.cue.onCueShoot.connect(self.__take_shot)
        self.__timer.timeout.connect(self.update_physics)
        self.__timer.start(self.FRAME_INTERVAL_MS)  # 60 fps

    @Slot(float)
    def __take_shot(self, power: float):
        self.__game_overlay.camera.start_following_white_ball()
        cue = self.__game_overlay.cue.cue_object
        angle = float(np.arctan2(cue.orientation[1], cue.orientation[0]))
        white_ball = self.__game_overlay.balls_handler.get_ball("white").ball_object
        self._game.take_shot(white_ball, power, angle, cue.hit_offset)

    def __clear_game(self):
        # TODO: implement a function that clears the objects to the point it will be ready to restart
        pass

    @property
    def sound_manager(self) -> SoundManager:
        return self.__sound_manager

    @property
    def settings_manager(self) -> SettingsManager:
        return self.__settings_manager

    @property
    def profile_manager(self) -> ProfileManager:
        return self.__profile_manager

    @property
    def save_manager(self) -> SaveManager:
        return self.__save_manager

    def init_game(self, player_1: Profile, player_2: Profile):
        # happens during the loading screen
        # called each time a new game starts
        self.__clear_game()

        # add the current players into the profile manager
        self.__profile_manager.player_1 = player_1
        self.__profile_manager.player_2 = player_2
        self.__rule_set.player1 = player_1
        self.__rule_set.player2 = player_2

        # TODO: verify if the name is already taken

        self.__profile_manager.add_profile(player_1)
        self.__profile_manager.add_profile(player_2)

        # handling the ipad

        # changing the ipad page
        self.__bridge.show_controller_page()

        # updating the profile container with the new data
        self.__profile_container.update_data(self.__profile_manager)

        # updating the bet ui
        self.__profile_container.set_bet(self.get_page_from_id("player_name_page").bet)
        self.__sound_manager.play_sound("Bet_Placed")
        self.__game_overlay.heatmap_overlay.hide_heatmap()
        self.__game_overlay.heatmap_overlay.clear_data()
        self.__end_game_widget.hide_heatmap()
        self.__end_game_widget.clear_heatmap()
        self.__end_game_widget.close_ui()

    def post_init(self):
        # happens after the loading screen finishes
        # used for visual effects mostly

        # we call the game rules

        self.__game_overlay.ux_manager.open_ui()
        self.__rule_set.on_game_started()

    @Slot()
    def save_and_quit(self):
        print("a")

        # first change pages
        self.go_to_page_from_id("main_page")

        self.__game_overlay.balls_handler.reset_positions()  # pyright: ignore

        # write it
        name = f"{self.__rule_set.player1.name.upper()} VS\n{self.__rule_set.player2.name.upper()}"
        self.__save_manager.save_game(name, self._game)

    @property
    def quick_widget(self) -> QQuickWidget | None:
        return self.__game_overlay.quick_widget

    @override
    def _handle_widgets(self):
        pass

    def update_physics(self):
        self.__fps += 1

        if self.__fps_timer.elapsed() >= 1000:
            # we have passed 1 second so we restart
            self.__current_fps = self.__fps
            self.__fps = 0
            self.__fps_timer.restart()

            self.onFPSChanged.emit(self.__current_fps)

        self.__game_overlay.camera.look_at_white_ball()
        self._game.update(self.FRAME_DT_SECONDS)

    @property
    def fps(self) -> int:
        return int(self.__current_fps)

    @property
    def end_game_widget(self) -> QEndGameWidget:
        return self.__end_game_widget
