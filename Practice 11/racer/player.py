import pygame

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # Load player car image
        self.image = pygame.image.load(
            "images/racer.jpg"
        ).convert_alpha()
        # Set car size
        self.image = pygame.transform.scale(
            self.image, (40, 80)
        )
        # Get car rectangle
        self.rect = self.image.get_rect()
        # Starting position
        self.rect.center = (200, 520)

    def move(self):
        # Check pressed keys
        keys = pygame.key.get_pressed()
        # Move left
        if keys[pygame.K_LEFT]:
            self.rect.x -= 5
        # Move right
        if keys[pygame.K_RIGHT]:
            self.rect.x += 5
        # Do not leave the road
        if self.rect.left < 40:
            self.rect.left = 40
        if self.rect.right > 360:
            self.rect.right = 360
