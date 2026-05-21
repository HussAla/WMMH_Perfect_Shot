import enum
from random import choice
from typing import cast

import numpy as np
from engine.collisions import Collision
from engine.managers.profile_manager import Profile
from engine.managers.settings_manager import SettingsManager
from engine.managers.sound_manager import SoundManager
from engine.physics_objects import BallColor, BallStyle
from engine.pool_table import Ball, Table
from PySide6.QtCore import Slot
from PySide6.QtGui import QQuaternion
from ux.notice_prompt import NoticeType
from widgets.components.profile_label import QProfileWidget
from widgets.objects.ball import BALL_START_POSITIONS, QBall
from widgets.objects.game_overlay import QGame


class MaxBetExceededError(Exception):
    def __init__(self, max_value: int):
        super().__init__(f"La mise ne peut exceder {max_value} $")


class GameState(enum.Enum):
    WAITING_FOR_PLAYERS = enum.auto()  # means that on_game_started has not been called yet and that player1,player2 doesn't exist
    WAITING_FOR_BREAK = (
        enum.auto()
    )  # means that the game is currently waiting for the player to break
    OPEN_POOL = enum.auto()  # means that the striped/full are not yet defined
    PLAYING = (
        enum.auto()
    )  # means that striped/full are assigned and normal turns are active
    GAME_OVER = enum.auto()


"""
THE RULES PROGRAMMED IN THIS CLASS ARE BASED OFF THIS DOCUMENTATION
(https://www.colorado.edu/umc/sites/default/files/attached-files/8-ball_rules_bca.pdf)
"""


