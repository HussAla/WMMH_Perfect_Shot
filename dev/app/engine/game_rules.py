from engine.managers.profile_manager import Profile
from engine.pool_table import Table, Ball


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


    def place_bet(self, players : list[Profile], bet_amounts : list[int]):
        pass


    def is_legal_break(self, table : Table) -> bool:
        # if sum(x >= 4 for x in table)
        # >>> if 4 balls (minimum) collide with wall OR one ball pocketed AND cue ball not pocketed, legal.
        # >>> if less than 4 balls hit walls or triangle not hit OR 8 ball pocketed, illegal.
        # >>> if 8 ball pocketed, player is entitled for a rerack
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
