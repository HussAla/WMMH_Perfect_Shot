import json

class StatsManager:
    def __init__(self):
        self.global_stats = {}

    def log_game_finished(self, winner_name, duration, total_shots):
        """Updates the statistics.json with final game data."""
        pass

    def get_leaderboard(self):
        """Returns players ranked by win rate."""
        pass

    def save_stats(self):
        with open("data/statistics.json", "w") as f:
            json.dump(self.global_stats, f)