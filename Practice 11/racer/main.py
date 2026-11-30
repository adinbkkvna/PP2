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
pygame.display.set_caption("Racer - Practice 11")
clock = pygame.time.Clock()

# Game variables
speed = 5
coin_speed = 5
score = 0
coin_count = 0

# Number of coin points needed to increase speed
N = 5
# Load road background
background = pygame.image.load(
    "images/street.jpg"
).convert()

background = pygame.transform.scale(
    background, (WIDTH, HEIGHT)
)
# Load crash sound if available
crash_sound = None

if pygame.mixer.get_init() and os.path.exists("images/crash.wav"):
    crash_sound = pygame.mixer.Sound("images/crash.wav")

# Create fonts
font = pygame.font.SysFont("Arial", 24, bold=True)
small_font = pygame.font.SysFont("Arial", 18)
big_font = pygame.font.SysFont("Arial", 45, bold=True)

# Create player and enemy
player = Player()
enemy = Enemy()

# Create sprite groups
enemies = pygame.sprite.Group(enemy)
coins = pygame.sprite.Group()

# Custom event for generating coins
ADD_COIN = pygame.USEREVENT + 1

# Generate coins at random time intervals
pygame.time.set_timer(
    ADD_COIN, random.randint(1000, 2000)
)
running = True
game_over = False

# Main game loop
while running:
    # Handle events
    for event in pygame.event.get():
        # Close the window
        if event.type == pygame.QUIT:
            running = False

        if not game_over:
            # Generate a new random coin
            if event.type == ADD_COIN:
                coins.add(Coin())

                # Set time for the next coin
                pygame.time.set_timer(
                    ADD_COIN,
                    random.randint(1000, 2000)
                )

    if not game_over:
        # Move player
        player.move()
        # Move enemy and update score
        if enemy.move(speed):
            score += 1
        # Move all coins
        for coin in coins:
            coin.move(coin_speed)
        # Check collision with coins
        collected = pygame.sprite.spritecollide(
            player, coins, True
        )
        # Add weight of each collected coin
        for coin in collected:
            coin_count += coin.weight
        # Increase enemy speed after every N coin points
        speed = 5 + coin_count // N
        # Check collision with enemy
        if pygame.sprite.spritecollideany(player, enemies):
            game_over = True
            # Play crash sound
            if crash_sound:
                crash_sound.play()

    # Draw background
    screen.blit(background, (0, 0))
    # Draw game objects
    coins.draw(screen)
    enemies.draw(screen)
    screen.blit(player.image, player.rect)
    # Create score text
    score_text = font.render(
        f"Score: {score}", True, (255, 255, 255)
    )

    # Create coin counter
    coin_text = font.render(
        f"Coins: {coin_count}", True, (255, 215, 0)
    )
    # Create enemy speed counter
    speed_text = small_font.render(
        f"Speed: {speed}", True, (255, 255, 255)
    )

    # Display score
    screen.blit(score_text, (10, 10))
    # Display coins in the top right corner
    screen.blit(
        coin_text,
        (WIDTH - coin_text.get_width() - 10, 10)
    )
    # Display current enemy speed
    screen.blit(speed_text, (10, 40))
    # Game Over screen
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
            message,
            message.get_rect(center=(200, 220))
        )
        screen.blit(
            final_score,
            final_score.get_rect(center=(200, 290))
        )
        screen.blit(
            final_coins,
            final_coins.get_rect(center=(200, 330))
        )
    # Update display
    pygame.display.flip()
    # Limit frame rate
    clock.tick(FPS)
# Close Pygame
pygame.quit()
