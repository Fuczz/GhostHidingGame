#!/usr/bin/env python3
"""
Phantom Line - A stealth maze game with ghost enemies
Main game file that initializes the game and manages the game loop
"""
import os
import sys
import pygame
from pygame.locals import *

from player import Player
from ghost import ScoutGhost, HunterGhost
from utils import load_image, load_sound, draw_text, generate_maze

# Initialize pygame
pygame.init()
pygame.mixer.init()

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TILE_SIZE = 32
GRID_WIDTH = 25
GRID_HEIGHT = 19
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAY = (100, 100, 100)

# Game states
MENU = 0
PLAYING = 1
GAME_OVER = 2
WIN = 3

class Game:
    def __init__(self):
        """Initialize the game window and set up game variables"""
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Phantom Line")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        
        # Load assets
        self.load_assets()
        
        # Game state
        self.state = MENU
        self.running = True
        
    def load_assets(self):
        """Load all game assets (images and sounds)"""
        # Load images
        self.images = {
            'player': load_image('player.png'),
            'scout_ghost': load_image('scout_ghost.png'),
            'hunter_ghost': load_image('hunter_ghost.png'),
            'wall': load_image('wall.png'),
            'floor': load_image('floor.png'),
            'exit': load_image('exit.png'),
            'sound_beacon': load_image('sound_beacon.png'),
        }
        
        # Load sounds
        self.sounds = {
            'footstep': load_sound('footstep.wav'),
            'ghost_alert': load_sound('ghost_alert.wav'),
            'sound_beacon': load_sound('sound_beacon.wav'),
            'game_over': load_sound('game_over.wav'),
            'win': load_sound('win.wav'),
        }
        
    def new_game(self):
        """Set up a new game"""
        # Generate maze (1 = wall, 0 = floor)
        self.maze = generate_maze(GRID_WIDTH, GRID_HEIGHT)
        
        # Set player start position (top-left corner)
        self.maze[1][1] = 0  # Ensure start position is floor
        self.player = Player(1, 1, TILE_SIZE, self.images['player'])
        
        # Set exit position (bottom-right corner)
        self.exit_pos = (GRID_WIDTH - 2, GRID_HEIGHT - 2)
        self.maze[self.exit_pos[1]][self.exit_pos[0]] = 0  # Ensure exit position is floor
        
        # Create ghosts
        self.ghosts = []
        
        # Add scout ghosts
        for _ in range(3):
            x, y = self.find_empty_position()
            self.ghosts.append(ScoutGhost(x, y, TILE_SIZE, self.images['scout_ghost']))
        
        # Add hunter ghosts
        for _ in range(2):
            x, y = self.find_empty_position()
            self.ghosts.append(HunterGhost(x, y, TILE_SIZE, self.images['hunter_ghost']))
        
        # Sound beacons
        self.sound_beacons = []
        
        # Game time
        self.game_time = 0
        
    def find_empty_position(self):
        """Find an empty position in the maze for placing entities"""
        import random
        while True:
            x = random.randint(2, GRID_WIDTH - 3)
            y = random.randint(2, GRID_HEIGHT - 3)
            # Check if position is empty and not too close to player
            if (self.maze[y][x] == 0 and 
                abs(x - self.player.grid_x) > 5 and 
                abs(y - self.player.grid_y) > 5):
                return x, y
    
    def run(self):
        """Main game loop"""
        while self.running:
            if self.state == MENU:
                self.show_menu()
            elif self.state == PLAYING:
                self.play()
            elif self.state == GAME_OVER:
                self.show_game_over()
            elif self.state == WIN:
                self.show_win_screen()
            
            pygame.display.flip()
            self.clock.tick(FPS)
            
    def show_menu(self):
        """Display the start menu"""
        self.screen.fill(BLACK)
        draw_text(self.screen, "PHANTOM LINE", self.font, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3)
        draw_text(self.screen, "Press ENTER to start", self.font, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        draw_text(self.screen, "Arrow keys to move, SHIFT for stealth, D for sound distraction", 
                 pygame.font.Font(None, 24), WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3)
        
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            elif event.type == KEYDOWN:
                if event.key == K_RETURN:
                    self.new_game()
                    self.state = PLAYING
                elif event.key == K_ESCAPE:
                    self.running = False
    
    def play(self):
        """Main gameplay function"""
        # Process events
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    self.state = MENU
                elif event.key == K_d:
                    # Drop sound beacon
                    self.sound_beacons.append({
                        'x': self.player.grid_x,
                        'y': self.player.grid_y,
                        'time': 5.0  # Duration in seconds
                    })
                    self.sounds['sound_beacon'].play()
        
        # Update game time
        dt = self.clock.get_time() / 1000.0  # Convert to seconds
        self.game_time += dt
        
        # Update player
        keys = pygame.key.get_pressed()
        self.player.update(keys, self.maze, dt)
        
        # Check if player reached exit
        if (self.player.grid_x, self.player.grid_y) == self.exit_pos:
            self.sounds['win'].play()
            self.state = WIN
            return
        
        # Update sound beacons
        for beacon in self.sound_beacons[:]:
            beacon['time'] -= dt
            if beacon['time'] <= 0:
                self.sound_beacons.remove(beacon)
        
        # Update ghosts
        player_caught = False
        for ghost in self.ghosts:
            ghost.update(self.maze, self.player, self.sound_beacons, dt)
            
            # Check if ghost caught player
            if ghost.can_see_player and ghost.distance_to_player < 1.0:
                player_caught = True
        
        if player_caught:
            self.sounds['game_over'].play()
            self.state = GAME_OVER
            return
        
        # Draw everything
        self.draw()
    
    def draw(self):
        """Draw the game screen"""
        self.screen.fill(BLACK)
        
        # Create a surface for the torch effect
        torch_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        torch_surface.fill(BLACK)
        
        # Draw the maze
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                if self.maze[y][x] == 1:  # Wall
                    self.screen.blit(self.images['wall'], rect)
                else:  # Floor
                    self.screen.blit(self.images['floor'], rect)
                    # Draw exit
                    if (x, y) == self.exit_pos:
                        self.screen.blit(self.images['exit'], rect)
        
        # Draw sound beacons
        for beacon in self.sound_beacons:
            rect = pygame.Rect(beacon['x'] * TILE_SIZE, beacon['y'] * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            self.screen.blit(self.images['sound_beacon'], rect)
        
        # Draw ghosts
        for ghost in self.ghosts:
            ghost.draw(self.screen)
        
        # Draw player
        self.player.draw(self.screen)
        
        # Create torch effect (circular light around player)
        torch_radius = 150
        pygame.draw.circle(torch_surface, (0, 0, 0, 0), 
                          (int(self.player.grid_x * TILE_SIZE + TILE_SIZE/2), 
                           int(self.player.grid_y * TILE_SIZE + TILE_SIZE/2)), 
                          torch_radius, 0)
        
        # Apply the torch effect with transparency
        torch_surface.set_colorkey((0, 0, 0))
        self.screen.blit(torch_surface, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
        
        # Draw minimap
        self.draw_minimap()
        
        # Draw UI
        stealth_text = "STEALTH MODE" if self.player.stealth_mode else ""
        draw_text(self.screen, stealth_text, pygame.font.Font(None, 24), GREEN, 100, 20)
    
    def draw_minimap(self):
        """Draw a minimap in the corner"""
        minimap_size = 150
        minimap_rect = pygame.Rect(SCREEN_WIDTH - minimap_size - 10, 10, minimap_size, minimap_size)
        minimap_surface = pygame.Surface((minimap_size, minimap_size))
        minimap_surface.fill(BLACK)
        minimap_surface.set_alpha(180)  # Semi-transparent
        
        # Calculate scaling factors
        scale_x = minimap_size / (GRID_WIDTH * TILE_SIZE)
        scale_y = minimap_size / (GRID_HEIGHT * TILE_SIZE)
        
        # Draw walls
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.maze[y][x] == 1:
                    mini_rect = pygame.Rect(
                        x * TILE_SIZE * scale_x,
                        y * TILE_SIZE * scale_y,
                        TILE_SIZE * scale_x,
                        TILE_SIZE * scale_y
                    )
                    pygame.draw.rect(minimap_surface, GRAY, mini_rect)
        
        # Draw exit
        exit_rect = pygame.Rect(
            self.exit_pos[0] * TILE_SIZE * scale_x,
            self.exit_pos[1] * TILE_SIZE * scale_y,
            TILE_SIZE * scale_x,
            TILE_SIZE * scale_y
        )
        pygame.draw.rect(minimap_surface, GREEN, exit_rect)
        
        # Draw ghosts
        for ghost in self.ghosts:
            ghost_x = ghost.grid_x * TILE_SIZE * scale_x
            ghost_y = ghost.grid_y * TILE_SIZE * scale_y
            ghost_size = TILE_SIZE * scale_x
            
            if isinstance(ghost, ScoutGhost):
                color = BLUE
            else:
                color = RED
                
            pygame.draw.rect(minimap_surface, color, 
                            (ghost_x, ghost_y, ghost_size, ghost_size))
        
        # Draw player
        player_x = self.player.grid_x * TILE_SIZE * scale_x
        player_y = self.player.grid_y * TILE_SIZE * scale_y
        player_size = TILE_SIZE * scale_x
        pygame.draw.rect(minimap_surface, WHITE, 
                        (player_x, player_y, player_size, player_size))
        
        # Draw minimap border
        self.screen.blit(minimap_surface, minimap_rect)
        pygame.draw.rect(self.screen, WHITE, minimap_rect, 1)
    
    def show_game_over(self):
        """Display game over screen"""
        self.screen.fill(BLACK)
        draw_text(self.screen, "GAME OVER", self.font, RED, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3)
        draw_text(self.screen, "You were caught by a ghost!", self.font, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        draw_text(self.screen, "Press ENTER to play again or ESC to quit", 
                 pygame.font.Font(None, 24), WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3)
        
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            elif event.type == KEYDOWN:
                if event.key == K_RETURN:
                    self.new_game()
                    self.state = PLAYING
                elif event.key == K_ESCAPE:
                    self.state = MENU
    
    def show_win_screen(self):
        """Display win screen"""
        self.screen.fill(BLACK)
        draw_text(self.screen, "YOU WIN!", self.font, GREEN, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3)
        draw_text(self.screen, f"You escaped in {int(self.game_time)} seconds!", 
                 self.font, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        draw_text(self.screen, "Press ENTER to play again or ESC to quit", 
                 pygame.font.Font(None, 24), WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3)
        
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            elif event.type == KEYDOWN:
                if event.key == K_RETURN:
                    self.new_game()
                    self.state = PLAYING
                elif event.key == K_ESCAPE:
                    self.state = MENU

if __name__ == "__main__":
    game = Game()
    game.run()
    pygame.quit()
    sys.exit()
