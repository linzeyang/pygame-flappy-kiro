"""
Bird sprite class for Flappy Bird clone
"""

import pygame

from asset_loader import asset_loader
from constants import SCREEN_HEIGHT, YELLOW, GRAVITY, FLAP_STRENGTH


class Bird(pygame.sprite.Sprite):
    """Bird class with basic physics and boundary collision detection"""

    def __init__(self, x, y):
        """Initialize the bird sprite"""
        super().__init__()

        # Create multiple bird frames for flapping animation
        self.bird_frames = self._create_bird_frames()
        self.current_frame = 0
        self.animation_timer = 0
        self.animation_speed = 8  # Frames between animation updates

        # Set initial image and rect
        self.original_image = self.bird_frames[0]
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect()

        # Set initial position
        self.rect.centerx = x
        self.rect.centery = y

        # Physics properties
        self.velocity_y = 0
        self.gravity = GRAVITY
        self.flap_strength = FLAP_STRENGTH

        # Rotation properties
        self.rotation = 0
        self.max_rotation_up = -30  # Maximum upward rotation in degrees
        self.max_rotation_down = 90  # Maximum downward rotation in degrees

    def _create_bird_frames(self):
        """Create multiple frames for bird flapping animation with fallback graphics"""
        try:
            # Try to load bird images from assets folder
            frames = []
            for i in range(3):
                image_path = f"assets/bird_frame_{i + 1}.png"
                # Load image without forcing size to preserve the ghost character
                frame = asset_loader.load_image(image_path, None, YELLOW)
                frames.append(frame)

            # Check if we successfully loaded actual images (not fallbacks)
            # If the first frame is not a solid color fallback, we have real images
            if frames and frames[0].get_size() != (
                50,
                50,
            ):  # Not the default fallback size
                print("Loaded custom bird images successfully!")
                return frames
            else:
                # Use fallback frames
                print("Using fallback bird frames")
                return asset_loader.create_bird_frames((30, 20))

        except Exception as e:
            print(f"Error creating bird frames: {e}")
            # Use asset loader fallback
            return asset_loader.create_bird_frames((30, 20))

    def flap(self):
        """Make the bird flap (apply upward velocity)"""
        self.velocity_y = self.flap_strength

    def update(self):
        """Update bird position and apply physics"""
        # Apply gravity
        self.velocity_y += self.gravity

        # Update position
        self.rect.y += self.velocity_y

        # Update flapping animation
        self._update_animation()

        # Update rotation based on velocity
        self._update_rotation()

    def _update_animation(self):
        """Update bird flapping animation"""
        self.animation_timer += 1
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.current_frame = (self.current_frame + 1) % len(self.bird_frames)
            self.original_image = self.bird_frames[self.current_frame]

    def _update_rotation(self):
        """Update bird rotation based on velocity direction"""
        # Calculate rotation based on velocity
        if self.velocity_y < -2:  # Moving up fast
            self.rotation = self.max_rotation_up
        elif self.velocity_y > 5:  # Falling fast
            self.rotation = self.max_rotation_down
        else:  # Gradual rotation based on velocity
            # Linear interpolation between rotations
            velocity_ratio = self.velocity_y / 10.0  # Normalize velocity
            velocity_ratio = max(-1, min(1, velocity_ratio))  # Clamp between -1 and 1

            if velocity_ratio < 0:  # Moving up
                self.rotation = self.max_rotation_up * abs(velocity_ratio)
            else:  # Moving down
                self.rotation = self.max_rotation_down * velocity_ratio

        # Apply rotation to the image
        self.image = pygame.transform.rotate(self.original_image, self.rotation)

        # Update rect to maintain center position after rotation
        old_center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = old_center

    def check_boundary_collision(self):
        """Check if bird has collided with screen boundaries"""
        # Check top boundary
        if self.rect.top <= 0:
            return True

        # Check bottom boundary
        if self.rect.bottom >= SCREEN_HEIGHT:
            return True

        return False

    def get_collision_rect(self):
        """Return collision rectangle for pipe detection"""
        return self.rect
