import numpy as np
from engine.collisions import Collision
from engine.managers.profile_manager import Profile
from engine.managers.sound_manager import SoundManager
from engine.physics_objects import BallColor, BallStyle
from engine.pool_table import Ball, Table, WallSegment
from PySide6.QtCore import QObject, Slot
from PySide6.QtGui import QVector3D
from widgets.objects.ball import QBall
from widgets.objects.game_overlay import QGame


class MaxBetExceededError(Exception):
    def __init__(self, max_value: int):
        super().__init__(f"La mise ne peut exceder {max_value} $")


from enum import Enum


class GameState:
    # ALL POSSIBLE STATES
    WAITING_FOR_BREAK = 1
    CURRENT_PLAYER = 0

    def __init__(self) -> None:

        # default values
        self.__current_state = self.WAITING_FOR_BREAK
        self.__current_player = self.CURRENT_PLAYER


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

