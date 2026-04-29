from player_profile import Profile
from pool_table import Table, Ball
from widgets.objects.ball import QBallHandler
from PySide6.QtCore import Slot


class MaxBetExceededError(Exception):
    def __init__(self, max_value : int):
        super().__init__(f"La mise ne peut exceder {max_value} $")

class RuleSet:
    def __init__(self, players : list[Profile], table : Table):
        self._players : list[Profile] = players
        self._table : Table = table
        self._current_turn : int = 0
        self._winner_index : int = -1
        self._ball_assigned : dict = {}

    @property
    def players(self) -> list[Profile]:
        return self._players

    @property
    def table(self) -> Table:
        return self._table

    @property
    def current_turn(self) -> int:
        return self._current_turn

    @property
    def winner_index(self) -> int:
        return self._winner_index

    @property
    def ball_assigned(self) -> dict:
        return self._ball_assigned

    @Slot()
    def place_bet(self, players : list[Profile], bet_amount : int) -> int:
        player1 : Profile = players[0]
        player2 : Profile = players[1]
        max_bet_amount = min(player1.money, player2.money)
        if bet_amount > max_bet_amount:
            raise MaxBetExceededError(max_bet_amount)
        else:
            return max(1, bet_amount)


    def is_legal_break(self, table : Table) -> bool:
        # see rules, Claude, use QBallHandler
        return True



    def assign_balls(self, player_index : int, pocketed_ball : Ball):
        pass


    def check_foul(self):
        pass


    def handle_foul(self):
        pass
    

    def advance_turn(self):
        self._current_turn += 1
    

    def is_legal_shot(self):
        pass


    def check_loss(self):
        pass

    def handle_loss(self):
        pass
    

    def check_win(self):
        pass
    

    def handle_win(self):
        pass
        

    # def get_winner(self):
    #     pass