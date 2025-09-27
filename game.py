"""
Flappy Bird Clone - Main Game Module
A simple Flappy Bird clone built with pygame
"""

import sys
import time

import pygame

from asset_loader import asset_loader
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from high_score import HighScoreManager
from states.state_manager import StateManager


class Game:
    """Main game class that handles initialization and game loop"""

    def __init__(self):
        """Initialize the game"""
        self.screen = None
        self.clock = None
        self.running = False

        # State management
        self.state_manager = None

        # High score management
        self.high_score_manager = HighScoreManager()

        # Game data
        self.final_score = 0

        # Performance monitoring
        self.fps_counter = 0
        self.fps_timer = 0
        self.current_fps = 0
        self.frame_times = []
        self.show_performance = False  # Toggle with F1 key

    def initialize(self):
        """Initialize pygame and create game window with error handling"""
        try:
            # Initialize pygame
            pygame.init()
            pygame.mixer.init()

            # Create game window
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
            pygame.display.set_caption("Flappy Bird Clone")

            # Initialize clock for frame rate control
            self.clock = pygame.time.Clock()

            # Initialize state manager
            self.state_manager = StateManager(self)

            self.running = True
            print("Game initialized successfully")
            return True

        except pygame.error as e:
            print(f"Failed to initialize pygame: {e}")
            return False
        except Exception as e:
            print(f"Unexpected error during initialization: {e}")
            return False

    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_F1:
                    # Toggle performance display
                    self.show_performance = not self.show_performance
                else:
                    # Delegate other key events to current state
                    if self.state_manager:
                        self.state_manager.handle_event(event)
            else:
                # Delegate other events to current state
                if self.state_manager:
                    self.state_manager.handle_event(event)

    def update(self):
        """Update game state"""
        if self.state_manager:
            self.state_manager.update()

    def render(self):
        """Render the game"""
        if self.state_manager:
            self.state_manager.render(self.screen)

        # Show performance information if enabled
        if self.show_performance:
            self._render_performance_info()

        # Update display
        pygame.display.flip()

    def _render_performance_info(self):
        """Render performance monitoring information"""
        try:
            font = pygame.font.Font(None, 24)

            # Display current FPS
            fps_text = font.render(
                f"FPS: {self.current_fps:.1f}", True, (255, 255, 255)
            )
            self.screen.blit(fps_text, (10, 10))

            # Display average frame time
            if self.frame_times:
                avg_frame_time = sum(self.frame_times) / len(self.frame_times)
                frame_time_text = font.render(
                    f"Frame Time: {avg_frame_time * 1000:.1f}ms", True, (255, 255, 255)
                )
                self.screen.blit(frame_time_text, (10, 35))

            # Display performance warning if FPS is low
            if self.current_fps < 50:
                warning_text = font.render("LOW FPS WARNING", True, (255, 0, 0))
                self.screen.blit(warning_text, (10, 60))

        except Exception:
            # Silently handle font rendering errors
            pass

    def run(self):
        """Main game loop with frame rate control and performance monitoring"""
        if not self.initialize():
            return False

        print("Starting game loop...")
        print("Press F1 to toggle performance display")

        try:
            while self.running:
                frame_start_time = time.time()

                # Handle events
                self.handle_events()

                # Update game state
                self.update()

                # Render game
                self.render()

                # Control frame rate (60 FPS)
                actual_fps = self.clock.tick(FPS)

                # Update performance monitoring
                self._update_performance_monitoring(frame_start_time, actual_fps)

        except Exception as e:
            print(f"Error in game loop: {e}")
            return False

        finally:
            self.cleanup()

        return True

    def _update_performance_monitoring(self, frame_start_time, actual_fps):
        """Update performance monitoring data"""
        try:
            # Calculate frame time
            frame_time = time.time() - frame_start_time

            # Update frame times list (keep last 60 frames)
            self.frame_times.append(frame_time)
            if len(self.frame_times) > 60:
                self.frame_times.pop(0)

            # Update FPS counter
            self.fps_counter += 1
            current_time = time.time()

            # Update FPS display every second
            if current_time - self.fps_timer >= 1.0:
                self.current_fps = self.fps_counter / (current_time - self.fps_timer)
                self.fps_counter = 0
                self.fps_timer = current_time

                # Log performance warnings
                if self.current_fps < 50:
                    print(f"Performance Warning: FPS dropped to {self.current_fps:.1f}")

        except Exception:
            # Silently handle performance monitoring errors
            pass

    def change_state(self, state_name):
        """Change game state through state manager"""
        if self.state_manager:
            self.state_manager.change_state(state_name)

    def get_high_score(self):
        """Get current high score"""
        return self.high_score_manager.get_high_score()

    def check_new_high_score(self, score):
        """Check if score is a new high score and update if necessary"""
        return self.high_score_manager.check_and_update_high_score(score)

    def is_new_high_score(self, score):
        """Check if given score would be a new high score without updating"""
        return self.high_score_manager.is_new_high_score(score)

    def cleanup(self):
        """Clean up resources on game exit"""
        try:
            # Clean up state manager resources
            if self.state_manager:
                self.state_manager.cleanup()

            # Clean up high score manager
            if self.high_score_manager:
                self.high_score_manager.save_high_score()

            # Clean up asset loader
            asset_loader.cleanup()

            # Clean up pygame resources
            pygame.mixer.quit()
            pygame.quit()

            print("Game resources cleaned up successfully")
        except Exception as e:
            print(f"Error during cleanup: {e}")
            # Force cleanup even if errors occur
            try:
                pygame.mixer.quit()
                pygame.quit()
            except Exception:
                pass


def main():
    """Main entry point"""
    print("Starting Flappy Bird Clone...")

    # Check if pygame is available
    try:
        import pygame  # noqa: F401
    except ImportError:
        print("Error: pygame is not installed. Please install pygame to run this game.")
        print("Install with: pip install pygame")
        sys.exit(1)

    # Create and run game
    game = Game()
    success = game.run()

    if success:
        print("Game exited successfully")
        sys.exit(0)
    else:
        print("Game exited with errors")
        sys.exit(1)


if __name__ == "__main__":
    main()
