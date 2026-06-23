"""
Ghost module for Phantom Line game
Implements different ghost types with FOV-based player detection
"""
import pygame
import math
import random

class Ghost:
    def __init__(self, grid_x, grid_y, tile_size, image):
        """Initialize the ghost"""
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.tile_size = tile_size
        self.image = image
        
        # Movement properties
        self.speed = 2.0  # Grid cells per second
        
        # Vision properties
        self.fov_angle = 90  # Field of view in degrees
        self.view_distance = 8  # How far the ghost can see in grid cells
        
        # State
        self.can_see_player = False
        self.last_seen_player_pos = None
        self.distance_to_player = float('inf')
        self.state = "patrol"  # patrol, chase, investigate
        
        # Patrol properties
        self.patrol_target = None
        self.patrol_wait_time = 0
        
        # Path finding
        self.path = []
    
    def update(self, maze, player, sound_beacons, dt):
        """Update ghost behavior"""
        # Calculate distance to player
        dx = player.grid_x - self.grid_x
        dy = player.grid_y - self.grid_y
        self.distance_to_player = math.sqrt(dx*dx + dy*dy)
        
        # Check if ghost can see player
        self.can_see_player = self.check_player_visibility(player, maze)
        
        # Update state based on player visibility and sound beacons
        self.update_state(player, sound_beacons)
        
        # Move based on current state
        if self.state == "chase":
            self.chase_player(player, maze, dt)
        elif self.state == "investigate":
            self.investigate_position(maze, dt)
        else:  # patrol
            self.patrol(maze, dt)
    
    def check_player_visibility(self, player, maze):
        """Check if the ghost can see the player using raycasting"""
        # If player is in stealth mode and not very close, can't see
        if player.stealth_mode and self.distance_to_player > player.visibility_radius:
            return False
        
        # Calculate angle to player
        dx = player.grid_x - self.grid_x
        dy = player.grid_y - self.grid_y
        angle_to_player = math.degrees(math.atan2(-dy, dx))
        
        # Normalize angle
        while angle_to_player < 0:
            angle_to_player += 360
        
        # Check if player is within FOV
        ghost_direction = 0  # Assuming ghost is facing right (0 degrees)
        angle_diff = abs((angle_to_player - ghost_direction + 180) % 360 - 180)
        if angle_diff > self.fov_angle / 2:
            return False
        
        # Check if player is within view distance
        if self.distance_to_player > self.view_distance:
            return False
        
        # Raycast to check for walls between ghost and player
        return self.raycast_to_player(player, maze)
    
    def raycast_to_player(self, player, maze):
        """Cast a ray from ghost to player to check for walls"""
        start_x, start_y = self.grid_x, self.grid_y
        end_x, end_y = player.grid_x, player.grid_y
        
        # Bresenham's line algorithm for raycasting
        dx = abs(end_x - start_x)
        dy = abs(end_y - start_y)
        sx = 1 if start_x < end_x else -1
        sy = 1 if start_y < end_y else -1
        err = dx - dy
        
        x, y = int(start_x), int(start_y)
        
        while x != int(end_x) or y != int(end_y):
            if x < 0 or y < 0 or x >= len(maze[0]) or y >= len(maze):
                return False
            
            # Skip the starting position
            if x != int(start_x) or y != int(start_y):
                if maze[y][x] == 1:  # Wall
                    return False
            
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy
        
        return True
    
    def update_state(self, player, sound_beacons):
        """Update ghost state based on player visibility and sound beacons"""
        # Check for sound beacons first (highest priority)
        closest_beacon = None
        closest_distance = float('inf')
        
        for beacon in sound_beacons:
            dx = beacon['x'] - self.grid_x
            dy = beacon['y'] - self.grid_y
            distance = math.sqrt(dx*dx + dy*dy)
            
            if distance < closest_distance:
                closest_distance = distance
                closest_beacon = beacon
        
        # If there's a close sound beacon, investigate it
        if closest_beacon and closest_distance < 10:
            self.state = "investigate"
            self.last_seen_player_pos = (closest_beacon['x'], closest_beacon['y'])
            return
        
        # If can see player, chase
        if self.can_see_player:
            self.state = "chase"
            self.last_seen_player_pos = (player.grid_x, player.grid_y)
        # If was chasing and lost sight, investigate last seen position
        elif self.state == "chase" and self.last_seen_player_pos:
            self.state = "investigate"
        # If finished investigating, go back to patrol
        elif self.state == "investigate":
            if self.last_seen_player_pos:
                dx = self.last_seen_player_pos[0] - self.grid_x
                dy = self.last_seen_player_pos[1] - self.grid_y
                if abs(dx) < 0.5 and abs(dy) < 0.5:
                    self.state = "patrol"
                    self.last_seen_player_pos = None
            else:
                self.state = "patrol"
    
    def chase_player(self, player, maze, dt):
        """Chase the player directly"""
        target_x = player.grid_x
        target_y = player.grid_y
        self.move_towards(target_x, target_y, maze, dt)
    
    def investigate_position(self, maze, dt):
        """Move towards the last position where the player was seen"""
        if self.last_seen_player_pos:
            target_x, target_y = self.last_seen_player_pos
            self.move_towards(target_x, target_y, maze, dt)
    
    def patrol(self, maze, dt):
        """Move randomly around the maze"""
        # If no patrol target or reached target, get a new one
        if (self.patrol_target is None or 
            (abs(self.grid_x - self.patrol_target[0]) < 0.5 and 
             abs(self.grid_y - self.patrol_target[1]) < 0.5)):
            
            if self.patrol_wait_time > 0:
                self.patrol_wait_time -= dt
                return
            
            # Find a new patrol target
            self.find_patrol_target(maze)
            self.patrol_wait_time = random.uniform(1, 3)
        
        # Move towards patrol target
        if self.patrol_target:
            self.move_towards(self.patrol_target[0], self.patrol_target[1], maze, dt)
    
    def find_patrol_target(self, maze):
        """Find a new patrol target"""
        # Try to find an empty cell within a certain range
        for _ in range(10):
            range_x = random.randint(-5, 5)
            range_y = random.randint(-5, 5)
            
            target_x = int(self.grid_x + range_x)
            target_y = int(self.grid_y + range_y)
            
            # Check if target is within maze bounds and is not a wall
            if (0 <= target_x < len(maze[0]) and 
                0 <= target_y < len(maze) and 
                maze[target_y][target_x] == 0):
                self.patrol_target = (target_x, target_y)
                return
        
        # If no suitable target found, just pick a random direction
        directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        dx, dy = random.choice(directions)
        self.patrol_target = (self.grid_x + dx * 3, self.grid_y + dy * 3)
    
    def move_towards(self, target_x, target_y, maze, dt):
        """Move towards a target position, avoiding walls"""
        # Calculate direction to target
        dx = target_x - self.grid_x
        dy = target_y - self.grid_y
        distance = math.sqrt(dx*dx + dy*dy)
        
        # Normalize direction
        if distance > 0:
            dx /= distance
            dy /= distance
        
        # Calculate new position
        speed = self.speed * dt
        new_x = self.grid_x + dx * speed
        new_y = self.grid_y + dy * speed
        
        # Try to move in x direction
        if self.can_move_to(new_x, self.grid_y, maze):
            self.grid_x = new_x
        
        # Try to move in y direction
        if self.can_move_to(self.grid_x, new_y, maze):
            self.grid_y = new_y
    
    def can_move_to(self, x, y, maze):
        """Check if the ghost can move to the given position"""
        # Get the grid cell that the ghost would occupy
        grid_x = int(x)
        grid_y = int(y)
        
        # Check if position is within maze bounds
        if grid_x < 0 or grid_x >= len(maze[0]) or grid_y < 0 or grid_y >= len(maze):
            return False
        
        # Check if position is a wall
        if maze[grid_y][grid_x] == 1:
            return False
        
        return True
    
    def draw(self, surface):
        """Draw the ghost on the screen"""
        screen_x = int(self.grid_x * self.tile_size)
        screen_y = int(self.grid_y * self.tile_size)
        surface.blit(self.image, (screen_x, screen_y))
        
        # Debug: draw FOV (uncomment for debugging)
        # self.draw_fov(surface)
    
    def draw_fov(self, surface):
        """Draw the ghost's field of view (for debugging)"""
        # Calculate FOV endpoints
        center_x = self.grid_x * self.tile_size + self.tile_size / 2
        center_y = self.grid_y * self.tile_size + self.tile_size / 2
        
        # Ghost is facing right (0 degrees)
        start_angle = -self.fov_angle / 2
        end_angle = self.fov_angle / 2
        
        # Draw FOV lines
        for angle in range(int(start_angle), int(end_angle) + 1, 10):
            rad = math.radians(angle)
            end_x = center_x + math.cos(rad) * self.view_distance * self.tile_size
            end_y = center_y - math.sin(rad) * self.view_distance * self.tile_size
            
            color = (255, 0, 0) if self.can_see_player else (100, 100, 100)
            pygame.draw.line(surface, color, (center_x, center_y), (end_x, end_y), 1)


class ScoutGhost(Ghost):
    """Fast ghost with narrow field of view"""
    def __init__(self, grid_x, grid_y, tile_size, image):
        super().__init__(grid_x, grid_y, tile_size, image)
        self.speed = 3.0  # Faster than base ghost
        self.fov_angle = 60  # Narrower field of view
        self.view_distance = 10  # Longer view distance


class HunterGhost(Ghost):
    """Slow ghost with wide field of view"""
    def __init__(self, grid_x, grid_y, tile_size, image):
        super().__init__(grid_x, grid_y, tile_size, image)
        self.speed = 1.5  # Slower than base ghost
        self.fov_angle = 120  # Wider field of view
        self.view_distance = 8  # Standard view distance
