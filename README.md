# Flappy Kiro

A "Flappy Bird" clone built with `pygame`, featuring smooth gameplay, high score tracking, and comprehensive testing.

## Features

- **Classic Gameplay**: Navigate a bird through pipes by flapping to avoid collisions
- **Smooth Physics**: Realistic gravity and flapping mechanics at 60 FPS
- **High Score System**: Persistent high score tracking across game sessions
- **Multiple Game States**: Start screen, active gameplay, and game over screen
- **Visual Feedback**: Bird animation with rotation based on movement
- **Performance Monitoring**: Built-in FPS display and performance tracking
- **Robust Error Handling**: Graceful handling of missing assets and errors
- **Comprehensive Testing**: 77 tests with 100% success rate

## Requirements

- Python 3.6+
- pygame 2.6.1+

## Installation

1. Clone or download this repository
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## How to Run

Launch the game with:

```bash
python game.py
```

## Controls

- **SPACEBAR**: Flap wings / Start game / Restart after game over
- **ESC**: Quit game
- **F1**: Toggle performance display (shows FPS and frame time)

## How to Play

1. **Start Screen**: Press SPACEBAR to begin playing
2. **Gameplay**: Press SPACEBAR to make the bird flap and avoid pipes
3. **Scoring**: Earn points by successfully passing through pipe gaps
4. **Game Over**: View your final score and press SPACEBAR to restart

## Game Specifications

- **Resolution**: 800x600 pixels
- **Frame Rate**: 60 FPS
- **Physics**: Realistic gravity and flapping mechanics
- **Difficulty**: Randomly positioned pipe gaps for varied challenge

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
python -m pytest tests/

# Run specific test categories
python tests/run_tests.py
```

The project includes 77 tests covering:
- Bird physics and controls
- Pipe generation and movement
- Collision detection
- Game state management
- High score functionality

## Project Structure

```
flappy-bird-clone/
├── game.py              # Main game entry point
├── constants.py         # Game configuration
├── sprites/             # Bird and pipe classes
├── states/              # Game state management
├── assets/              # Game graphics
├── tests/               # Comprehensive test suite
└── requirements.txt     # Dependencies
```

## Development

This project demonstrates:
- Object-oriented game design with pygame
- State pattern for game flow management
- Comprehensive unit testing
- Performance optimization and monitoring
- Robust error handling and resource management
