"""
Player module for Phantom Line game
Handles player movement, stealth mode, and rendering
"""
import pygame
from pygame.locals import *
import math

class Player:
    def __init__(self, grid_x, grid_y, tile_size, image):
        """Initialize the player"""
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.tile_size = tile_size
        self.image = image
        
        # Movement properties
        self.normal_speed = 5.0  # Grid cells per second
        self.stealth_speed = 2.0  # Grid cells per second
        self.current_speed = self.normal_speed
        
        # Stealth properties
        self.stealth_mode = False
        self.visibility_radius = 1.0  # How close ghosts need to be to see player in stealth
        
        # Movement smoothing
        self.actual_x = grid_x
        self.actual_y = grid_y
        
        # Movement cooldown
        self.move_cooldown = 0
        self.move_cooldown_time = 0.1  # seconds
    
    def update(self, keys, maze, dt):
        """Update player position based on input"""
        # Toggle stealth mode
        if keys[K_LSHIFT] or keys[K_RSHIFT]:
            self.stealth_mode = True
            self.current_speed = self.stealth_speed
        else:
            self.stealth_mode = False
            self.current_speed = self.normal_speed
        
        # Movement cooldown
        if self.move_cooldown > 0:
            self.move_cooldown -= dt
            return
        
        # Get movement direction
        dx, dy = 0, 0
        if keys[K_UP] or keys[K_w]:
            dy = -1
        elif keys[K_DOWN] or keys[K_s]:
            dy = 1
        
        if keys[K_LEFT] or keys[K_a]:
            dx = -1
        elif keys[K_RIGHT] or keys[K_d]:
            dx = 1
        
        # Normalize diagonal movement
        if dx != 0 and dy != 0:
            dx *= 0.7071  # 1/sqrt(2)
            dy *= 0.7071
        
        # Calculate new position
        new_x = self.grid_x + dx * self.current_speed * dt
        new_y = self.grid_y + dy * self.current_speed * dt
        
        # Check collision with walls
        if self.can_move_to(new_x, self.grid_y, maze):
            self.grid_x = new_x
            self.actual_x = new_x
        
        if self.can_move_to(self.grid_x, new_y, maze):
            self.grid_y = new_y
            self.actual_y = new_y
        
        # Reset movement cooldown if moved
        if dx != 0 or dy != 0:
            self.move_cooldown = self.move_cooldown_time
    
    def can_move_to(self, x, y, maze):
        """Check if the player can move to the given position"""
        # Get the grid cells that the player would occupy
        grid_positions = [
            (int(x), int(y)),  # Top-left corner
            (int(x + 0.9), int(y)),  # Top-right corner
            (int(x), int(y + 0.9)),  # Bottom-left corner
            (int(x + 0.9), int(y + 0.9))  # Bottom-right corner
        ]
        
        # Check if any of these positions are walls
        for gx, gy in grid_positions:
            # Check if position is within maze bounds
            if gx < 0 or gx >= len(maze[0]) or gy < 0 or gy >= len(maze):
                return False
            
            # Check if position is a wall
            if maze[gy][gx] == 1:
                return False
        
        return True
    
    def draw(self, surface):
        """Draw the player on the screen"""
        # Calculate screen position
        screen_x = int(self.grid_x * self.tile_size)
        screen_y = int(self.grid_y * self.tile_size)
        
        # Draw player with transparency if in stealth mode
        if self.stealth_mode:
            # Create a copy of the image with transparency
            transparent_image = self.image.copy()
            transparent_image.set_alpha(128)  # 50% transparency
            surface.blit(transparent_image, (screen_x, screen_y))
        else:
            surface.blit(self.image, (screen_x, screen_y))
