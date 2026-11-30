import pygame
import random

class Coin(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # Generate random coin weight
        self.weight = random.randint(1, 3)
        # Select color depending on coin weight
        if self.weight == 1:
            color = (205, 127, 50)  # Bronze
        elif self.weight == 2:
            color = (192, 192, 192)  # Silver
        else:
            color = (255, 215, 0)  # Gold

        # Create transparent surface
        self.image = pygame.Surface(
            (30, 30), pygame.SRCALPHA
        )
        # Draw coin
        pygame.draw.circle(
            self.image, color, (15, 15), 14
        )
        # Draw coin border
        pygame.draw.circle(
            self.image, (100, 80, 40), (15, 15), 13, 2
        )
        # Display coin weight
        font = pygame.font.SysFont("Arial", 20, bold=True)

        text = font.render(
            str(self.weight), True, (50, 50, 50)
        )

        self.image.blit(
            text, text.get_rect(center=(15, 15))
        )

        # Get coin rectangle
        self.rect = self.image.get_rect()
        # Generate random starting position
        self.rect.center = (
            random.randint(55, 345), -15
        )

    def move(self, speed):
        # Move coin down
        self.rect.y += speed
        # Remove coin outside the screen
        if self.rect.top > 600:
            self.kill()
