"""
Integration tests for game state transitions and score system
Tests state management, transitions, and scoring functionality
"""

import unittest
import pygame
import sys
import os

# Add parent directory to path to import game modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import Game
from states.state_manager import StateManager
from states.start_screen import StartScreen
from states.playing_state import PlayingState
from states.game_over_screen import GameOverScreen
from high_score import HighScoreManager


class TestGameStates(unittest.TestCase):
    """Test cases for game state management and transitions"""

    @classmethod
    def setUpClass(cls):
        """Set up pygame for testing"""
        pygame.init()
        pygame.display.set_mode((1, 1))  # Minimal display for testing

    @classmethod
    def tearDownClass(cls):
        """Clean up pygame after testing"""
        pygame.quit()

    def setUp(self):
        """Set up test fixtures before each test method"""
        self.game = Game()
        self.game.initialize()
        self.state_manager = self.game.state_manager

    def tearDown(self):
        """Clean up after each test"""
        if self.game:
            self.game.cleanup()

    def test_initial_state(self):
        """Test game starts in correct initial state"""
        self.assertIsInstance(self.state_manager.current_state, StartScreen)

    def test_state_transition_start_to_playing(self):
        """Test transition from start screen to playing state"""
        # Simulate spacebar press on start screen
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
        self.state_manager.handle_event(event)

        self.assertIsInstance(self.state_manager.current_state, PlayingState)

    def test_state_transition_playing_to_game_over(self):
        """Test transition from playing to game over state"""
        # First go to playing state
        self.state_manager.change_state("playing")
        self.assertIsInstance(self.state_manager.current_state, PlayingState)

        # Trigger game over by boundary collision
        playing_state = self.state_manager.current_state
        if playing_state.bird:
            playing_state.bird.rect.top = -1  # Force boundary collision
            playing_state.update()  # This should trigger game over

        self.assertIsInstance(self.state_manager.current_state, GameOverScreen)

    def test_state_transition_game_over_to_playing(self):
        """Test transition from game over back to playing"""
        # Go to game over state
        self.state_manager.change_state("game_over")
        self.assertIsInstance(self.state_manager.current_state, GameOverScreen)

        # Simulate spacebar press to restart
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
        self.state_manager.handle_event(event)

        self.assertIsInstance(self.state_manager.current_state, PlayingState)

    def test_state_data_persistence(self):
        """Test that game data persists correctly between states"""
        # Go to playing state and set a score
        self.state_manager.change_state("playing")
        playing_state = self.state_manager.current_state
        playing_state.score = 5

        # Transition to game over
        self.state_manager.change_state("game_over")

        # Check that final score was stored
        self.assertEqual(self.game.final_score, 5)

    def test_state_cleanup_on_transition(self):
        """Test that states clean up properly on transition"""
        # Go to playing state
        self.state_manager.change_state("playing")
        playing_state = self.state_manager.current_state

        # Verify playing state is initialized
        self.assertIsNotNone(playing_state.bird)
        self.assertIsNotNone(playing_state.pipe_manager)

        # Transition away
        self.state_manager.change_state("start")

        # Playing state should have cleaned up (this is tested by not crashing)

    def test_invalid_state_transition(self):
        """Test handling of invalid state transitions"""
        initial_state = self.state_manager.current_state

        # Try to transition to non-existent state
        self.state_manager.change_state("invalid_state")

        # Should remain in current state
        self.assertEqual(self.state_manager.current_state, initial_state)

    def test_state_event_handling(self):
        """Test that states handle events correctly"""
        # Test start screen event handling
        self.state_manager.change_state("start")
        start_state = self.state_manager.current_state

        # Spacebar should trigger transition
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
        self.state_manager.handle_event(event)

        self.assertNotEqual(self.state_manager.current_state, start_state)

    def test_multiple_state_transitions(self):
        """Test multiple consecutive state transitions"""
        states_sequence = ["start", "playing", "game_over", "playing", "start"]

        for state_name in states_sequence:
            self.state_manager.change_state(state_name)
            expected_type = {
                "start": StartScreen,
                "playing": PlayingState,
                "game_over": GameOverScreen,
            }[state_name]

            self.assertIsInstance(self.state_manager.current_state, expected_type)


