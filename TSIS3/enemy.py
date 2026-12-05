import random
import pygame
from art import car_image
class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        #готовая картинка размером 40×80
        self.image = car_image("Coral")
        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(60, 340), -40)

    def move(self, speed):
        self.rect.y += speed
        if self.rect.top > 600:
            self.rect.bottom = 0
            self.rect.centerx = random.randint(60, 340)
            return True
        return False