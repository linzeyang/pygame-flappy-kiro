"""
Unit tests for Bird class
Tests bird physics, controls, and boundary detection
"""

import unittest
import pygame
import sys
import os

# Add parent directory to path to import game modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sprites.bird import Bird
from constants import SCREEN_HEIGHT, GRAVITY, FLAP_STRENGTH


class TestBird(unittest.TestCase):
    """Test cases for Bird class"""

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

    def test_bird_initialization(self):
        """Test bird initialization with correct properties"""
        self.assertEqual(self.bird.rect.centerx, 100)
        self.assertEqual(self.bird.rect.centery, 300)
        self.assertEqual(self.bird.velocity_y, 0)
        self.assertEqual(self.bird.gravity, GRAVITY)
        self.assertEqual(self.bird.flap_strength, FLAP_STRENGTH)

    def test_bird_flap(self):
        """Test bird flap applies correct upward velocity"""
        initial_velocity = self.bird.velocity_y
        self.bird.flap()

        # Velocity should change to flap strength (negative for upward)
        self.assertEqual(self.bird.velocity_y, FLAP_STRENGTH)
        self.assertLess(self.bird.velocity_y, initial_velocity)

    def test_bird_gravity_application(self):
        """Test gravity is applied correctly during update"""
        initial_velocity = self.bird.velocity_y
        initial_y = self.bird.rect.y

        self.bird.update()

        # Velocity should increase by gravity amount
        self.assertEqual(self.bird.velocity_y, initial_velocity + GRAVITY)

        # Position should change by velocity amount (accounting for floating point precision)
        expected_y = int(initial_y + initial_velocity + GRAVITY)
        self.assertEqual(self.bird.rect.y, expected_y)

    def test_bird_falling_physics(self):
        """Test bird falls correctly over multiple frames"""
        initial_y = self.bird.rect.y

        # Simulate several frames of falling
        for _ in range(10):
            self.bird.update()

        # Bird should have fallen down (positive Y direction)
        self.assertGreater(self.bird.rect.y, initial_y)
        self.assertGreater(self.bird.velocity_y, 0)

    def test_bird_flap_and_fall_cycle(self):
        """Test realistic flap and fall cycle"""
        initial_y = self.bird.rect.y

        # Flap the bird
        self.bird.flap()
        self.assertEqual(self.bird.velocity_y, FLAP_STRENGTH)

        # Update once - bird should move up
        self.bird.update()
        self.assertLess(self.bird.rect.y, initial_y)  # Moved up

        # Continue updating until bird starts falling
        frames_to_fall = 0
        while self.bird.velocity_y < 0 and frames_to_fall < 20:
            self.bird.update()
            frames_to_fall += 1

        # Bird should eventually start falling
        self.assertGreaterEqual(self.bird.velocity_y, 0)

    def test_boundary_collision_top(self):
        """Test collision detection with top boundary"""
        # Position bird at top boundary
        self.bird.rect.top = -1

        collision = self.bird.check_boundary_collision()
        self.assertTrue(collision)

    def test_boundary_collision_bottom(self):
        """Test collision detection with bottom boundary"""
        # Position bird at bottom boundary
        self.bird.rect.bottom = SCREEN_HEIGHT + 1

        collision = self.bird.check_boundary_collision()
        self.assertTrue(collision)

    def test_no_boundary_collision_in_bounds(self):
        """Test no collision when bird is within screen bounds"""
        # Position bird safely within bounds
        self.bird.rect.centery = SCREEN_HEIGHT // 2

        collision = self.bird.check_boundary_collision()
        self.assertFalse(collision)

    def test_boundary_collision_edge_cases(self):
        """Test boundary collision at exact edges"""
        # Test exactly at top edge (this IS a collision)
        self.bird.rect.top = 0
        self.assertTrue(self.bird.check_boundary_collision())

        # Test exactly at bottom edge (this IS a collision)
        self.bird.rect.bottom = SCREEN_HEIGHT
        self.assertTrue(self.bird.check_boundary_collision())

        # Test just inside boundaries (no collision)
        self.bird.rect.top = 1
        self.bird.rect.bottom = SCREEN_HEIGHT - 1
        self.assertFalse(self.bird.check_boundary_collision())

    def test_bird_rotation_upward_movement(self):
        """Test bird rotation when moving upward"""
        # Make bird move upward fast
        self.bird.velocity_y = -5
        self.bird.update()

        # Bird should rotate upward (negative rotation)
        self.assertLess(self.bird.rotation, 0)

    def test_bird_rotation_downward_movement(self):
        """Test bird rotation when falling"""
        # Make bird fall fast
        self.bird.velocity_y = 10
        self.bird.update()

        # Bird should rotate downward (positive rotation)
        self.assertGreater(self.bird.rotation, 0)

    def test_bird_animation_frames(self):
        """Test bird animation frame cycling"""
        initial_frame = self.bird.current_frame

        # Update multiple times to trigger animation
        for _ in range(self.bird.animation_speed + 1):
            self.bird.update()

        # Frame should have changed
        self.assertNotEqual(self.bird.current_frame, initial_frame)

    def test_collision_rect_accuracy(self):
        """Test collision rectangle matches bird position"""
        collision_rect = self.bird.get_collision_rect()

        self.assertEqual(collision_rect.centerx, self.bird.rect.centerx)
        self.assertEqual(collision_rect.centery, self.bird.rect.centery)
        self.assertEqual(collision_rect.width, self.bird.rect.width)
        self.assertEqual(collision_rect.height, self.bird.rect.height)

    def test_multiple_flaps(self):
        """Test multiple consecutive flaps"""
        for _ in range(5):
            self.bird.flap()
            self.assertEqual(self.bird.velocity_y, FLAP_STRENGTH)

    def test_bird_position_consistency(self):
        """Test bird position remains consistent with rect"""
        initial_center = self.bird.rect.center

        # Update bird
        self.bird.update()

        # Center should have moved based on velocity
        self.assertNotEqual(self.bird.rect.center, initial_center)


if __name__ == "__main__":
    unittest.main()
