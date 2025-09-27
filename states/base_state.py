"""
Base State Class
Defines the interface that all game states must implement
"""

from abc import ABC, abstractmethod


class BaseState(ABC):
    """Abstract base class for all game states"""

    def __init__(self, game):
        """Initialize the state with reference to the main game object"""
        self.game = game

    @abstractmethod
    def handle_event(self, event):
        """Handle pygame events for this state"""
        pass

    @abstractmethod
    def update(self):
        """Update the state logic"""
        pass

    @abstractmethod
    def render(self, screen):
        """Render the state to the screen"""
        pass

    def enter(self):
        """Called when entering this state (optional override)"""
        pass

    def exit(self):
        """Called when exiting this state (optional override)"""
        pass
