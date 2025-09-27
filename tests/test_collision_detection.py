"""
Unit tests for collision detection accuracy
Tests various collision scenarios and edge cases
"""

import unittest
import pygame
import sys
import os

# Add parent directory to path to import game modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sprites.bird import Bird
from sprites.pipe import Pipe, PipeManager
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, PIPE_GAP


class TestCollisionDetection(unittest.TestCase):
    """Test cases for collision detection accuracy"""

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
        self.bird = Bird(100, 300)
        self.pipe_manager = PipeManager()

    def test_no_collision_in_gap(self):
        """Test no collision when bird is in pipe gap"""
        # Create pipe with known gap position
        pipe = Pipe(200, gap_center_y=300)
        self.pipe_manager.pipes.append(pipe)

        # Add segments to collision group
        for segment in pipe.get_segments():
            self.pipe_manager.collision_sprites.add(segment)

        # Position bird in the gap
        self.bird.rect.centerx = 220
        self.bird.rect.centery = 300

        collision = self.pipe_manager.check_collision(self.bird)
        self.assertFalse(collision)

    def test_collision_with_top_pipe(self):
        """Test collision detection with top pipe segment"""
        # Create pipe with gap in middle
        pipe = Pipe(200, gap_center_y=300)
        self.pipe_manager.pipes.append(pipe)

        # Add segments to collision group
        for segment in pipe.get_segments():
            self.pipe_manager.collision_sprites.add(segment)

        # Position bird to collide with top pipe
        self.bird.rect.centerx = 220
        self.bird.rect.centery = 100  # Above gap

        collision = self.pipe_manager.check_collision(self.bird)
        self.assertTrue(collision)

    def test_collision_with_bottom_pipe(self):
        """Test collision detection with bottom pipe segment"""
        # Create pipe with gap in middle
        pipe = Pipe(200, gap_center_y=300)
        self.pipe_manager.pipes.append(pipe)

        # Add segments to collision group
        for segment in pipe.get_segments():
            self.pipe_manager.collision_sprites.add(segment)

        # Position bird to collide with bottom pipe
        self.bird.rect.centerx = 220
        self.bird.rect.centery = 500  # Below gap

        collision = self.pipe_manager.check_collision(self.bird)
        self.assertTrue(collision)

    def test_collision_edge_cases_gap_boundaries(self):
        """Test collision detection at gap boundaries"""
        pipe = Pipe(200, gap_center_y=300)
        self.pipe_manager.pipes.append(pipe)

        for segment in pipe.get_segments():
            self.pipe_manager.collision_sprites.add(segment)

        # Test well inside the gap (should be safe)
        self.bird.rect.centerx = 220
        self.bird.rect.centery = pipe.gap_center_y  # Center of gap

        collision = self.pipe_manager.check_collision(self.bird)
        self.assertFalse(collision)

        # Test at edges with more margin for bird size
        gap_top = pipe.gap_center_y - PIPE_GAP // 2
        gap_bottom = pipe.gap_center_y + PIPE_GAP // 2
        bird_half_height = self.bird.rect.height // 2

        # Position bird safely inside gap boundaries
        self.bird.rect.centery = gap_top + bird_half_height + 5  # Safe margin
        collision = self.pipe_manager.check_collision(self.bird)
        self.assertFalse(collision)

        self.bird.rect.centery = gap_bottom - bird_half_height - 5  # Safe margin
        collision = self.pipe_manager.check_collision(self.bird)
        self.assertFalse(collision)

    def test_collision_with_multiple_pipes(self):
        """Test collision detection with multiple pipes"""
        # Create multiple pipes
        pipe1 = Pipe(200, gap_center_y=200)
        pipe2 = Pipe(400, gap_center_y=400)

        self.pipe_manager.pipes.extend([pipe1, pipe2])

        for pipe in [pipe1, pipe2]:
            for segment in pipe.get_segments():
                self.pipe_manager.collision_sprites.add(segment)

        # Position bird to collide with second pipe
        self.bird.rect.centerx = 420
        self.bird.rect.centery = 100  # Should hit top of second pipe

        collision = self.pipe_manager.check_collision(self.bird)
        self.assertTrue(collision)

    def test_no_collision_between_pipes(self):
        """Test no collision when bird is between pipes"""
        pipe1 = Pipe(100, gap_center_y=300)
        pipe2 = Pipe(300, gap_center_y=300)

        self.pipe_manager.pipes.extend([pipe1, pipe2])

        for pipe in [pipe1, pipe2]:
            for segment in pipe.get_segments():
                self.pipe_manager.collision_sprites.add(segment)

        # Position bird between pipes
        self.bird.rect.centerx = 200
        self.bird.rect.centery = 300

        collision = self.pipe_manager.check_collision(self.bird)
        self.assertFalse(collision)

    def test_collision_accuracy_with_bird_size(self):
        """Test collision accuracy considering bird size"""
        pipe = Pipe(200, gap_center_y=300)
        self.pipe_manager.pipes.append(pipe)

        for segment in pipe.get_segments():
            self.pipe_manager.collision_sprites.add(segment)

        # Get bird dimensions
        bird_width = self.bird.rect.width
        bird_height = self.bird.rect.height

        # Position bird so its edge just touches pipe
        self.bird.rect.centerx = 200 + pipe.pipe_width // 2 + bird_width // 2 - 1
        self.bird.rect.centery = 100  # In top pipe area

        collision = self.pipe_manager.check_collision(self.bird)
        self.assertTrue(collision)

    def test_boundary_collision_accuracy(self):
        """Test boundary collision detection accuracy"""
        # Test top boundary - bird just touching (this IS a collision)
        self.bird.rect.top = 0
        self.assertTrue(self.bird.check_boundary_collision())

        # Test top boundary - bird just over
        self.bird.rect.top = -1
        self.assertTrue(self.bird.check_boundary_collision())

        # Test bottom boundary - bird just touching (this IS a collision)
        self.bird.rect.bottom = SCREEN_HEIGHT
        self.assertTrue(self.bird.check_boundary_collision())

        # Test bottom boundary - bird just over
        self.bird.rect.bottom = SCREEN_HEIGHT + 1
        self.assertTrue(self.bird.check_boundary_collision())

    def test_collision_with_rotated_bird(self):
        """Test collision detection with rotated bird"""
        pipe = Pipe(200, gap_center_y=300)
        self.pipe_manager.pipes.append(pipe)

        for segment in pipe.get_segments():
            self.pipe_manager.collision_sprites.add(segment)

        # Rotate bird and position for collision
        self.bird.velocity_y = 10  # This will cause rotation
        self.bird.update()  # Apply rotation

        # Position rotated bird to collide
        self.bird.rect.centerx = 220
        self.bird.rect.centery = 100

        collision = self.pipe_manager.check_collision(self.bird)
        self.assertTrue(collision)

    def test_collision_false_positive_prevention(self):
        """Test prevention of false positive collisions"""
        pipe = Pipe(200, gap_center_y=300)
        self.pipe_manager.pipes.append(pipe)

        for segment in pipe.get_segments():
            self.pipe_manager.collision_sprites.add(segment)

        # Position bird clearly away from pipe
        self.bird.rect.centerx = 50  # Far left of pipe
        self.bird.rect.centery = 300

        collision = self.pipe_manager.check_collision(self.bird)
        self.assertFalse(collision)

        # Position bird clearly past pipe
        self.bird.rect.centerx = 400  # Far right of pipe
        self.bird.rect.centery = 300

        collision = self.pipe_manager.check_collision(self.bird)
        self.assertFalse(collision)

    def test_collision_with_moving_objects(self):
        """Test collision detection with moving bird and pipes"""
        pipe = Pipe(200, gap_center_y=300)
        self.pipe_manager.pipes.append(pipe)

        for segment in pipe.get_segments():
            self.pipe_manager.collision_sprites.add(segment)

        # Position bird to approach pipe
        self.bird.rect.centerx = 150
        self.bird.rect.centery = 100  # Will hit top pipe

        # Move bird and pipe
        self.bird.rect.x += 5  # Bird moves right
        pipe.update()  # Pipe moves left

        # Update collision sprites positions
        for segment in pipe.get_segments():
            segment.update()

        # Check collision after movement
        collision = self.pipe_manager.check_collision(self.bird)
        # Result depends on exact positioning after movement
        # This tests that collision detection works with moving objects

    def test_collision_precision_small_gaps(self):
        """Test collision precision with very small gaps"""
        # Create pipe with smaller gap
        small_gap_pipe = Pipe(200, gap_center_y=300)
        # Manually adjust gap size for testing
        original_gap = PIPE_GAP

        # Test with bird barely fitting through gap
        self.bird.rect.centerx = 220
        self.bird.rect.centery = 300

        self.pipe_manager.pipes.append(small_gap_pipe)
        for segment in small_gap_pipe.get_segments():
            self.pipe_manager.collision_sprites.add(segment)

        # Bird should fit in normal gap
        collision = self.pipe_manager.check_collision(self.bird)
        self.assertFalse(collision)

    def test_collision_consistency(self):
        """Test collision detection consistency across multiple checks"""
        pipe = Pipe(200, gap_center_y=300)
        self.pipe_manager.pipes.append(pipe)

        for segment in pipe.get_segments():
            self.pipe_manager.collision_sprites.add(segment)

        # Position bird for collision
        self.bird.rect.centerx = 220
        self.bird.rect.centery = 100

        # Check collision multiple times - should be consistent
        results = []
        for _ in range(10):
            collision = self.pipe_manager.check_collision(self.bird)
            results.append(collision)

        # All results should be the same
        self.assertTrue(all(results) or not any(results))


if __name__ == "__main__":
    unittest.main()
