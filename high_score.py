"""
High Score Management Module
Handles persistence and comparison of high scores
"""

import json
import os


class HighScoreManager:
    """Manages high score persistence and comparison"""

    def __init__(self, filename="high_score.json"):
        """Initialize high score manager with filename"""
        self.filename = filename
        self.high_score = 0
        self.load_high_score()

    def load_high_score(self):
        """Load high score from file"""
        try:
            if os.path.exists(self.filename):
                with open(self.filename, "r") as f:
                    data = json.load(f)
                    self.high_score = data.get("high_score", 0)
                    print(f"Loaded high score: {self.high_score}")
            else:
                print("No high score file found, starting with 0")
                self.high_score = 0
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading high score: {e}")
            self.high_score = 0

    def save_high_score(self):
        """Save high score to file"""
        try:
            data = {"high_score": self.high_score}
            with open(self.filename, "w") as f:
                json.dump(data, f)
            print(f"Saved high score: {self.high_score}")
        except IOError as e:
            print(f"Error saving high score: {e}")

    def check_and_update_high_score(self, current_score):
        """Check if current score is a new high score and update if necessary"""
        if current_score > self.high_score:
            old_high_score = self.high_score
            self.high_score = current_score
            self.save_high_score()
            print(f"New high score! {old_high_score} -> {self.high_score}")
            return True
        return False

    def get_high_score(self):
        """Get current high score"""
        return self.high_score

    def is_new_high_score(self, score):
        """Check if given score would be a new high score"""
        return score > self.high_score
