"""
Unit tests for Pipe classes
Tests pipe generation, movement, and collision mechanics
"""

import unittest
import pygame
import sys
import os

# Add parent directory to path to import game modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sprites.pipe import Pipe, PipeSegment, PipeManager
from sprites.bird import Bird
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, PIPE_SPEED, PIPE_GAP


class TestPipeSegment(unittest.TestCase):
    """Test cases for PipeSegment class"""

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
        self.pipe_segment = PipeSegment(100, 50, 60, 200, is_top=True)

    def test_pipe_segment_initialization(self):
        """Test pipe segment initialization with correct properties"""
        self.assertEqual(self.pipe_segment.rect.x, 100)
        self.assertEqual(self.pipe_segment.rect.y, 50)
        self.assertEqual(self.pipe_segment.rect.width, 60)
        self.assertEqual(self.pipe_segment.rect.height, 200)
        self.assertEqual(self.pipe_segment.speed, PIPE_SPEED)

    def test_pipe_segment_movement(self):
        """Test pipe segment moves left at correct speed"""
        initial_x = self.pipe_segment.rect.x

        self.pipe_segment.update()

        # Should move left by speed amount
        self.assertEqual(self.pipe_segment.rect.x, initial_x - PIPE_SPEED)

    def test_pipe_segment_off_screen_detection(self):
        """Test off-screen detection"""
        # Position segment off screen
        self.pipe_segment.rect.x = -100
        self.assertTrue(self.pipe_segment.is_off_screen())

        # Position segment on screen
        self.pipe_segment.rect.x = 100
        self.assertFalse(self.pipe_segment.is_off_screen())

    def test_pipe_segment_multiple_updates(self):
        """Test pipe segment movement over multiple frames"""
        initial_x = self.pipe_segment.rect.x
        frames = 10

        for _ in range(frames):
            self.pipe_segment.update()

        expected_x = initial_x - (PIPE_SPEED * frames)
        self.assertEqual(self.pipe_segment.rect.x, expected_x)


