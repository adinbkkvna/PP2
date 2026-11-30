import pygame
import random
import os
from player import Player
from enemy import Enemy
from coin import Coin
# Initialize Pygame
pygame.init()
# Screen settings
WIDTH = 400
HEIGHT = 600
FPS = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer")
clock = pygame.time.Clock()
# Game variables
speed = 5
score = 0
coin_count = 0
# Load road background
background = pygame.image.load(
    "images/street.jpg"
).convert()

background = pygame.transform.scale(
    background, (WIDTH, HEIGHT)
)

# Create fonts
font = pygame.font.SysFont("Arial", 24, bold=True)
big_font = pygame.font.SysFont("Arial", 45, bold=True)
# Create player and enemy
player = Player()
enemy = Enemy()
# Create sprite groups
enemies = pygame.sprite.Group(enemy)
coins = pygame.sprite.Group()
# Custom event for increasing speed
INC_SPEED = pygame.USEREVENT + 1
pygame.time.set_timer(INC_SPEED, 3000)
# Custom event for creating coins
ADD_COIN = pygame.USEREVENT + 2
pygame.time.set_timer(
    ADD_COIN, random.randint(1000, 2000)
)
running = True
game_over = False
# Main game loop
while running:
    # Handle game events
    for event in pygame.event.get():
        # Close the window
        if event.type == pygame.QUIT:
            running = False
        if not game_over:
            # Increase game difficulty
            if event.type == INC_SPEED:
                speed += 1
            # Create a new coin
            if event.type == ADD_COIN:
                coins.add(Coin())
                # Set random time for the next coin
                pygame.time.set_timer(
                    ADD_COIN, random.randint(1000, 2000)
                )

    if not game_over:
        # Move player
        player.move()
        # Move enemy and update score
        if enemy.move(speed):
            score += 1
        # Move all coins
        for coin in coins:
            coin.move(speed)
        # Check collision between player and coins
        collected = pygame.sprite.spritecollide(
            player, coins, True
        )
        # Update collected coins counter
        coin_count += len(collected)
        # Check collision between player and enemy
        if pygame.sprite.spritecollideany(player, enemies):
            game_over = True
    # Draw background
    screen.blit(background, (0, 0))
    # Draw all game objects
    coins.draw(screen)
    enemies.draw(screen)
    screen.blit(player.image, player.rect)
    # Create score text
    score_text = font.render(
        f"Score: {score}", True, (255, 255, 255)
    )
    # Create coin counter text
    coin_text = font.render(
        f"Coins: {coin_count}", True, (255, 215, 0)
    )
    # Show score in the top left corner
    screen.blit(score_text, (10, 10))
    # Show coins in the top right corner
    screen.blit(
        coin_text,
        (WIDTH - coin_text.get_width() - 10, 10)
    )
    # Show Game Over screen
    if game_over:
        screen.fill((25, 25, 25))

        message = big_font.render(
            "GAME OVER", True, (255, 60, 60)
        )

        final_score = font.render(
            f"Score: {score}", True, (255, 255, 255)
        )

        final_coins = font.render(
            f"Coins: {coin_count}", True, (255, 215, 0)
        )

        screen.blit(
            message, message.get_rect(center=(200, 220))
        )

        screen.blit(
            final_score,
            final_score.get_rect(center=(200, 290))
        )

        screen.blit(
            final_coins,
            final_coins.get_rect(center=(200, 330))
        )

    # Update the display
    pygame.display.flip()
    # Limit frame rate
    clock.tick(FPS)
# Close Pygame
pygame.quit()
