"""
Utility functions for Phantom Line game
"""
import os
import pygame
import random

def load_image(filename):
    """Load an image from the assets folder, or create a placeholder if not found"""
    path = os.path.join('assets', 'images', filename)
    try:
        image = pygame.image.load(path)
        return image
    except pygame.error:
        # Create a placeholder image
        size = (32, 32)
        image = pygame.Surface(size)
        
        if 'player' in filename:
            color = (0, 255, 0)  # Green for player
        elif 'scout_ghost' in filename:
            color = (0, 0, 255)  # Blue for scout ghost
        elif 'hunter_ghost' in filename:
            color = (255, 0, 0)  # Red for hunter ghost
        elif 'wall' in filename:
            color = (100, 100, 100)  # Gray for walls
        elif 'floor' in filename:
            color = (50, 50, 50)  # Dark gray for floor
        elif 'exit' in filename:
            color = (0, 255, 0)  # Green for exit
        elif 'sound_beacon' in filename:
            color = (255, 255, 0)  # Yellow for sound beacon
        else:
            color = (255, 255, 255)  # White for unknown
        
        image.fill(color)
        
        # Add a simple pattern to distinguish different placeholder images
        if 'player' in filename:
            pygame.draw.circle(image, (255, 255, 255), (16, 16), 8)
        elif 'ghost' in filename:
            pygame.draw.rect(image, (255, 255, 255), (8, 8, 16, 16))
        elif 'exit' in filename:
            pygame.draw.polygon(image, (255, 255, 255), [(16, 4), (28, 16), (16, 28), (4, 16)])
        elif 'sound_beacon' in filename:
            pygame.draw.circle(image, (255, 0, 0), (16, 16), 8, 2)
            pygame.draw.circle(image, (255, 0, 0), (16, 16), 12, 1)
        
        print(f"Created placeholder for missing image: {filename}")
        return image

def load_sound(filename):
    """Load a sound from the assets folder, or create a placeholder if not found"""
    path = os.path.join('assets', 'sounds', filename)
    try:
        sound = pygame.mixer.Sound(path)
        return sound
    except pygame.error:
        # Create a placeholder sound (silent)
        sound = pygame.mixer.Sound(buffer=bytearray(44100))  # 1 second of silence
        print(f"Created placeholder for missing sound: {filename}")
        return sound

def draw_text(surface, text, font, color, x, y, align="center"):
    """Draw text on a surface with alignment options"""
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    
    if align == "center":
        text_rect.center = (x, y)
    elif align == "left":
        text_rect.midleft = (x, y)
    elif align == "right":
        text_rect.midright = (x, y)
    
    surface.blit(text_surface, text_rect)
    return text_rect

def generate_maze(width, height):
    """Generate a random maze using a simple algorithm
    Returns a 2D grid where 1 represents walls and 0 represents open space"""
    # Initialize maze with all walls
    maze = [[1 for _ in range(width)] for _ in range(height)]
    
    # Define the recursive function to carve paths
    def carve_paths(x, y):
        # Mark current cell as open
        maze[y][x] = 0
        
        # Define possible directions: right, down, left, up
        directions = [(2, 0), (0, 2), (-2, 0), (0, -2)]
        random.shuffle(directions)
        
        # Try each direction
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            
            # Check if the new position is within bounds and not visited
            if (0 <= nx < width and 0 <= ny < height and maze[ny][nx] == 1):
                # Carve a path by making the wall between current and new position open
                maze[y + dy//2][x + dx//2] = 0
                carve_paths(nx, ny)
    
    # Start carving from a random position (must be odd coordinates)
    start_x = 1
    start_y = 1
    carve_paths(start_x, start_y)
    
    # Ensure the borders are walls
    for y in range(height):
        maze[y][0] = 1
        maze[y][width-1] = 1
    
    for x in range(width):
        maze[0][x] = 1
        maze[height-1][x] = 1
    
    # Add some random openings to make the maze less complex
    for _ in range((width * height) // 10):
        x = random.randint(1, width-2)
        y = random.randint(1, height-2)
        if maze[y][x] == 1 and not (x == 1 and y == 1) and not (x == width-2 and y == height-2):
            maze[y][x] = 0
    
    # Ensure start and end positions are open
    maze[1][1] = 0  # Start (top-left)
    maze[height-2][width-2] = 0  # End (bottom-right)
    
    return maze