class TestPipe(unittest.TestCase):
    """Test cases for Pipe class"""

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
        self.pipe = Pipe(SCREEN_WIDTH, gap_center_y=300)

    def test_pipe_initialization(self):
        """Test pipe initialization with correct gap positioning"""
        self.assertEqual(self.pipe.x, SCREEN_WIDTH)
        self.assertEqual(self.pipe.gap_center_y, 300)
        self.assertEqual(self.pipe.pipe_width, 60)
        self.assertFalse(self.pipe.scored)

    def test_pipe_gap_calculation(self):
        """Test pipe gap calculations are correct"""
        expected_top_height = self.pipe.gap_center_y - PIPE_GAP // 2
        expected_bottom_height = SCREEN_HEIGHT - (
            self.pipe.gap_center_y + PIPE_GAP // 2
        )

        self.assertEqual(self.pipe.top_pipe_height, expected_top_height)
        self.assertEqual(self.pipe.bottom_pipe_height, expected_bottom_height)

    def test_pipe_segments_creation(self):
        """Test pipe segments are created correctly"""
        segments = self.pipe.get_segments()

        # Should have 2 segments (top and bottom) for normal gap
        self.assertEqual(len(segments), 2)

        # Check segment positions
        top_segment = segments[0]
        bottom_segment = segments[1]

        self.assertEqual(top_segment.rect.y, 0)
        self.assertEqual(bottom_segment.rect.y, self.pipe.gap_center_y + PIPE_GAP // 2)

    def test_pipe_random_gap_generation(self):
        """Test random gap generation stays within bounds"""
        for _ in range(10):
            pipe = Pipe(SCREEN_WIDTH)  # Random gap

            # Gap center should be within reasonable bounds
            min_gap_center = PIPE_GAP // 2 + 50
            max_gap_center = SCREEN_HEIGHT - PIPE_GAP // 2 - 50

            self.assertGreaterEqual(pipe.gap_center_y, min_gap_center)
            self.assertLessEqual(pipe.gap_center_y, max_gap_center)

    def test_pipe_movement(self):
        """Test pipe movement updates position"""
        initial_x = self.pipe.x

        self.pipe.update()

        self.assertEqual(self.pipe.x, initial_x - PIPE_SPEED)

    def test_pipe_off_screen_detection(self):
        """Test pipe off-screen detection"""
        # Move pipe off screen
        self.pipe.x = -100
        for segment in self.pipe.segments:
            segment.rect.x = -100

        self.assertTrue(self.pipe.is_off_screen())

    def test_pipe_bird_passing_detection(self):
        """Test detection of bird passing through pipe"""
        bird_x = self.pipe.x + self.pipe.pipe_width + 10

        self.assertTrue(self.pipe.has_passed_bird(bird_x))

        bird_x = self.pipe.x - 10
        self.assertFalse(self.pipe.has_passed_bird(bird_x))

    def test_pipe_extreme_gap_positions(self):
        """Test pipe creation with extreme gap positions"""
        # Very high gap
        high_pipe = Pipe(SCREEN_WIDTH, gap_center_y=100)
        self.assertGreater(len(high_pipe.get_segments()), 0)

        # Very low gap
        low_pipe = Pipe(SCREEN_WIDTH, gap_center_y=SCREEN_HEIGHT - 100)
        self.assertGreater(len(low_pipe.get_segments()), 0)


class TestPipeManager(unittest.TestCase):
    """Test cases for PipeManager class"""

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
        self.pipe_manager = PipeManager()
        self.bird = Bird(100, 300)

    def test_pipe_manager_initialization(self):
        """Test pipe manager initialization"""
        self.assertEqual(len(self.pipe_manager.pipes), 0)
        self.assertEqual(len(self.pipe_manager.collision_sprites), 0)
        self.assertEqual(self.pipe_manager.last_pipe_time, 0)

    def test_pipe_spawning(self):
        """Test pipe spawning functionality"""
        initial_count = len(self.pipe_manager.pipes)

        self.pipe_manager.spawn_pipe()

        self.assertEqual(len(self.pipe_manager.pipes), initial_count + 1)
        self.assertGreater(len(self.pipe_manager.collision_sprites), 0)

    def test_pipe_automatic_generation(self):
        """Test automatic pipe generation based on time"""
        # Simulate time passing beyond spawn interval
        current_time = self.pipe_manager.pipe_spawn_interval + 100

        self.pipe_manager.update(current_time)

        # Should have spawned at least one pipe
        self.assertGreater(len(self.pipe_manager.pipes), 0)

    def test_pipe_cleanup_off_screen(self):
        """Test cleanup of off-screen pipes"""
        # Spawn a pipe and move it off screen
        self.pipe_manager.spawn_pipe()
        pipe = self.pipe_manager.pipes[0]

        # Move pipe far off screen
        for _ in range(500):  # Move pipe way off screen
            pipe.update()

        # Update manager to trigger cleanup
        self.pipe_manager.update(0)

        # Pipe should be removed
        self.assertEqual(len(self.pipe_manager.pipes), 0)
        self.assertEqual(len(self.pipe_manager.collision_sprites), 0)

    def test_collision_detection_no_collision(self):
        """Test collision detection when no collision occurs"""
        self.pipe_manager.spawn_pipe()

        # Position bird away from pipes
        self.bird.rect.centerx = 50
        self.bird.rect.centery = 300

        collision = self.pipe_manager.check_collision(self.bird)
        self.assertFalse(collision)

    def test_collision_detection_with_collision(self):
        """Test collision detection when collision occurs"""
        self.pipe_manager.spawn_pipe()
        pipe = self.pipe_manager.pipes[0]

        # Position bird to collide with pipe segment
        if pipe.get_segments():
            segment = pipe.get_segments()[0]
            self.bird.rect.center = segment.rect.center

            collision = self.pipe_manager.check_collision(self.bird)
            self.assertTrue(collision)

    def test_score_detection_no_pass(self):
        """Test score detection when bird hasn't passed pipe"""
        self.pipe_manager.spawn_pipe()

        # Bird is behind pipe
        bird_x = self.pipe_manager.pipes[0].x - 50

        score_increment = self.pipe_manager.check_score(bird_x)
        self.assertEqual(score_increment, 0)

    def test_score_detection_with_pass(self):
        """Test score detection when bird passes pipe"""
        self.pipe_manager.spawn_pipe()
        pipe = self.pipe_manager.pipes[0]

        # Bird has passed pipe
        bird_x = pipe.x + pipe.pipe_width + 10

        score_increment = self.pipe_manager.check_score(bird_x)
        self.assertEqual(score_increment, 1)
        self.assertTrue(pipe.scored)

    def test_score_detection_no_double_scoring(self):
        """Test that same pipe doesn't score twice"""
        self.pipe_manager.spawn_pipe()
        pipe = self.pipe_manager.pipes[0]

        # Bird passes pipe first time
        bird_x = pipe.x + pipe.pipe_width + 10
        score_increment1 = self.pipe_manager.check_score(bird_x)

        # Bird passes same pipe again
        score_increment2 = self.pipe_manager.check_score(bird_x)

        self.assertEqual(score_increment1, 1)
        self.assertEqual(score_increment2, 0)  # No additional score

    def test_multiple_pipes_scoring(self):
        """Test scoring with multiple pipes"""
        # Spawn multiple pipes
        for _ in range(3):
            self.pipe_manager.spawn_pipe()

        # Bird passes all pipes
        bird_x = SCREEN_WIDTH + 200

        score_increment = self.pipe_manager.check_score(bird_x)
        self.assertEqual(score_increment, 3)

    def test_pipe_manager_clear_all(self):
        """Test clearing all pipes"""
        # Spawn some pipes
        for _ in range(3):
            self.pipe_manager.spawn_pipe()

        self.pipe_manager.clear_all()

        self.assertEqual(len(self.pipe_manager.pipes), 0)
        self.assertEqual(len(self.pipe_manager.collision_sprites), 0)
        self.assertEqual(self.pipe_manager.last_pipe_time, 0)

    def test_pipe_generation_timing(self):
        """Test pipe generation timing intervals"""
        # First update should spawn a pipe
        self.pipe_manager.update(self.pipe_manager.pipe_spawn_interval + 1)
        self.assertEqual(len(self.pipe_manager.pipes), 1)

        # Update before next interval shouldn't spawn another
        self.pipe_manager.update(self.pipe_manager.pipe_spawn_interval + 500)
        self.assertEqual(len(self.pipe_manager.pipes), 1)

        # Update after next interval should spawn another
        next_spawn_time = (
            self.pipe_manager.last_pipe_time + self.pipe_manager.pipe_spawn_interval + 1
        )
        self.pipe_manager.update(next_spawn_time)
        self.assertEqual(len(self.pipe_manager.pipes), 2)


if __name__ == "__main__":
    unittest.main()
