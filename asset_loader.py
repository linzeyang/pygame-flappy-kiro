"""
Asset Loader with Fallback Graphics
Handles loading of game assets with graceful fallbacks for missing files
"""

import os

import pygame

from constants import YELLOW, GREEN, WHITE, BLACK


class AssetLoader:
    """Handles asset loading with fallback graphics for missing files"""

    def __init__(self):
        """Initialize the asset loader"""
        self.loaded_assets = {}
        self.fallback_surfaces = {}

    def load_image(self, path, size=None, fallback_color=WHITE):
        """Load an image with fallback to colored rectangle

        Args:
            path: Path to image file
            size: Tuple (width, height) for scaling/fallback size
            fallback_color: Color to use for fallback rectangle

        Returns:
            pygame.Surface: Loaded image or fallback surface
        """
        # Check if already loaded
        cache_key = f"{path}_{size}_{fallback_color}"
        if cache_key in self.loaded_assets:
            return self.loaded_assets[cache_key]

        try:
            # Try to load the image
            if os.path.exists(path):
                image = pygame.image.load(path)

                # Scale if size specified
                if size:
                    image = pygame.transform.scale(image, size)

                # Cache and return
                self.loaded_assets[cache_key] = image
                return image
            else:
                # File doesn't exist, create fallback
                return self._create_fallback_image(
                    size or (50, 50), fallback_color, cache_key
                )

        except pygame.error as e:
            print(f"Failed to load image {path}: {e}")
            return self._create_fallback_image(
                size or (50, 50), fallback_color, cache_key
            )
        except Exception as e:
            print(f"Unexpected error loading image {path}: {e}")
            return self._create_fallback_image(
                size or (50, 50), fallback_color, cache_key
            )

    def _create_fallback_image(self, size, color, cache_key):
        """Create a fallback colored rectangle

        Args:
            size: Tuple (width, height)
            color: RGB color tuple
            cache_key: Key for caching

        Returns:
            pygame.Surface: Fallback surface
        """
        try:
            surface = pygame.Surface(size, pygame.SRCALPHA)
            surface.fill(color)

            # Add a simple border to make it more visible
            pygame.draw.rect(surface, BLACK, surface.get_rect(), 2)

            # Cache the fallback
            self.loaded_assets[cache_key] = surface
            return surface

        except Exception as e:
            print(f"Error creating fallback surface: {e}")
            # Return minimal surface as last resort
            return pygame.Surface((10, 10))

    def load_font(self, path, size, fallback_size=None):
        """Load a font with fallback to default font

        Args:
            path: Path to font file (can be None for default)
            size: Font size
            fallback_size: Size to use if loading fails

        Returns:
            pygame.font.Font: Loaded font or default font
        """
        cache_key = f"font_{path}_{size}"
        if cache_key in self.loaded_assets:
            return self.loaded_assets[cache_key]

        try:
            if path and os.path.exists(path):
                font = pygame.font.Font(path, size)
            else:
                # Use default font
                font = pygame.font.Font(None, size)

            self.loaded_assets[cache_key] = font
            return font

        except pygame.error as e:
            print(f"Failed to load font {path}: {e}")
            try:
                # Try with fallback size
                fallback_font = pygame.font.Font(None, fallback_size or size)
                self.loaded_assets[cache_key] = fallback_font
                return fallback_font
            except Exception:
                # Return minimal font as last resort
                return pygame.font.Font(None, 24)
        except Exception as e:
            print(f"Unexpected error loading font {path}: {e}")
            return pygame.font.Font(None, 24)

    def load_sound(self, path, volume=1.0):
        """Load a sound with graceful fallback

        Args:
            path: Path to sound file
            volume: Volume level (0.0 to 1.0)

        Returns:
            pygame.mixer.Sound or None: Loaded sound or None if failed
        """
        cache_key = f"sound_{path}_{volume}"
        if cache_key in self.loaded_assets:
            return self.loaded_assets[cache_key]

        try:
            if os.path.exists(path):
                sound = pygame.mixer.Sound(path)
                sound.set_volume(volume)
                self.loaded_assets[cache_key] = sound
                return sound
            else:
                print(f"Sound file not found: {path}")
                self.loaded_assets[cache_key] = None
                return None

        except pygame.error as e:
            print(f"Failed to load sound {path}: {e}")
            self.loaded_assets[cache_key] = None
            return None
        except Exception as e:
            print(f"Unexpected error loading sound {path}: {e}")
            self.loaded_assets[cache_key] = None
            return None

    def create_bird_frames(self, size=(30, 20)):
        """Create fallback bird animation frames

        Args:
            size: Size of bird frames

        Returns:
            list: List of pygame surfaces for animation
        """
        cache_key = f"bird_frames_{size}"
        if cache_key in self.loaded_assets:
            return self.loaded_assets[cache_key]

        try:
            frames = []

            # Frame 1: Wings up
            frame1 = pygame.Surface(size, pygame.SRCALPHA)
            frame1.fill(YELLOW)
            # Add wing details
            wing_size = (size[0] // 4, size[1] // 5)
            pygame.draw.rect(
                frame1, (255, 200, 0), (size[0] // 6, size[1] // 4, *wing_size)
            )
            pygame.draw.rect(
                frame1, (255, 200, 0), (size[0] * 2 // 3, size[1] // 4, *wing_size)
            )
            frames.append(frame1)

            # Frame 2: Wings middle
            frame2 = pygame.Surface(size, pygame.SRCALPHA)
            frame2.fill(YELLOW)
            pygame.draw.rect(
                frame2, (255, 200, 0), (size[0] // 6, size[1] * 2 // 5, *wing_size)
            )
            pygame.draw.rect(
                frame2, (255, 200, 0), (size[0] * 2 // 3, size[1] * 2 // 5, *wing_size)
            )
            frames.append(frame2)

            # Frame 3: Wings down
            frame3 = pygame.Surface(size, pygame.SRCALPHA)
            frame3.fill(YELLOW)
            pygame.draw.rect(
                frame3, (255, 200, 0), (size[0] // 6, size[1] * 3 // 5, *wing_size)
            )
            pygame.draw.rect(
                frame3, (255, 200, 0), (size[0] * 2 // 3, size[1] * 3 // 5, *wing_size)
            )
            frames.append(frame3)

            self.loaded_assets[cache_key] = frames
            return frames

        except Exception as e:
            print(f"Error creating bird frames: {e}")
            # Return minimal frames
            return [pygame.Surface(size) for _ in range(3)]

    def create_pipe_surface(self, width, height, is_top=True):
        """Create fallback pipe surface

        Args:
            width: Pipe width
            height: Pipe height
            is_top: True if this is a top pipe

        Returns:
            pygame.Surface: Pipe surface
        """
        try:
            surface = pygame.Surface((width, height))
            surface.fill(GREEN)

            # Add pipe cap for visual appeal
            if height > 0:
                cap_height = min(20, height)
                cap_width = width + 10
                cap_surface = pygame.Surface((cap_width, cap_height))
                cap_surface.fill(GREEN)

                if is_top:
                    # Cap at bottom of top pipe
                    surface.blit(cap_surface, (-5, height - cap_height))
                else:
                    # Cap at top of bottom pipe
                    surface.blit(cap_surface, (-5, 0))

            return surface

        except Exception as e:
            print(f"Error creating pipe surface: {e}")
            # Return minimal surface
            return pygame.Surface((width, height))

    def cleanup(self):
        """Clean up loaded assets"""
        try:
            # Clear asset cache
            self.loaded_assets.clear()
            self.fallback_surfaces.clear()
            print("Asset loader cleaned up successfully")
        except Exception as e:
            print(f"Error during asset loader cleanup: {e}")


# Global asset loader instance
asset_loader = AssetLoader()
