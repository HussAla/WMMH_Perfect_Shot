from player_profile import Profile
from table import Table

class RuleSet:
    def __init__(self, players : list[Profile], table : Table):
        self._players : list[Profile] = players
        self._table : Table = table
        self._current_turn : int = 0