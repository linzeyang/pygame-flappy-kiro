"""
Start Screen State
Displays the initial menu with instructions and spacebar to start
"""

import pygame

from asset_loader import asset_loader
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLUE
from states.base_state import BaseState


class StartScreen(BaseState):
    """Start screen state with instructions and spacebar to start"""

    def __init__(self, game):
        """Initialize the start screen with fallback fonts"""
        super().__init__(game)
        try:
            self.font_large = asset_loader.load_font("assets/title_font.ttf", 72, 72)
            self.font_medium = asset_loader.load_font("assets/game_font.ttf", 48, 48)
            self.font_small = asset_loader.load_font("assets/game_font.ttf", 36, 36)
        except Exception as e:
            print(f"Error loading fonts in start screen: {e}")
            self.font_large = pygame.font.Font(None, 72)
            self.font_medium = pygame.font.Font(None, 48)
            self.font_small = pygame.font.Font(None, 36)

    def handle_event(self, event):
        """Handle events for start screen"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                # Transition to playing state
                self.game.change_state("playing")

    def update(self):
        """Update start screen (no updates needed)"""
        pass

    def render(self, screen):
        """Render the start screen"""
        # Fill screen with sky blue background
        screen.fill(BLUE)

        # Game title
        title_text = self.font_large.render("Flappy Bird Clone", True, WHITE)
        title_rect = title_text.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100)
        )
        screen.blit(title_text, title_rect)

        # Instructions
        instruction_lines = [
            "Press SPACE to flap your wings",
            "Avoid the pipes and ground",
            "Try to get the highest score!",
            "",
            "Press SPACE to start",
        ]

        y_offset = SCREEN_HEIGHT // 2 - 20
        for i, line in enumerate(instruction_lines):
            if line:  # Skip empty lines
                if i == len(instruction_lines) - 1:  # Last line (start instruction)
                    text = self.font_medium.render(line, True, WHITE)
                else:
                    text = self.font_small.render(line, True, WHITE)
                text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset + i * 40))
                screen.blit(text, text_rect)

    def enter(self):
        """Called when entering start screen state"""
        print("Entered start screen")

    def exit(self):
        """Called when exiting start screen state"""
        print("Exited start screen")

    def cleanup(self):
        """Clean up start screen resources"""
        try:
            # No specific cleanup needed for start screen
            print("Start screen cleaned up successfully")
        except Exception as e:
            print(f"Error during start screen cleanup: {e}")