class RuleSet:
    # handles the game rules
    # must be intentiated once per app process
    def __init__(self, table: Table, qgame: QGame, sound_manager: SoundManager):
        from __feature__ import snake_case, true_property  # pyright: ignore

        # params
        self.__table = table
        self.__qgame = qgame
        self.__sound_manager = sound_manager

        # states
        self.__is_moving = False
        self.__current_turn: Profile
        self.__current_state = (
            GameState.WAITING_FOR_PLAYERS
        )  # this is the default state.

        self.__balls_pocketed_this_shot: list[QBall] = []

        self.__player_1: Profile | None = None
        self.__player_2: Profile | None = None

        # break rules
        self.__balls_that_hit_wall: set[QBall] = set()

        # general rules
        self.__first_white_collision = None

        # getting main objects
        self.__cue = qgame.cue
        self.__timer = qgame.profile_container.timer
        self.__timer.sound_manager = sound_manager
        self.__balls_handler = qgame.balls_handler
        self.__ux_manager = qgame.ux_manager
        self.__settings_manager: SettingsManager = qgame.parent().settings_manager  # pyright: ignore

        self.__num_turns = 0

        # linking the events
        table.onBallStopped.connect(self.on_balls_stopped)
        table.onBallPocketed.connect(self.on_ball_pocketed)
        table.onCollision.connect(self.on_collision)
        self.__cue.onCueShoot.connect(self.on_shoot)
        self.__timer.onTimerEnd.connect(self.on_timer_end)

    def on_collision(self, collision: Collision):
        are_both_balls = isinstance(collision.other_object, Ball)

        qball1 = self.to_qball(collision.ball)
        assert qball1 is not None

        if are_both_balls:
            # case where both objects are balls
            # detect if any of them are white

            qball2 = self.to_qball(cast(Ball, collision.other_object))

            assert qball2 is not None

            if (
                qball1 is self.white_ball or qball2 is self.white_ball
            ) and self.__first_white_collision is None:
                # the white ball has collided with another ball for the first time
                self.__first_white_collision = (
                    qball1 if qball1 is not self.white_ball else qball2
                )

        # other object is a wall

        # for the break rule
        if qball1 is not self.white_ball and not are_both_balls:
            # making sure that the white ball doesnt count for the 4 rule
            self.__balls_that_hit_wall.add(qball1)

    @Slot()
    def on_ball_pocketed(self, ball: Ball):
        # a ball has been pocketed
        q_ball = self.to_qball(ball)
        assert q_ball is not None  # there are no case in which q_ball is none.

        self.__balls_pocketed_this_shot.append(q_ball)

    def to_qball(self, ball: Ball) -> QBall | None:
        for my_ball in self.__balls_handler.get_all_balls():  # pyright: ignore
            if my_ball.ball_object == ball:
                return my_ball

    @Slot()
    def on_balls_stopped(self):
        # the balls has stopped
        self.__is_moving = False

        try:
            match self.__current_state:
                case GameState.WAITING_FOR_BREAK:
                    self.resolve_break()

                case GameState.OPEN_POOL:
                    self.resolve_open_pool_turn()

                case GameState.PLAYING:
                    self.resolve_playing_turn()
        finally:
            self.reset_values()

    def reset_values(self):
        # resetting the stats values
        self.__balls_pocketed_this_shot.clear()
        self.__first_white_collision = None
        self.__balls_that_hit_wall = set()

    def resolve_break(self):
        # If the black is pocketed on the break, put it back and keep playing.
        if self.is_black_pocketed:
            self.reset_position_after_pocket_animation(self.black_ball)
            self.remove_pocketed_ball_from_shot(self.black_ball)

        if not self.is_legal_shot():
            self.__current_state = GameState.OPEN_POOL
            return

        self.__current_state = GameState.OPEN_POOL

        if self.pocketed_object_balls_this_shot:
            self.process_turn(self.__current_turn)
            return

        self.process_turn(self.other_player)

    def resolve_open_pool_turn(self):

        if self.is_black_pocketed:
            self.end_game(self.other_player)
            return

        if not self.is_legal_shot():
            return

        pocketed_object_balls = self.pocketed_object_balls_this_shot
        if not pocketed_object_balls:
            self.process_turn(self.other_player)
            return

        chosen_ball = pocketed_object_balls[0]
        self.assign_player_balls(
            self.__current_turn,
            chosen_ball.ball_style.is_striped,
        )
        self.assign_player_balls(
            self.other_player,
            not chosen_ball.ball_style.is_striped,
        )

        if self.__current_turn.has_striped:
            self.__ux_manager.prompt_striped()
        else:
            self.__ux_manager.prompt_full()

        self.__current_state = GameState.PLAYING
        self.record_pocketed_balls(pocketed_object_balls)
        self.process_turn(self.__current_turn)

    def resolve_playing_turn(self):
        if self.is_black_pocketed:
            if self.can_current_player_shoot_black():
                self.end_game(self.__current_turn)
            else:
                self.end_game(self.other_player)
            return

        pocketed_object_balls = self.pocketed_object_balls_this_shot
        self.record_pocketed_balls(pocketed_object_balls)

        if not self.is_legal_shot():
            return

        if any(
            ball in self.__current_turn.assigned_balls for ball in pocketed_object_balls
        ):
            self.process_turn(self.__current_turn)
            return

        self.process_turn(self.other_player)

    def is_legal_shot(self) -> bool:
        # must be called after the balls has stopped.
        is_legal = True

        # GENERAL RULES FIRST

        match self.__current_state:
            case GameState.WAITING_FOR_BREAK:
                first_condition = self.__first_white_collision is not None

                second_condition = (
                    len(self.__balls_pocketed_this_shot) > 0
                    or len(self.__balls_that_hit_wall) > 0
                )

                if not first_condition:
                    self.__ux_manager.prompt_notice.prompt(
                        NoticeType.WHITE_BALL_NO_COLLISION
                    )

                if not second_condition:
                    self.__ux_manager.prompt_notice.prompt(
                        NoticeType.NOT_4_BALL_HIT_WALL
                    )

                is_legal = first_condition and second_condition

            case GameState.OPEN_POOL:
                # during open pool you can hit any ball first except

                first_condition = (
                    self.__first_white_collision is not None
                )  # means that the player at least touched a ball with the white

                second_condition = (
                    self.__first_white_collision is not self.black_ball
                )  # during open pool you can't touch the black ball first

                third_condition = (
                    len(self.__balls_pocketed_this_shot) > 0
                    or len(self.__balls_that_hit_wall) > 0
                )

                if not first_condition:
                    self.__ux_manager.prompt_notice.prompt(
                        NoticeType.WHITE_BALL_NO_COLLISION
                    )

                if not second_condition:
                    self.__ux_manager.prompt_notice.prompt(NoticeType.WRONG_BALL)

                if not third_condition:
                    self.__ux_manager.prompt_notice.prompt(NoticeType.INVALID_SHOT)

                is_legal = first_condition and second_condition and third_condition

            case GameState.WAITING_FOR_PLAYERS:
                pass

            case GameState.PLAYING:
                first_condition = self.__first_white_collision is not None
                second_condition = self.is_first_collision_legal()
                third_condition = (
                    len(self.pocketed_object_balls_this_shot) > 0
                    or len(self.__balls_that_hit_wall) > 0
                )

                if not first_condition:
                    self.__ux_manager.prompt_notice.prompt(
                        NoticeType.WHITE_BALL_NO_COLLISION
                    )

                if not second_condition:
                    self.__ux_manager.prompt_notice.prompt(NoticeType.WRONG_BALL)

                if not third_condition:
                    self.__ux_manager.prompt_notice.prompt(NoticeType.INVALID_SHOT)

                is_legal = first_condition and second_condition and third_condition

        if self.white_ball.is_pocketed:
            # the white ball has been pocketed, put it back to middle position
            self.remove_pocketed_ball_from_shot(self.white_ball)
            self.__ux_manager.prompt_notice.prompt(NoticeType.WHITE_BALL_POCKETED)
            self.reset_position_after_pocket_animation(self.white_ball)
            is_legal = False

        if not is_legal:
            # what happens when there is a illegal shot detected
            # we basically change turn
            self.__sound_manager.play_sound("Foul_Alert")
            self.__current_turn = self.other_player
            self.toggle_ball_hand(True)
            self.process_turn(self.__current_turn)

        return is_legal

    def process_turn(self, player: Profile):
        # called after a shot, we want to change turn

        self.__current_turn = player

        # let the player play
        self.player_emphasize(self.__current_turn)
        self.toggle_controls(True)
        self.__timer.start_count()

    def assign_player_balls(self, player: Profile, is_striped: bool):
        # assign all balls from one group to the player.
        player.has_striped = is_striped
        player.assigned_balls = [
            ball
            for ball in self.object_balls
            if ball.ball_style.is_striped == is_striped
        ]
        self.update_profile_widget_balls(player)

    def record_pocketed_balls(self, balls: list[QBall]):
        for ball in balls:
            owner = self.get_owner_of_ball(ball)
            if owner is None:
                continue
            owner.add_pocketed_ball(ball)
            self.update_profile_widget_balls(owner)

    def update_profile_widget_balls(self, player: Profile):
        profile_widget = self.get_profile_widget_from_profile(player)
        empty_slot = BallStyle(BallColor.EMPTY, True, profile_widget.sprite_sheet)
        colors = [ball.ball_style for ball in player.pocketed_balls]
        colors = colors[:7] + [empty_slot] * (7 - len(colors[:7]))
        if player.has_striped is not None:
            colors.append(
                BallStyle(BallColor.BLACK, False, profile_widget.sprite_sheet)
            )
        else:
            colors.append(empty_slot)

        profile_widget.ball_slot_container.set_ball_colors(colors)

    @Slot()
    def on_timer_end(self):
        # fires once the timer ends
        # give the ball to the hand
        if self.__current_state in (
            GameState.WAITING_FOR_PLAYERS,
            GameState.GAME_OVER,
        ):
            return

        self.toggle_ball_hand(True)
        self.__ux_manager.prompt_notice.prompt(NoticeType.TIMER_END)
        self.process_turn(self.other_player)

    @Slot()
    def on_shoot(self):
        # fires once a player shoots
        self.stop_glow()
        self.__is_moving = True
        self.__timer.stop_count()
        self.toggle_controls(False)
        self.toggle_ball_hand(False)

    def on_game_started(self):
        # fires each times the game starts

        for player in [self.player1, self.player2]:
            player.has_striped = None
            player.assigned_balls = []
            player.pocketed_balls = []
            self.update_profile_widget_balls(player)

        # start by finding the starting player
        self.__current_turn = choice([self.player1, self.player2])

        # let him perform the first break
        self.__current_state = GameState.WAITING_FOR_BREAK
        self.toggle_ball_hand(False)
        self.process_turn(self.__current_turn)

    def toggle_ball_hand(self, is_ball_hand: bool):
        # let the current player grab the ball
        if is_ball_hand:
            self.__ux_manager.highlight_balls([self.white_ball])
            self.__qgame.balls_grabber.start_grab()
            return
        self.__qgame.balls_grabber.stop_grab()

    def reset_position(self, ball: QBall):
        position = self.get_start_position(ball)
        ball.ball_object.velocity = np.zeros(2)
        ball.ball_object.angular_velocity = np.zeros(3)
        ball.ball_object.is_moving = False
        ball.ball_object.is_pocketed = False
        ball.ball_object.orientation = QQuaternion()
        ball.ball_object.position = np.array([position.x(), position.z()])
        self.__cue.update_position()

    def reset_position_after_pocket_animation(self, ball: QBall):
        if not ball.is_pocket_animation_running:
            self.reset_position(ball)
            return

        def reset():
            try:
                ball.onPocketFallFinished.disconnect(reset)
            except RuntimeError:
                pass
            self.reset_position(ball)
            self.__ux_manager.highlight_balls([ball])

        ball.onPocketFallFinished.connect(reset)

    def stop_glow(self):
        # remove the old glow
        self.__qgame.profile_container.player_1.stop_glow()
        self.__qgame.profile_container.player_2.stop_glow()

    def player_emphasize(self, player: Profile):
        # makes it clear that it's "player"'s turn visually
        self.stop_glow()

        self.current_profile_widget.start_glow()

        # make the balls have a circle around them
        if self.__current_state == GameState.PLAYING:
            # means that the balls are already assigned
            player_balls = [
                ball
                for ball in self.object_balls
                if ball.ball_style.is_striped == self.__current_turn.has_striped
            ]
            self.__ux_manager.highlight_balls(player_balls)

    def toggle_controls(self, value: bool, force: bool = False):
        # it will enable/disable the controls according to value

        def reset():
            self.__cue.visible = value
            if self.__settings_manager._show_trajectory:
                self.__qgame.trajectory.is_visible = value

        if force:
            reset()
            return

        if value and self.__qgame.camera.is_returning_to_original_rotation:

            def reset_after_animation():
                try:
                    self.__qgame.camera.onAnimationEnded.disconnect(
                        reset_after_animation
                    )
                except RuntimeError:
                    pass
                reset()

            self.__qgame.camera.onAnimationEnded.connect(reset_after_animation)
            return
        reset()

    def get_profile_widget_from_profile(self, profile: Profile):
        return (
            self.__qgame.profile_container.player_1
            if self.player1 is profile
            else self.__qgame.profile_container.player_2
        )

    def remove_pocketed_ball_from_shot(self, ball: QBall):
        while ball in self.__balls_pocketed_this_shot:
            self.__balls_pocketed_this_shot.remove(ball)

    def is_object_ball(self, ball: QBall) -> bool:
        return ball is not self.white_ball and ball is not self.black_ball

    def is_first_collision_legal(self) -> bool:
        if self.__first_white_collision is None:
            return False

        if self.__first_white_collision is self.black_ball:
            return self.can_current_player_shoot_black()

        return self.__first_white_collision in self.__current_turn.assigned_balls

    def can_current_player_shoot_black(self) -> bool:
        if not self.__current_turn.assigned_balls:
            return False

        return all(ball.is_pocketed for ball in self.__current_turn.assigned_balls)

    def get_owner_of_ball(self, ball: QBall) -> Profile | None:
        if not self.is_object_ball(ball):
            return None

        for player in [self.player1, self.player2]:
            if player.has_striped is not None and (
                player.has_striped == ball.ball_style.is_striped
            ):
                return player

        return None

    def get_start_position(self, ball: QBall):
        for key, position in BALL_START_POSITIONS.items():
            if self.__balls_handler.get_ball(key) is ball:
                return position

        return BALL_START_POSITIONS["white"]

    def end_game(self, winner: Profile):
        #loser = self.player1 if winner is self.player2 else self.player2
        #winner.increment_games_won()
        #loser.increment_games_lost()
        #animation = self.__ux_manager.prompt_winner()
        #animation.finished.connect(self.show_heatmap)

        self.__current_state = GameState.GAME_OVER
        self.__timer.stop_count()
        self.toggle_ball_hand(False)
        self.toggle_controls(False, True)
        self.stop_glow()
        self.get_profile_widget_from_profile(winner).start_glow()
        self.__sound_manager.play_sound("Game_End")

    @Slot()
    def show_heatmap(self):
        self.__qgame.close_ui()
        self.__qgame.heatmap_overlay.show_heatmap()

    @property
    def object_balls(self) -> list[QBall]:
        return [
            ball
            for ball in self.__balls_handler.get_all_balls()
            if self.is_object_ball(ball)
        ]

    @property
    def pocketed_object_balls_this_shot(self) -> list[QBall]:
        return [
            ball
            for ball in self.__balls_pocketed_this_shot
            if self.is_object_ball(ball)
        ]

    @property
    def other_player(self) -> Profile:
        # returns the opposite of self.__current_turn
        return cast(
            Profile,
            self.__player_1
            if self.__current_turn is not self.__player_1
            else self.__player_2,
        )

    @property
    def current_player(self) -> Profile:
        return self.__current_turn

    @property
    def white_ball(self) -> QBall:
        return self.__qgame.balls_handler.get_ball("white")  # pyright: ignore

    @property
    def current_state(self) -> GameState:
        return self.__current_state

    @property
    def black_ball(self) -> QBall:
        return self.__qgame.balls_handler.get_ball("black")  # pyright: ignore

    @property
    def current_profile_widget(self) -> QProfileWidget:
        # returns the current player's widget (the one with the balls and name)
        return self.get_profile_widget_from_profile(self.__current_turn)

    @property
    def is_moving(self) -> bool:
        # returns True if the balls are currently moving.
        return self.__is_moving

    @property
    def player1(self) -> Profile:
        return cast(Profile, self.__player_1)

    @player1.setter
    def player1(self, value: Profile):
        self.__player_1 = value

    @property
    def player2(self) -> Profile:
        return cast(Profile, self.__player_2)

    @player2.setter
    def player2(self, value: Profile):
        self.__player_2 = value

    @property
    def is_black_pocketed(self):
        return cast(QBall, self.__balls_handler.get_ball("black")).is_pocketed


