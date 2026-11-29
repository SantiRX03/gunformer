import json
import os

class LeaderboardManager:
    def __init__(self, filename = "leaderboard.json"):
        self.filename = filename
        self.scores = self.load_scores()

    def load_scores(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r") as f:
                    return json.load(f)
            except:
                pass

        return [
            {"initials": "CUB", "score": 1500, "distance": 800},
            {"initials": "NEO", "score": 1000, "distance": 500},
            {"initials": "GUN", "score": 500, "distance": 250}
        ]

    def save_scores(self):
        with open(self.filename, "w") as f:
            json.dump(self.scores, f, indent = 4)


    def is_high_score(self, new_score):
        if len(self.scores) < 5:
            return new_score > 0
        return new_score > self.scores[-1]["score"]

    def add_score(self, initials, score, distance):
        self.scores.append({
            "initials": initials.upper(),
            "score": score,
            "distance": distance
        })
        self.scores = sorted(self.scores, key = lambda x: x["score"], reverse = True)[:5]
        self.save_scores()