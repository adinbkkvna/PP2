import pygame
import random
class Food:
    def __init__(self, width, height, snake_body):
        # Food lifetime in milliseconds
        self.lifetime = 5000
        # Colors for different food weights
        self.colors = {
            1: (240, 60, 60),
            2: (240, 200, 30),
            3: (170, 80, 230)
        }
        # Generate the first food
        self.generate(width, height, snake_body)

    def generate(self, width, height, snake_body):
        # Create a list of free positions
        free_positions = []

        for x in range(0, width, 20):
            for y in range(0, height, 20):
                # Food cannot appear inside the snake
                if (x, y) not in snake_body:
                    free_positions.append((x, y))
        # Check if the board is full
        if not free_positions:
            self.position = None
            return
        # Generate random food position
        self.position = random.choice(free_positions)
        # Generate random food weight
        self.weight = random.randint(1, 3)
        # Select color based on weight
        self.color = self.colors[self.weight]
        # Save food creation time
        self.spawn_time = pygame.time.get_ticks()

    def expired(self):
        # Check if 5 seconds have passed
        current_time = pygame.time.get_ticks()

        return current_time - self.spawn_time >= self.lifetime

    def time_left(self):
        # Calculate remaining food lifetime
        elapsed = pygame.time.get_ticks() - self.spawn_time
        return max(0, (self.lifetime - elapsed) / 1000)

    def draw(self, screen):
        # Draw food if it exists
        if self.position is not None:
            x, y = self.position
            pygame.draw.circle(
                screen,
                self.color,
                (x + 10, y + 10),
                9
            )