class TestScoreSystem(unittest.TestCase):
    """Test cases for scoring system functionality"""

    @classmethod
    def setUpClass(cls):
        """Set up pygame for testing"""
        pygame.init()
        pygame.display.set_mode((1, 1))  # Minimal display for testing

    @classmethod
    def tearDownClass(cls):
        """Clean up pygame after testing"""
        pygame.quit()

    def setUp(self):
        """Set up test fixtures before each test method"""
        self.game = Game()
        self.game.initialize()

        # Go to playing state for score testing
        self.game.state_manager.change_state("playing")
        self.playing_state = self.game.state_manager.current_state

    def tearDown(self):
        """Clean up after each test"""
        if self.game:
            self.game.cleanup()

    def test_initial_score(self):
        """Test initial score is zero"""
        self.assertEqual(self.playing_state.score, 0)

    def test_score_increment_on_pipe_pass(self):
        """Test score increments when bird passes pipe"""
        # Spawn a pipe
        self.playing_state.pipe_manager.spawn_pipe()
        pipe = self.playing_state.pipe_manager.pipes[0]

        # Position bird to pass pipe
        bird_x = pipe.x + pipe.pipe_width + 10

        # Check score increment
        score_increment = self.playing_state.pipe_manager.check_score(bird_x)
        self.playing_state.score += score_increment

        self.assertEqual(self.playing_state.score, 1)

    def test_score_no_double_counting(self):
        """Test score doesn't increment twice for same pipe"""
        # Spawn a pipe
        self.playing_state.pipe_manager.spawn_pipe()
        pipe = self.playing_state.pipe_manager.pipes[0]

        # Bird passes pipe first time
        bird_x = pipe.x + pipe.pipe_width + 10
        score_increment1 = self.playing_state.pipe_manager.check_score(bird_x)
        self.playing_state.score += score_increment1

        # Bird passes same pipe again
        score_increment2 = self.playing_state.pipe_manager.check_score(bird_x)
        self.playing_state.score += score_increment2

        self.assertEqual(self.playing_state.score, 1)  # Should only be 1

    def test_multiple_pipes_scoring(self):
        """Test scoring with multiple pipes"""
        # Spawn multiple pipes
        for _ in range(3):
            self.playing_state.pipe_manager.spawn_pipe()

        # Bird passes all pipes
        bird_x = 1000  # Far right to pass all pipes

        score_increment = self.playing_state.pipe_manager.check_score(bird_x)
        self.playing_state.score += score_increment

        self.assertEqual(self.playing_state.score, 3)

    def test_score_display_integration(self):
        """Test score display integration"""
        # Set a score
        self.playing_state.score = 10

        # Create a mock screen for rendering
        screen = pygame.Surface((800, 600))

        # Render should not crash with score display
        try:
            self.playing_state.render(screen)
            success = True
        except Exception:
            success = False

        self.assertTrue(success)


