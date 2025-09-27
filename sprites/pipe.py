"""
Pipe sprite class for Flappy Bird clone
"""

import random

import pygame

from asset_loader import asset_loader
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, GREEN, PIPE_SPEED, PIPE_GAP


class PipeSegment(pygame.sprite.Sprite):
    """Individual pipe segment for accurate collision detection"""

    def __init__(self, x, y, width, height, is_top=True):
        """Initialize a pipe segment with fallback graphics

        Args:
            x: X position
            y: Y position
            width: Width of the pipe segment
            height: Height of the pipe segment
            is_top: True if this is a top pipe segment
        """
        super().__init__()

        try:
            # Try to load pipe image from assets
            pipe_image_path = (
                "assets/pipe_top.png" if is_top else "assets/pipe_bottom.png"
            )
            self.image = asset_loader.load_image(
                pipe_image_path, (width, height), GREEN
            )

            # If it's a fallback (solid color), create enhanced pipe surface
            if self.image.get_at((0, 0)) == GREEN:
                self.image = asset_loader.create_pipe_surface(width, height, is_top)

        except Exception as e:
            print(f"Error creating pipe segment: {e}")
            # Use fallback pipe surface
            self.image = asset_loader.create_pipe_surface(width, height, is_top)

        # Set position
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        # Movement properties
        self.speed = PIPE_SPEED

    def update(self):
        """Update pipe segment position"""
        self.rect.x -= self.speed

    def is_off_screen(self):
        """Check if pipe segment has moved off screen"""
        return self.rect.right < 0


class Pipe:
    """Pipe class that manages top and bottom pipe segments"""

    def __init__(self, x, gap_center_y=None):
        """Initialize a pipe pair with top and bottom segments

        Args:
            x: X position of the pipe
            gap_center_y: Y position of gap center (random if None)
        """
        # Pipe dimensions
        self.pipe_width = 60
        self.x = x

        # Set gap center position (random if not specified)
        if gap_center_y is None:
            # Keep gap center within reasonable bounds
            min_gap_center = PIPE_GAP // 2 + 50
            max_gap_center = SCREEN_HEIGHT - PIPE_GAP // 2 - 50
            self.gap_center_y = random.randint(min_gap_center, max_gap_center)
        else:
            self.gap_center_y = gap_center_y

        # Calculate top and bottom pipe heights
        self.top_pipe_height = self.gap_center_y - PIPE_GAP // 2
        self.bottom_pipe_height = SCREEN_HEIGHT - (self.gap_center_y + PIPE_GAP // 2)

        # Create pipe segments
        self.segments = []

        # Create top pipe segment if it has height
        if self.top_pipe_height > 0:
            top_segment = PipeSegment(
                x, 0, self.pipe_width, self.top_pipe_height, is_top=True
            )
            self.segments.append(top_segment)

        # Create bottom pipe segment if it has height
        if self.bottom_pipe_height > 0:
            bottom_y = self.gap_center_y + PIPE_GAP // 2
            bottom_segment = PipeSegment(
                x, bottom_y, self.pipe_width, self.bottom_pipe_height, is_top=False
            )
            self.segments.append(bottom_segment)

        # Scoring properties
        self.scored = False  # Track if bird has passed this pipe for scoring

    def update(self):
        """Update all pipe segments"""
        for segment in self.segments:
            segment.update()

        # Update x position for scoring calculations
        self.x -= PIPE_SPEED

    def is_off_screen(self):
        """Check if pipe has moved completely off the left side of screen"""
        if not self.segments:
            return True
        return self.segments[0].is_off_screen()

    def has_passed_bird(self, bird_x):
        """Check if bird has passed this pipe (for scoring)

        Args:
            bird_x: X position of the bird

        Returns:
            bool: True if bird has passed this pipe
        """
        return bird_x > self.x + self.pipe_width

    def get_segments(self):
        """Get all pipe segments for collision detection

        Returns:
            list: List of PipeSegment sprites
        """
        return self.segments

    def draw(self, screen):
        """Draw all pipe segments

        Args:
            screen: pygame surface to draw on
        """
        for segment in self.segments:
            screen.blit(segment.image, segment.rect)


class PipeManager:
    """Manages pipe generation, movement, and cleanup"""

    def __init__(self):
        """Initialize the pipe manager"""
        self.pipes = []  # List of Pipe objects
        self.collision_sprites = (
            pygame.sprite.Group()
        )  # Group of PipeSegment sprites for collision
        self.last_pipe_time = 0
        self.pipe_spawn_interval = 2000  # milliseconds between pipe spawns

    def update(self, current_time):
        """Update all pipes and handle generation/cleanup

        Args:
            current_time: Current game time in milliseconds
        """
        # Update all existing pipes
        for pipe in self.pipes[
            :
        ]:  # Use slice copy to avoid modification during iteration
            pipe.update()

            # Remove pipes that have moved off screen
            if pipe.is_off_screen():
                # Remove pipe segments from collision group
                for segment in pipe.get_segments():
                    self.collision_sprites.remove(segment)
                # Remove pipe from list
                self.pipes.remove(pipe)

        # Generate new pipes at intervals
        if current_time - self.last_pipe_time > self.pipe_spawn_interval:
            self.spawn_pipe()
            self.last_pipe_time = current_time

    def spawn_pipe(self):
        """Spawn a new pipe at the right side of the screen"""
        new_pipe = Pipe(SCREEN_WIDTH)
        self.pipes.append(new_pipe)

        # Add pipe segments to collision group
        for segment in new_pipe.get_segments():
            self.collision_sprites.add(segment)

    def draw(self, screen):
        """Draw all pipes to the screen

        Args:
            screen: pygame surface to draw on
        """
        for pipe in self.pipes:
            pipe.draw(screen)

    def check_collision(self, bird_sprite):
        """Check collision between bird and any pipe using pygame.sprite.spritecollide

        Args:
            bird_sprite: Bird sprite object

        Returns:
            bool: True if collision detected
        """
        # Use pygame's built-in sprite collision detection with pipe segments
        collided_segments = pygame.sprite.spritecollide(
            bird_sprite, self.collision_sprites, False
        )
        return len(collided_segments) > 0

    def check_score(self, bird_x):
        """Check if bird has passed any pipes for scoring

        Args:
            bird_x: X position of the bird

        Returns:
            int: Number of pipes passed (for score increment)
        """
        score_increment = 0
        for pipe in self.pipes:
            if not pipe.scored and pipe.has_passed_bird(bird_x):
                pipe.scored = True
                score_increment += 1
        return score_increment

    def clear_all(self):
        """Remove all pipes (for game restart)"""
        self.pipes.clear()
        self.collision_sprites.empty()
        self.last_pipe_time = 0
