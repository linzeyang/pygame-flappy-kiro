# Design Document

## Overview

The Flappy Bird clone will be built using pygame with an object-oriented architecture that separates concerns into distinct classes and modules. The game will use pygame's sprite system for efficient collision detection and rendering, with a game state manager to handle different screens (start, playing, game over). The design emphasizes clean separation between game logic, rendering, and input handling to create a maintainable and extensible codebase.

## Architecture

### Core Components

1. **Game Engine** (`game.py`)

   - Main game loop and state management
   - Frame rate control and event handling
   - Coordinates between all game systems

2. **Game Objects** (`sprites/`)

   - Bird class with physics and animation
   - Pipe class with movement and collision detection
   - Background elements for visual appeal

3. **Game States** (`states/`)

   - StartScreen: Initial menu with instructions
   - PlayingState: Active gameplay
   - GameOverScreen: End game display with restart option

4. **Utilities** (`utils/`)
   - Constants and configuration
   - Asset loading and management
   - Helper functions

### Game Loop Architecture

```
Initialize pygame and game systems
↓
Load assets (images, sounds, fonts)
↓
Create game state manager
↓
Main Game Loop:
  ├── Handle Events (input, window close)
  ├── Update Current State
  ├── Render Current State
  ├── Control Frame Rate (60 FPS)
  └── Check for State Transitions
```

## Components and Interfaces

### Bird Class

```python
class Bird(pygame.sprite.Sprite):
    def __init__(self, x, y):
        # Initialize sprite with image and rect
        # Set initial physics properties

    def flap(self):
        # Apply upward velocity when spacebar pressed

    def update(self):
        # Apply gravity and update position
        # Handle rotation based on velocity
        # Check screen boundaries

    def get_rect(self):
        # Return collision rectangle for pipe detection
```

**Key Properties:**

- Position (x, y coordinates)
- Velocity (vertical movement speed)
- Gravity constant
- Flap strength
- Rotation angle for visual feedback
- Animation frame for wing flapping

### Pipe Class

```python
class Pipe(pygame.sprite.Sprite):
    def __init__(self, x, gap_y, gap_size):
        # Create top and bottom pipe segments
        # Position with random gap placement

    def update(self):
        # Move pipes from right to left
        # Remove when off-screen

    def has_passed_bird(self, bird_x):
        # Check if bird has passed this pipe for scoring
```

**Key Properties:**

- Position and dimensions
- Movement speed (constant left movement)
- Gap position and size
- Passed flag for score tracking

### Game State Manager

```python
class GameStateManager:
    def __init__(self):
        # Initialize with start screen state

    def handle_event(self, event):
        # Delegate event handling to current state

    def update(self):
        # Update current state logic

    def render(self, screen):
        # Render current state visuals

    def change_state(self, new_state):
        # Transition between game states
```

### Collision Detection System

Using pygame's built-in sprite collision detection:

```python
# Bird-Pipe Collision
collided_pipes = pygame.sprite.spritecollide(bird, pipe_group, False)
if collided_pipes:
    # Trigger game over

# Bird-Ground/Ceiling Collision
if bird.rect.top <= 0 or bird.rect.bottom >= SCREEN_HEIGHT:
    # Trigger game over

# Score Detection (bird passing through pipes)
for pipe in pipe_group:
    if pipe.has_passed_bird(bird.rect.centerx) and not pipe.scored:
        score += 1
        pipe.scored = True
```

## Data Models

### Game Configuration

```python
# Constants (constants.py)
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
GRAVITY = 0.5
FLAP_STRENGTH = -8
PIPE_SPEED = 3
PIPE_GAP = 150
PIPE_SPAWN_INTERVAL = 1500  # milliseconds
```

### Game State Data

```python
class GameData:
    def __init__(self):
        self.score = 0
        self.high_score = 0
        self.is_playing = False
        self.game_over = False
        self.bird_position = (100, SCREEN_HEIGHT // 2)
```

### Asset Management

```python
class Assets:
    def __init__(self):
        self.bird_images = []  # Animation frames
        self.pipe_image = None
        self.background_image = None
        self.font = None
        self.sounds = {}  # flap, score, collision sounds

    def load_all(self):
        # Load and scale all game assets
```

## Error Handling

### Pygame Initialization

```python
try:
    pygame.init()
    pygame.mixer.init()
except pygame.error as e:
    print(f"Failed to initialize pygame: {e}")
    sys.exit(1)
```

### Asset Loading

```python
def load_image(path, scale=None):
    try:
        image = pygame.image.load(path)
        if scale:
            image = pygame.transform.scale(image, scale)
        return image
    except pygame.error:
        # Return colored rectangle as fallback
        return create_fallback_surface(scale or (50, 50))
```

### Game State Errors

- Graceful handling of missing assets with colored rectangles
- Fallback fonts if custom fonts fail to load
- Safe sprite group operations with error checking
- Clean exit on window close events

## Testing Strategy

### Unit Tests

1. **Bird Physics Tests**

   - Verify gravity application
   - Test flap velocity changes
   - Boundary collision detection

2. **Pipe Generation Tests**

   - Random gap positioning within bounds
   - Proper pipe spacing and timing
   - Score detection accuracy

3. **Collision Detection Tests**
   - Bird-pipe intersection accuracy
   - Boundary collision detection
   - False positive prevention

### Integration Tests

1. **Game State Transitions**

   - Start screen to playing state
   - Playing to game over transition
   - Game over to restart functionality

2. **Score System**
   - Score increment on pipe passage
   - High score persistence
   - Score display accuracy

### Performance Tests

1. **Frame Rate Consistency**

   - Maintain 60 FPS during gameplay
   - Memory usage stability
   - Sprite group efficiency

2. **Asset Loading**
   - Startup time optimization
   - Memory footprint validation

### Manual Testing Scenarios

1. **Gameplay Flow**

   - Complete game session from start to game over
   - Multiple restart cycles
   - Extended play sessions for stability

2. **Input Responsiveness**

   - Spacebar timing and bird response
   - Window close handling
   - State transition inputs

3. **Visual Quality**
   - Smooth animations and movement
   - Proper sprite positioning
   - UI element clarity and readability
