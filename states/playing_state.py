"""
Playing State
Handles the active gameplay state
"""

import pygame

from asset_loader import asset_loader
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLUE
from sprites.bird import Bird
from sprites.pipe import PipeManager
from states.base_state import BaseState


class PlayingState(BaseState):
    """Active gameplay state"""

    def __init__(self, game):
        """Initialize the playing state with fallback fonts"""
        super().__init__(game)
        self.bird = None
        self.bird_group = None
        self.pipe_manager = None
        self.score = 0

        # Load fonts with fallbacks
        try:
            self.font = asset_loader.load_font("assets/game_font.ttf", 48, 48)
            self.instruction_font = asset_loader.load_font(
                "assets/game_font.ttf", 36, 36
            )
        except Exception as e:
            print(f"Error loading fonts: {e}")
            self.font = pygame.font.Font(None, 48)
            self.instruction_font = pygame.font.Font(None, 36)

        # Visual feedback properties
        self.collision_flash = False
        self.collision_flash_timer = 0
        self.collision_flash_duration = 10  # frames

        # Background scrolling properties
        self.background_x = 0
        self.background_speed = 1

    def handle_event(self, event):
        """Handle events for playing state"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                # Make bird flap
                if self.bird:
                    self.bird.flap()

    def update(self):
        """Update playing state logic"""
        if self.bird and self.pipe_manager:
            # Update bird
            self.bird.update()

            # Update pipes
            current_time = pygame.time.get_ticks()
            self.pipe_manager.update(current_time)

            # Update background scrolling
            self.background_x -= self.background_speed
            if self.background_x <= -SCREEN_WIDTH:
                self.background_x = 0

            # Update collision flash effect
            if self.collision_flash:
                self.collision_flash_timer -= 1
                if self.collision_flash_timer <= 0:
                    self.collision_flash = False

            # Check for boundary collision
            if self.bird.check_boundary_collision():
                self._trigger_collision_flash()
                self.game.change_state("game_over")
                return

            # Check for pipe collision
            if self.pipe_manager.check_collision(self.bird):
                self._trigger_collision_flash()
                self.game.change_state("game_over")
                return

            # Check for scoring - bird passing through pipe gaps
            score_increment = self.pipe_manager.check_score(self.bird.rect.centerx)
            if score_increment > 0:
                self.score += score_increment
                print(f"Score: {self.score}")

    def _trigger_collision_flash(self):
        """Trigger collision visual feedback"""
        self.collision_flash = True
        self.collision_flash_timer = self.collision_flash_duration

    def render(self, screen):
        """Render the playing state"""
        # Draw scrolling background
        self._draw_scrolling_background(screen)

        # Draw pipes
        if self.pipe_manager:
            self.pipe_manager.draw(screen)

        # Draw bird
        if self.bird_group:
            self.bird_group.draw(screen)

        # Apply collision flash effect
        if self.collision_flash:
            flash_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            flash_surface.fill((255, 0, 0))  # Red flash
            flash_surface.set_alpha(100)  # Semi-transparent
            screen.blit(flash_surface, (0, 0))

        # Display current score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 30))
        screen.blit(score_text, score_rect)

        # Display instructions
        instruction_text = self.instruction_font.render(
            "Press SPACE to flap", True, WHITE
        )
        instruction_rect = instruction_text.get_rect(center=(SCREEN_WIDTH // 2, 80))
        screen.blit(instruction_text, instruction_rect)

    def _draw_scrolling_background(self, screen):
        """Draw scrolling background with cloud-like patterns"""
        # Fill with base sky blue
        screen.fill(BLUE)

        # Create simple cloud patterns that scroll
        cloud_color = (200, 220, 255)  # Light blue-white for clouds

        # Draw multiple layers of scrolling clouds at different speeds
        for i in range(3):
            cloud_x = (self.background_x * (0.3 + i * 0.2)) % (SCREEN_WIDTH + 100)
            cloud_y = 50 + i * 80

            # Draw simple cloud shapes (ellipses)
            pygame.draw.ellipse(screen, cloud_color, (cloud_x - 50, cloud_y, 80, 40))
            pygame.draw.ellipse(
                screen, cloud_color, (cloud_x - 20, cloud_y - 10, 60, 35)
            )
            pygame.draw.ellipse(screen, cloud_color, (cloud_x + 10, cloud_y, 70, 45))

            # Draw second set of clouds for seamless scrolling
            pygame.draw.ellipse(
                screen,
                cloud_color,
                (cloud_x - 50 + SCREEN_WIDTH + 100, cloud_y, 80, 40),
            )
            pygame.draw.ellipse(
                screen,
                cloud_color,
                (cloud_x - 20 + SCREEN_WIDTH + 100, cloud_y - 10, 60, 35),
            )
            pygame.draw.ellipse(
                screen,
                cloud_color,
                (cloud_x + 10 + SCREEN_WIDTH + 100, cloud_y, 70, 45),
            )

    def enter(self):
        """Called when entering playing state"""
        print("Entered playing state")

        # Initialize or reset game objects
        self.bird = Bird(100, SCREEN_HEIGHT // 2)
        self.bird_group = pygame.sprite.Group()
        self.bird_group.add(self.bird)

        # Initialize pipe manager
        self.pipe_manager = PipeManager()

        # Reset score
        self.score = 0

        # Reset visual effects
        self.collision_flash = False
        self.collision_flash_timer = 0
        self.background_x = 0

    def exit(self):
        """Called when exiting playing state"""
        print("Exited playing state")
        # Store final score in game object for game over screen
        self.game.final_score = self.score

    def cleanup(self):
        """Clean up playing state resources"""
        try:
            # Clear sprite groups
            if self.bird_group:
                self.bird_group.empty()

            # Clear pipe manager
            if self.pipe_manager:
                self.pipe_manager.clear_all()

            # Reset references
            self.bird = None
            self.bird_group = None
            self.pipe_manager = None

            print("Playing state cleaned up successfully")
        except Exception as e:
            print(f"Error during playing state cleanup: {e}")
