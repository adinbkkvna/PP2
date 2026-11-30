import pygame
import random
class Coin(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # Create a transparent surface for the coin
        self.image = pygame.Surface(
            (30, 30), pygame.SRCALPHA
        )
        # Draw a golden coin
        pygame.draw.circle(
            self.image, (255, 215, 0), (15, 15), 14
        )
        # Draw coin border
        pygame.draw.circle(
            self.image, (200, 140, 0), (15, 15), 11, 2
        )
        # Draw dollar symbol
        font = pygame.font.SysFont("Arial", 20, bold=True)
        text = font.render("$", True, (150, 100, 0))

        self.image.blit(
            text, text.get_rect(center=(15, 15))
        )
        # Get coin rectangle
        self.rect = self.image.get_rect()
        # Random position at the top
        self.rect.center = (random.randint(55, 345), -15)

    def move(self, speed):
        # Move coin down the road
        self.rect.y += speed
        # Remove coin if it leaves the screen
        if self.rect.top > 600:
            self.kill()
