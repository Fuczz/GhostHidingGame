# Phantom Line

A stealth-based maze game where you navigate through a maze while avoiding ghosts that can only see you when they have a clear line of sight.

## Game Features

- 2D grid-based maze navigation
- Field-of-view (FOV) based ghost AI using raycasting
- Stealth mode that reduces visibility to ghosts
- Torchlight vision effect limiting player visibility
- Two types of ghosts with different behaviors:
  - Scout Ghosts: Fast movement, narrow field of view
  - Hunter Ghosts: Slow movement, wide field of view
- Sound distraction mechanic to lure ghosts away
- Minimap showing player and ghost positions
- Multiple game screens: start menu, gameplay, game over, and win screen

## Controls

- **Arrow Keys** or **WASD**: Move the player
- **Shift**: Activate stealth mode (slower movement, reduced visibility to ghosts)
- **D**: Drop a sound beacon to distract ghosts
- **Enter**: Start game / Restart after game over
- **Escape**: Return to menu / Quit game

## Requirements

- Python 3.x
- Pygame library

## Installation

1. Ensure you have Python installed
2. Install Pygame:
   ```
   pip install pygame
   ```
3. Run the game:
   ```
   python main.py
   ```

## Game Structure

The game is organized into several Python modules:

- **main.py**: Main game loop, rendering, and game state management
- **player.py**: Player movement, stealth mechanics, and collision detection
- **ghost.py**: Ghost AI, pathfinding, and player detection logic
- **utils.py**: Utility functions for loading assets, drawing text, and maze generation

## How to Play

1. Navigate through the maze using arrow keys or WASD
2. Use stealth mode (Shift) when ghosts are nearby to reduce their ability to see you
3. Drop sound beacons (D key) to distract ghosts and lure them away
4. Reach the exit to win the game
5. Avoid being caught by ghosts!

## Game Mechanics

- **Ghost Vision**: Ghosts can only see you if they have a clear line of sight
- **Stealth Mode**: Reduces your movement speed but makes you nearly invisible to ghosts unless they're very close
- **Sound Beacons**: Create distractions that lure ghosts to investigate
- **Ghost Memory**: Ghosts remember where they last saw you and will investigate that location
- **Torchlight**: Limited visibility forces you to navigate carefully

## Credits

Created with AWS Q CLI and Pygame.
