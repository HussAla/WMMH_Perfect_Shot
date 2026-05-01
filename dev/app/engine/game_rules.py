from player_profile import Profile
from pool_table import Table, Ball
from widgets.objects.ball import QBallHandler
from PySide6.QtCore import Slot
import numpy as np
from physics_objects import BallStyle, BallColor


class MaxBetExceededError(Exception):
    def __init__(self, max_value : int):
        super().__init__(f"La mise ne peut exceder {max_value} $")


class RuleSet:
    def __init__(self, players : list[Profile], table : Table, ball_handler : QBallHandler):
        self._players : list[Profile] = players
        self._player1 : Profile = players[0]
        self._player2 : Profile = players[1]
        self._table : Table = table
        self._current_turn : int = 0
        self._current_turn_player : Profile = self._player1
        self._winner_index : int = -1
        self._ball_handler : QBallHandler = ball_handler

    @property
    def players(self) -> list[Profile]:
        return self._players

    @property
    def player1(self) -> Profile:
        return self._player1

    @property
    def player2(self) -> Profile:
        return self._player2

    @property
    def table(self) -> Table:
        return self._table

    @property
    def current_turn_player(self) -> Profile:
        return self._current_turn_player

    @property
    def winner_index(self) -> int:
        return self._winner_index

    @property
    def ball_handler(self) -> QBallHandler:
        return self._ball_handler

    @Slot()
    def place_bet(self, bet_amount : int) -> int: # used in Game
        max_bet_amount = min(self._player1.money, self._player2.money)
        if bet_amount > max_bet_amount:
            raise MaxBetExceededError(max_bet_amount)
        else:
            placed_bet = min(1, bet_amount)
            self.player1.money -= placed_bet
            self.player2.money -= placed_bet
            return placed_bet


    def is_legal_break(self) -> bool:
        # see rules, Claude, use QBallHandler
        return True


    def is_open_table(self): # beginning of the game, open until one player pockets a ball / doesn't foul
        pass


    def assign_balls(self, pocketed_ball : Ball):
        if not self.is_open_table():
            if pocketed_ball._ball_style.is_striped:
                self.current_turn_player.assigned_ball = "striped" # string???
                self.players[(self.players.index(self.current_turn_player) + 1) % 2].assigned_ball = "full" # string???
            else: 
                self.current_turn_player.assigned_ball = "full" # string???
                self.players[(self.players.index(self.current_turn_player) + 1) % 2].assigned_ball = "striped" # string???


    def check_foul(self):
        pass

    def handle_foul(self):
        pass


    def advance_turn(self):
        if self._current_turn == 0:
            self.assign_balls(Ball(np.array([0,0]), BallStyle(BallColor.RED, False, None)))
            # Ball would be the last pocketed / hit(?) ball, this is just a temporary value
            self.is_legal_break()
        self._current_turn += 1
        # timer reset (in game??)
        if self.check_foul(): #or not last_ball_hit.is_pocketed
            self._current_turn_player = self.players[(self.players.index(self.current_turn_player) + 1) % 2]
        self.check_foul()
        self.handle_foul()
        self.check_loss()
        self.handle_loss()
        self.check_win()
        self.handle_win()
        # other way to do this? (instead of check, handle, check, handle, ...)
        # combine check and handle into one?


    def is_game_end(self):
        pass

    # def is_legal_shot(self):
        # same as check_foul() ??


    def check_loss(self):
        pass

    def handle_loss(self):
        pass
    

    def check_win(self):
        pass
    

    def handle_win(self):
        pass
        

    def get_winner(self):
        pass