import pygame
import random

class Food:
    def __init__(self, width, height, snake_body):
        # Generate starting food position
        self.position = self.generate(
            width, height, snake_body
        )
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
            return None
        # Select a random free position
        return random.choice(free_positions)

    def draw(self, screen):
        # Draw food if a free position exists
        if self.position is not None:
            x, y = self.position
            pygame.draw.circle(
                screen,
                (240, 60, 60),
                (x + 10, y + 10),
                9
            )
