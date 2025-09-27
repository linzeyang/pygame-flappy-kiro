"""
State Manager
Handles transitions between different game states
"""

from states.game_over_screen import GameOverScreen
from states.playing_state import PlayingState
from states.start_screen import StartScreen


class StateManager:
    """Manages game state transitions and current state"""

    def __init__(self, game):
        """Initialize the state manager"""
        self.game = game
        self.states = {}
        self.current_state = None

        # Create all game states
        self.states["start"] = StartScreen(game)
        self.states["playing"] = PlayingState(game)
        self.states["game_over"] = GameOverScreen(game)

        # Start with the start screen
        self.change_state("start")

    def change_state(self, state_name):
        """Change to a new state"""
        if state_name not in self.states:
            print(f"Warning: State '{state_name}' does not exist")
            return

        # Exit current state if it exists
        if self.current_state:
            self.current_state.exit()

        # Change to new state
        self.current_state = self.states[state_name]
        self.current_state.enter()

        print(f"Changed to state: {state_name}")

    def handle_event(self, event):
        """Delegate event handling to current state"""
        if self.current_state:
            self.current_state.handle_event(event)

    def update(self):
        """Update current state"""
        if self.current_state:
            self.current_state.update()

    def render(self, screen):
        """Render current state"""
        if self.current_state:
            self.current_state.render(screen)

    def cleanup(self):
        """Clean up all states and resources"""
        try:
            # Exit current state
            if self.current_state:
                self.current_state.exit()

            # Clean up all states
            for state_name, state in self.states.items():
                if hasattr(state, "cleanup"):
                    state.cleanup()

            self.states.clear()
            self.current_state = None

            print("State manager cleaned up successfully")
        except Exception as e:
            print(f"Error during state manager cleanup: {e}")
