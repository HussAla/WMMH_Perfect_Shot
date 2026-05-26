# this page shows the actual game
# it only assembles each components together.

# paths are relative to main.py
# it is therefore normal your intelisense flag it as error
from typing import TYPE_CHECKING, cast, override

# game physics imports
import numpy as np
from engine.game import Game
from engine.game_rules import GameState, RuleSet
from engine.managers.profile_manager import Profile, ProfileManager
from engine.managers.save_manager import GameStats, SaveManager
from engine.managers.settings_manager import SettingsManager
from engine.managers.sound_manager import SoundManager

# widgets imports
from engine.pool_table import Table
from network.server import QBridge
from objects.ipad_controller import QIPadController
from PySide6.QtCore import QDateTime, QElapsedTimer, QMargins, QTimer, Signal, Slot
from PySide6.QtGui import QQuaternion, QVector3D
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QVBoxLayout
from widgets.components.end_game.end_game_widget import QEndGameWidget
from widgets.objects.ball import QBall
from widgets.objects.cue import QCue
from widgets.objects.game_overlay import QGame
from widgets.pages.abstract_page import QPage
from widgets.pages.load_page import QLoadGamePage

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
        # this function depends on rule set profiles, it must therefore be called after their instantiations
        self.__game_overlay.balls_handler.reset_positions()  # pyright: ignore
        self.__game_overlay.cue.rotation = QVector3D(
            0, 180, QCue.TILT
        )  # reset the cue angle
        self.__game_overlay.cue.update_position()  # pyright: ignore

        # changing the profile container
        self.__rule_set.update_profile_widget_balls(self.__rule_set.player1)
        self.__rule_set.update_profile_widget_balls(self.__rule_set.player2)

        # now for the timer
        self.__game_overlay.profile_container.timer.end_count()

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

    def init_game(
        self,
        player_1: Profile,
        player_2: Profile,
        game_stats: "GameStats | None" = None,
    ):
        # happens during the loading screen
        # called each time a new game starts

        # add the current players into the profile manager
        self.__profile_manager.player_1 = player_1
        self.__profile_manager.player_2 = player_2
        self.__rule_set.player1 = player_1
        self.__rule_set.player2 = player_2
        self._game._players = [player_1, player_2]

        # after setting the players, we can safely call clear_game method
        self.__clear_game()
        self.__game_overlay.heatmap_overlay.hide_heatmap()
        self.__game_overlay.heatmap_overlay.clear_data()
        self.__end_game_widget.hide_heatmap()
        self.__end_game_widget.clear_heatmap()
        self.__end_game_widget.close_ui()

        # verify if we need to load a game instead
        if game_stats:
            self.load_game(game_stats)
        else:
            # it is a new game, we must set the start time
            self._game.set_start_time(QDateTime.current_secs_since_epoch())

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

    def post_init(self, start_rules: bool = True):
        # happens after the loading screen finishes
        # used for visual effects mostly

        # we call the game rules

        self.__game_overlay.ux_manager.open_ui()
        if start_rules:
            self.__rule_set.on_game_started()

    @Slot()
    def __show_loaded_game(self):
        self.go_to_page_from_id(self.page_id)
        self.post_init(False)

    @Slot()
    def save_and_quit(self):

        name = f"{self.__rule_set.player1.name.upper()} VS\n{self.__rule_set.player2.name.upper()}"
        if self.__rule_set.current_state != GameState.GAME_OVER:
            self.__save_manager.save_game(name, self._game, overwrite=True)
            self.__save_manager.save_games()
        else:
            self.__save_manager.delete_game(name, missing_ok=True)

        # first change pages
        self.go_to_page_from_id("main_page")

        self.__game_overlay.balls_handler.reset_positions()  # pyright: ignore

        # update the load game page (refresh it)
        load_page = cast("QLoadGamePage", self.get_page_from_id("load_game_page"))
        load_page.refresh_games()

    def update_physics(self):
        self.__fps += 1

        if self.__fps_timer.elapsed() >= 1000:
            # we have passed 1 second so we restart
            self.__current_fps = self.__fps
            self.__fps = 0
            self.__fps_timer.restart()

            self.onFPSChanged.emit(self.__current_fps)

        self.__game_overlay.camera.look_at_white_ball()  # pyright: ignore
        self._game.update(self.FRAME_DT_SECONDS)

    def load_game(self, game_stats: GameStats):
        # loads an ongoing game

        self.__save_manager.load_games()
        loaded_game = self.__save_manager.get_game(game_stats.name)
        loaded_table = loaded_game.table

        self.__table._width = loaded_table._width
        self.__table._height = loaded_table._height
        self.__table._elapsed_ms = loaded_table._elapsed_ms

        balls: list[QBall] = self.__game_overlay.balls_handler.get_all_balls()
        saved_balls = loaded_table.balls
        for qball, saved_ball in zip(balls, saved_balls):
            live_ball = qball.ball_object
            qball._fall_animation.stop()
            qball._is_fall_animation_running = False
            qball.is_pocketed = False
            qball.visible = not saved_ball.is_pocketed  # pyright: ignore
            live_ball._is_pocketed = False
            live_ball.position = np.array(saved_ball.position)
            live_ball.velocity = np.array(saved_ball.velocity)
            live_ball.angular_velocity = np.array(saved_ball.angular_velocity)
            live_ball.spin = saved_ball.spin
            live_ball.is_draggable = saved_ball.is_draggable
            live_ball.is_moving = saved_ball.is_moving
            live_ball.orientation = QQuaternion(saved_ball.orientation)
            if saved_ball.is_pocketed:
                live_ball._is_pocketed = True
                qball.is_pocketed = True

        self._game._players = [
            self.__profile_manager.player_1,
            self.__profile_manager.player_2,
        ]
        self._game._current_turn = loaded_game.current_turn
        self._game._elapsed_game_time = loaded_game.elapsed_game_time
        self._game._elapsed_turn_time = loaded_game._elapsed_turn_time
        self._game._turn_time_limit = loaded_game._turn_time_limit
        self._game.set_start_time(loaded_game.start_time)
        self._game._is_paused = loaded_game._is_paused
        self._game._is_simulating = loaded_game._is_simulating
        self._game._is_finished = loaded_game.is_finished
        self._game._all_collisions = loaded_game._all_collisions
        self.__end_game_widget.set_heatmap_data(self._game.get_heatmap_data())
        self._game._bet = loaded_game._bet

        cue = self.__game_overlay.cue.cue_object
        cue.power = loaded_game.cue.power
        cue.orientation = np.array(loaded_game.cue.orientation)
        cue.hit_offset = np.array(loaded_game.cue.hit_offset)

        current_player = (
            self.__rule_set.player1
            if loaded_game.current_turn % 2 == 0
            else self.__rule_set.player2
        )
        self.__rule_set._RuleSet__current_turn = current_player
        self.__rule_set._RuleSet__current_state = (
            GameState.WAITING_FOR_BREAK
            if loaded_game.current_turn == 0
            else GameState.OPEN_POOL
        )
        self.__rule_set.process_turn(current_player)
        self.__game_overlay.cue.update_position()
        self.__game_overlay.cue.reset_aim()

    @property
    def fps(self) -> int:
        return int(self.__current_fps)

    @property
    def end_game_widget(self) -> QEndGameWidget:
        return self.__end_game_widget

    @property
    def quick_widget(self) -> QQuickWidget | None:
        return self.__game_overlay.quick_widget

    @override
    def _handle_widgets(self):
        pass
