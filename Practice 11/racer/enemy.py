import pygame
import random

class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # Load enemy car image
        self.image = pygame.image.load(
            "images/enemy.jpg"
        ).convert_alpha()
        # Set enemy car size
        self.image = pygame.transform.scale(
            self.image, (40, 80)
        )
        # Get enemy rectangle
        self.rect = self.image.get_rect()
        # Random starting position
        self.rect.center = (random.randint(60, 340), -40)
    def move(self, speed):
        # Move enemy down
        self.rect.y += speed
        # Check if enemy leaves the screen
        if self.rect.top > 600:
            # Return enemy to the top
            self.rect.bottom = 0
            # Generate random horizontal position
            self.rect.centerx = random.randint(60, 340)
            # Player successfully avoided an enemy
            return True
        return False