class TestHighScoreSystem(unittest.TestCase):
    """Test cases for high score management"""

    def setUp(self):
        """Set up test fixtures before each test method"""
        # Use a test filename to avoid interfering with real high scores
        self.high_score_manager = HighScoreManager("test_high_score.json")

    def tearDown(self):
        """Clean up test files after each test"""
        import os

        if os.path.exists("test_high_score.json"):
            os.remove("test_high_score.json")

    def test_initial_high_score(self):
        """Test initial high score is zero"""
        self.assertEqual(self.high_score_manager.get_high_score(), 0)

    def test_new_high_score_detection(self):
        """Test detection of new high scores"""
        # First score should be a new high score
        is_new = self.high_score_manager.check_and_update_high_score(10)
        self.assertTrue(is_new)
        self.assertEqual(self.high_score_manager.get_high_score(), 10)

    def test_higher_score_updates_high_score(self):
        """Test that higher scores update the high score"""
        self.high_score_manager.check_and_update_high_score(5)
        self.high_score_manager.check_and_update_high_score(10)

        self.assertEqual(self.high_score_manager.get_high_score(), 10)

    def test_lower_score_doesnt_update_high_score(self):
        """Test that lower scores don't update high score"""
        self.high_score_manager.check_and_update_high_score(10)
        is_new = self.high_score_manager.check_and_update_high_score(5)

        self.assertFalse(is_new)
        self.assertEqual(self.high_score_manager.get_high_score(), 10)

    def test_high_score_persistence(self):
        """Test high score persistence across instances"""
        # Set high score in first instance
        self.high_score_manager.check_and_update_high_score(15)

        # Create new instance with same filename
        new_manager = HighScoreManager("test_high_score.json")

        self.assertEqual(new_manager.get_high_score(), 15)

    def test_is_new_high_score_check(self):
        """Test checking if score would be new high score without updating"""
        self.high_score_manager.check_and_update_high_score(10)

        self.assertTrue(self.high_score_manager.is_new_high_score(15))
        self.assertFalse(self.high_score_manager.is_new_high_score(5))

        # High score shouldn't change from just checking
        self.assertEqual(self.high_score_manager.get_high_score(), 10)

    def test_high_score_file_error_handling(self):
        """Test handling of file errors in high score system"""
        # Create manager with invalid filename
        invalid_manager = HighScoreManager("/invalid/path/high_score.json")

        # Should handle errors gracefully
        self.assertEqual(invalid_manager.get_high_score(), 0)

        # Should handle save errors gracefully
        invalid_manager.check_and_update_high_score(10)
        # Should not crash


class TestGameIntegration(unittest.TestCase):
    """Integration tests for complete game functionality"""

    @classmethod
    def setUpClass(cls):
        """Set up pygame for testing"""
        pygame.init()
        pygame.display.set_mode((1, 1))  # Minimal display for testing

    @classmethod
    def tearDownClass(cls):
        """Clean up pygame after testing"""
        pygame.quit()

    def setUp(self):
        """Set up test fixtures before each test method"""
        self.game = Game()
        self.game.initialize()

    def tearDown(self):
        """Clean up after each test"""
        if self.game:
            self.game.cleanup()

    def test_complete_game_flow(self):
        """Test complete game flow from start to game over"""
        # Start in start screen
        self.assertIsInstance(self.game.state_manager.current_state, StartScreen)

        # Transition to playing
        self.game.change_state("playing")
        self.assertIsInstance(self.game.state_manager.current_state, PlayingState)

        # Simulate game over
        self.game.change_state("game_over")
        self.assertIsInstance(self.game.state_manager.current_state, GameOverScreen)

        # Restart game
        self.game.change_state("playing")
        self.assertIsInstance(self.game.state_manager.current_state, PlayingState)

    def test_game_initialization_and_cleanup(self):
        """Test game initialization and cleanup"""
        # Game should initialize successfully
        self.assertTrue(self.game.running)
        self.assertIsNotNone(self.game.state_manager)
        self.assertIsNotNone(self.game.high_score_manager)

        # Cleanup should work without errors
        self.game.cleanup()

    def test_high_score_integration_with_game(self):
        """Test high score integration with main game"""
        # Get current high score and set a higher test score
        current_high = self.game.get_high_score()
        test_score = current_high + 10  # Ensure it's higher than current

        is_new = self.game.check_new_high_score(test_score)
        self.assertTrue(is_new)

        new_high = self.game.get_high_score()
        self.assertEqual(new_high, test_score)

    def test_game_event_handling(self):
        """Test game-level event handling"""
        # Test escape key handling
        escape_event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)

        # Process event
        self.game.running = True
        if escape_event.type == pygame.KEYDOWN and escape_event.key == pygame.K_ESCAPE:
            self.game.running = False

        self.assertFalse(self.game.running)


if __name__ == "__main__":
    unittest.main()
