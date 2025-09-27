"""
Game Over Screen State
Displays final score and restart option
"""

import pygame

from asset_loader import asset_loader
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLUE
from states.base_state import BaseState


class GameOverScreen(BaseState):
    """Game over screen state showing final score with restart option"""

    def __init__(self, game):
        """Initialize the game over screen with fallback fonts"""
        super().__init__(game)
        try:
            self.font_large = asset_loader.load_font("assets/title_font.ttf", 72, 72)
            self.font_medium = asset_loader.load_font("assets/game_font.ttf", 48, 48)
            self.font_small = asset_loader.load_font("assets/game_font.ttf", 36, 36)
        except Exception as e:
            print(f"Error loading fonts in game over screen: {e}")
            self.font_large = pygame.font.Font(None, 72)
            self.font_medium = pygame.font.Font(None, 48)
            self.font_small = pygame.font.Font(None, 36)
        self.final_score = 0
        self.is_new_high_score = False

    def handle_event(self, event):
        """Handle events for game over screen"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                # Restart game by transitioning to playing state
                self.game.change_state("playing")

    def update(self):
        """Update game over screen (no updates needed)"""
        pass

    def render(self, screen):
        """Render the game over screen"""
        # Fill screen with sky blue background
        screen.fill(BLUE)

        # Game over title
        game_over_text = self.font_large.render("GAME OVER", True, WHITE)
        game_over_rect = game_over_text.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120)
        )
        screen.blit(game_over_text, game_over_rect)

        # Display final score
        final_score_text = self.font_medium.render(
            f"Final Score: {self.final_score}", True, WHITE
        )
        final_score_rect = final_score_text.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50)
        )
        screen.blit(final_score_text, final_score_rect)

        # Display high score
        high_score = self.game.get_high_score()
        high_score_text = self.font_small.render(
            f"High Score: {high_score}", True, WHITE
        )
        high_score_rect = high_score_text.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 10)
        )
        screen.blit(high_score_text, high_score_rect)

        # Display new high score indication if achieved
        if self.is_new_high_score:
            new_record_text = self.font_medium.render("NEW HIGH SCORE!", True, WHITE)
            new_record_rect = new_record_text.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20)
            )
            screen.blit(new_record_text, new_record_rect)

        # Restart instruction
        restart_text = self.font_medium.render("Press SPACE to restart", True, WHITE)
        restart_rect = restart_text.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60)
        )
        screen.blit(restart_text, restart_rect)

        # Additional instruction
        menu_text = self.font_small.render("Press ESC to quit", True, WHITE)
        menu_rect = menu_text.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100)
        )
        screen.blit(menu_text, menu_rect)

    def enter(self):
        """Called when entering game over state"""
        print("Entered game over screen")

        # Get final score from game object
        if hasattr(self.game, "final_score"):
            self.final_score = self.game.final_score

        # Check and update high score if necessary
        self.is_new_high_score = self.game.check_new_high_score(self.final_score)

        if self.is_new_high_score:
            print(f"New high score achieved: {self.final_score}")
        else:
            print(
                f"Final score: {self.final_score}, High score: {self.game.get_high_score()}"
            )

    def exit(self):
        """Called when exiting game over state"""
        print("Exited game over screen")

    def cleanup(self):
        """Clean up game over screen resources"""
        try:
            # Reset score data
            self.final_score = 0
            self.is_new_high_score = False
            print("Game over screen cleaned up successfully")
        except Exception as e:
            print(f"Error during game over screen cleanup: {e}")
