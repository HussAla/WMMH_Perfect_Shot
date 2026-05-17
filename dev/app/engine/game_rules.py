import enum
from random import choice
from typing import cast

import numpy as np
from engine.collisions import Collision
from engine.managers.profile_manager import Profile
from engine.managers.sound_manager import SoundManager
from engine.physics_objects import BallColor, BallStyle
from engine.pool_table import Ball, Table, WallSegment
from PySide6.QtCore import QObject, Slot
from PySide6.QtGui import QVector3D
from widgets.components.profile_label import QProfileWidget
from widgets.objects.ball import QBall
from widgets.objects.game_overlay import QGame


class MaxBetExceededError(Exception):
    def __init__(self, max_value: int):
        super().__init__(f"La mise ne peut exceder {max_value} $")


class GameState(enum.Enum):
    WAITING_FOR_PLAYERS = enum.auto()  # means that on_game_started has not been called yet and that player1,player2 doesn't exist
    WAITING_FOR_BREAK = (
        enum.auto()
    )  # means that the game is currently waiting for the player to break


"""
WPA pool contains strict rules, making the game harder for new players.
I have therefore decided to use arcade rules, which are way more noob-friendly.
(https://www.colorado.edu/umc/sites/default/files/attached-files/8-ball_rules_bca.pdf)


RULES OF WMMH: Coup Parfait!

GENERAL:
    - white ball must hit an object 
    - if white ball pocketed then the other player has the ball in the hand
    - if the black gets pocketed, the other player automatically wins (break exception)
    - A ball must hit the wall else the other player has white ball in hand
    - the first collision must only collide between his ball 


BREAK:
    - if the black gets pocketed, we don't end the game, we just place it back at the middle. (i placed this rule because i think the official one are too harsh, normally you would win and also because the break is based on luck.)
"""


class RuleSet:
    # handles the game rules
    # must be intentiated once per app process
    def __init__(self, table: Table, qgame: QGame, sound_manager: SoundManager):

        # params
        self.__table = table
        self.__qgame = qgame
        self.__sound_manager = sound_manager

        # states
        self.__current_turn: Profile
        self.__current_state = (
            GameState.WAITING_FOR_PLAYERS
        )  # this is the default state.
        self.__balls_pocketed_this_shot: list[QBall] = []

        self.__player_1: Profile | None = None
        self.__player_2: Profile | None = None

        # break rules
        self.__has_touched_wall = False
        self.__has_white_ball_collided = False

        # general rules
        self.__has_hit_striped = False
        self.__has_hit_full = False

        # getting main objects
        self.__cue = qgame.cue
        self.__timer = qgame.profile_container.timer
        self.__balls_handler = qgame.balls_handler

        # linking the events
        table.onBallStopped.connect(self.on_balls_stopped)
        table.onBallPocketed.connect(self.on_ball_pocketed)
        table.onCollision.connect(self.on_collision)
        self.__cue.onCueShoot.connect(self.on_shoot)
        self.__timer.onTimerEnd.connect(self.on_timer_end)

    def on_collision(self, collision: Collision):
        are_both_balls = isinstance(collision.other_object, Ball)

        if are_both_balls:
            # case where both objects are balls
            # detect if any of them are white
            qball1 = self.to_qball(collision.ball)
            qball2 = self.to_qball(cast(Ball, collision.other_object))

            assert qball1 is not None
            assert qball2 is not None

            if (
                qball1.ball_style.ball_color == BallColor.EMPTY
                or qball2.ball_style.ball_color == BallColor.EMPTY
            ):
                # the white ball has collided with something else, making the turn legal
                self.__has_white_ball_collided = True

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

        self.toggle_controls(False)  # disable first the controls

        if self.__current_state == GameState.WAITING_FOR_BREAK:
            # means the player has broke the balls for the first time

            # first start looking if the black has been pocketed, since it's the break, we will "forgive" the player, and put the black in the center
            if self.is_black_pocketed:
                print("black pocketed")

            # then start looking if there are wall collisions
            if not self.__has_white_ball_collided:
                # illegal break
                print("illegal break")

    @Slot()
    def on_timer_end(self):
        # fires once the timer ends
        pass

    @Slot()
    def on_shoot(self):
        # fires once a player shoots
        pass

    def on_game_started(self):
        # fires each times the game starts

        # start by finding the starting player
        self.__current_turn = choice([self.player1, self.player2])

        # let him perform the first break
        self.__current_state = GameState.WAITING_FOR_BREAK

    def player_emphasize(self, player: Profile):
        # makes it clear that it's "player"'s turn visually
        self.current_profile_widget.start_glow()

    def toggle_controls(self, value: bool):
        # it will enable/disable the controls according to value
        self.__cue.visible = value
        self.__qgame.trajectory.is_visible = value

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
    def current_profile_widget(self) -> QProfileWidget:
        # returns the current player's widget (the one with the balls and name)
        return (
            self.__qgame.profile_container.player_1
            if self.__current_turn == self.__player_1
            else self.__qgame.profile_container.player_2
        )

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
        if self._cue_ball._ball._is_pocketed:
            return True

        if not collisions_this_turn:
            return True

        if not isinstance(collisions_this_turn[0]._other_object, Ball):
            return True

        return False

    def check_foul(self, collisions_this_turn: list[Collision]):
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
