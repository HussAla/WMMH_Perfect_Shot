from player_profile import Profile
from table import Table

class RuleSet:
    def __init__(self, players : list[Profile], table : Table):
        self._players : list[Profile] = players
        self._table : Table = table
        self._current_turn : int = 0
        self._winner_index : int = -1
        self._ball_assigned : dict = {}


    def assign_balls(self, player_index : int, pocketed_ball : Table):
        pass
    

    def check_win(self):
        pass
    

    def handle_win(self):
        pass


    def check_loss(self):
        pass

    def handle_loss(self):
        pass
    

    def check_foul(self):
        pass


    def handle_foul(self):
        pass
    

    def get_winner(self):
        pass
    

    def advance_turn(self):
        self._current_turn += 1
    

    def place_bet(self):
        pass


    def is_legal_break(self):
        pass

    def is_legal_shot(self):
        pass