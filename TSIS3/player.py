import pygame
from art import car_image

class Player(pygame.sprite.Sprite):
    def __init__(self, color="Mint"):
        super().__init__()
        self.image = car_image(color)
        self.rect = self.image.get_rect()
        self.rect.center = (200, 520)

    def move(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.rect.x -= 5
        if keys[pygame.K_RIGHT]:
            self.rect.x += 5
        if self.rect.left < 40:
            self.rect.left = 40
        if self.rect.right > 360:
            self.rect.right = 360