"""
class RuleSet:  # WPA Rules for 8-Ball Pool
    def __init__(self, table: Table, qgame: QGame, sound_manager: SoundManager):
        self._player1: Profile = None
        self._player2: Profile = None
        self._table: Table = table
        self._current_turn: int = 0
        self._current_turn_player: Profile = self.players[np.random.randint(0, 2)]
        self._winner_index: int = -1
        self._qgame: QGame = qgame
        self._all_balls = self._qgame.balls_handler.get_all_balls()
        self._object_balls: list[QBall] = [
            b
            for b in self._all_balls
            if not b.ball_style.ball_color == BallColor.EMPTY
            and not b.ball_style.ball_color == BallColor.BLACK
        ]
        self._cue_ball = self._qgame.balls_handler.get_ball("white")
        self._8_ball: QBall = self._qgame.balls_handler.get_ball("black")

        self._legal_break_happened: bool = False
        self._bet_amount: int = 1
        self._sound_manager: SoundManager = sound_manager

    @property
    def players(self) -> list[Profile]:
        return [self._player1, self._player2]

    @property
    def player1(self) -> Profile:
        return self._player1

    @player1.setter
    def player1(self, value: Profile):
        self._player1 = value

    @property
    def player2(self) -> Profile:
        return self._player2

    @player2.setter
    def player2(self, value: Profile):
        self._player2 = value

    @property
    def table(self) -> Table:
        return self._table

    @property
    def current_turn_player(self) -> Profile:
        return self._current_turn_player

    @property
    def other_player(self) -> Profile:
        return self.players[((self.players.index(self.current_turn_player) + 1) % 2)]

    @property
    def winner_index(self) -> int:
        return self._winner_index

    @property
    def qgame(self) -> QGame:
        return self._qgame

    @Slot()  # Signal in UI
    def place_bet(self, bet_amount: int) -> int:
        max_bet_amount = min(self.player1.money, self.player2.money)
        if bet_amount > max_bet_amount:
            raise MaxBetExceededError(max_bet_amount)
        else:
            placed_bet = max(1, min(bet_amount, max_bet_amount))
            self.player1._money -= placed_bet
            self.player2._money -= placed_bet
            return placed_bet

    @Slot()
    def on_game_started(self):
        self._bet_amount = self.place_bet(self._bet_amount)

    def is_legal_break(self, collisions_this_turn: list[Collision]) -> bool:
        if any(bp._ball.is_pocketed for bp in self._object_balls):
            self._legal_break_happened = True
            return True

        balls_collided_with_wall = []
        for c in collisions_this_turn:
            if isinstance(c._other_object, WallSegment):
                balls_collided_with_wall.append(c._ball)
        if len(balls_collided_with_wall) >= 4:
            self._legal_break_happened = True
            return True

        if self._8_ball._ball.is_pocketed:
            self.handle_loss()
            return False

        self.check_scratch(collisions_this_turn)
        return False

    def is_open_table(self):
        return (
            self._legal_break_happened
            and len(self.players[0].assigned_balls) == 0
            and len(self.players[1].assigned_balls) == 0
        )

    def assign_balls(self, pocketed_ball: QBall):
        stripes = [b for b in self._object_balls if b.ball_style.is_striped]
        solids = [b for b in self._object_balls if not b.ball_style.is_striped]

        if self.is_open_table():
            if pocketed_ball.ball_style.is_striped:
                self.current_turn_player.assigned_balls = stripes
                self.other_player.assigned_balls = solids
            elif (
                pocketed_ball.ball_style.is_striped == False
                and not pocketed_ball.ball_style.ball_color == BallColor.BLACK
            ):
                self.current_turn_player.assigned_balls = solids
                self.other_player.assigned_balls = stripes

    def check_scratch(self, collisions_this_turn: list[Collision]):
        # detect if the ball should be in the hand
        if self._cue_ball._ball._is_pocketed:
            return True

        if not collisions_this_turn:
            return True

        if not isinstance(collisions_this_turn[0]._other_object, Ball):
            return True

        return False

    def check_foul(self, collisions_this_turn: list[Collision]):
        # detect whethet a fool was comitted
        if not collisions_this_turn:
            return True

        if self.check_scratch(collisions_this_turn):
            return True

        if self.is_open_table():
            if collisions_this_turn[0]._other_object == self._8_ball:
                return True
            return False

        current_turn_assigned_balls = self.current_turn_player._assigned_balls
        if collisions_this_turn[0]._other_object not in current_turn_assigned_balls:
            return True
        elif collisions_this_turn[0]._other_object in current_turn_assigned_balls:
            if not any(b._ball.is_pocketed for b in current_turn_assigned_balls):
                balls_collided_with_wall = []
                for c in collisions_this_turn:
                    if isinstance(c._other_object, WallSegment):
                        balls_collided_with_wall.append(c._ball)
                if len(balls_collided_with_wall) < 1:
                    return True

        return False

    def handle_foul(self):
        self._cue_ball._ball.is_draggable = True
        self._current_turn_player = self.players[
            (self.players.index(self.current_turn_player) + 1) % 2
        ]
        self._sound_manager.play_sound("Foul_Alert")

    def handle_win(self, collisions_this_turn: list[Collision]):
        assigned_pocketed = len(self.current_turn_player._assigned_balls) > 0 and all(
            b._ball.is_pocketed for b in self.current_turn_player._assigned_balls
        )
        if self._8_ball._ball.is_pocketed:
            if assigned_pocketed and not self.check_foul(collisions_this_turn):
                self.current_turn_player.money += 2 * self._bet_amount
                self._winner_index = self.players.index(self.current_turn_player)
                self._sound_manager.play_sound("Game_End")
            elif not assigned_pocketed:
                self.handle_loss()
            elif self.check_foul(collisions_this_turn):
                self.handle_foul()
            elif assigned_pocketed and self.check_scratch(collisions_this_turn):
                self.handle_loss()

        elif (
            assigned_pocketed
            and not self._8_ball._ball.is_pocketed
            and self.check_scratch(collisions_this_turn)
        ):
            self.handle_loss()

    def handle_loss(self):
        self.other_player.money += 2 * self._bet_amount
        self._winner_index = self.players.index(self.other_player)
        self._sound_manager.play_sound("Game_End")

    def advance_turn(
        self, collisions_this_turn: list[Collision], balls_pocketed_this_turn: list
    ):
        if self._current_turn == 0:
            if not self.is_legal_break(collisions_this_turn):
                self.handle_foul()

        elif self.is_open_table() and balls_pocketed_this_turn:
            self.assign_balls(balls_pocketed_this_turn[0])

        if self.is_open_table():
            legally_pocketed = len(balls_pocketed_this_turn) > 0
        else:
            legally_pocketed = any(
                b in self.current_turn_player._assigned_balls
                for b in balls_pocketed_this_turn
            )

        if self.check_foul(collisions_this_turn):
            self.handle_foul()
        elif not legally_pocketed:
            self._current_turn_player = self.other_player

        self.handle_win(collisions_this_turn)
        self._current_turn += 1
"""
