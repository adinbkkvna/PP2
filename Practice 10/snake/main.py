import pygame
from snake import Snake
from food import Food
# Initialize Pygame
pygame.init()
# Screen settings
WIDTH = 600
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")
clock = pygame.time.Clock()

# Colors
BACKGROUND = (25, 35, 30)
WHITE = (255, 255, 255)
GREEN = (140, 230, 110)
RED = (240, 60, 60)
# Create fonts
font = pygame.font.SysFont("Arial", 25, bold=True)
big_font = pygame.font.SysFont("Arial", 45, bold=True)
# Create game objects
snake = Snake()
food = Food(WIDTH, HEIGHT, snake.body)
# Game variables
score = 0
level = 1
speed = 8

running = True
game_over = False
won = False

# Main game loop
while running:
    # Allow only one direction change per movement
    direction_changed = False
    # Handle events
    for event in pygame.event.get():
        # Close the window
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            # Restart the game
            if event.key == pygame.K_r and game_over:
                snake = Snake()
                food = Food(WIDTH, HEIGHT, snake.body)

                score = 0
                level = 1
                speed = 8

                game_over = False
                won = False

            # Exit the game
            elif event.key == pygame.K_q:
                running = False
            # Control snake direction
            elif not game_over and not direction_changed:

                if event.key == pygame.K_UP:
                    snake.change_direction(0, -20)
                    direction_changed = True

                elif event.key == pygame.K_DOWN:
                    snake.change_direction(0, 20)
                    direction_changed = True

                elif event.key == pygame.K_LEFT:
                    snake.change_direction(-20, 0)
                    direction_changed = True

                elif event.key == pygame.K_RIGHT:
                    snake.change_direction(20, 0)
                    direction_changed = True

    if not game_over:
        # Calculate next head position
        x, y = snake.body[0]
        next_head = (
            x + snake.direction[0],
            y + snake.direction[1]
        )
        # Check if snake will eat food
        eating = next_head == food.position
        # Move snake and grow if eating
        snake.move(eating)
        # Check collisions
        if snake.check_collision(WIDTH, HEIGHT):
            game_over = True
        elif eating:
            # Increase score
            score += 1
            # Generate new food position
            food.position = food.generate(
                WIDTH, HEIGHT, snake.body
            )
            # Increase level after every 3 foods
            level = score // 3 + 1
            # Increase speed with each level
            speed = 8 + (level - 1) * 2
            # Check if the snake filled the board
            if food.position is None:
                won = True
                game_over = True

    # Draw background
    screen.fill(BACKGROUND)
    # Draw grid
    for x in range(0, WIDTH, 20):
        pygame.draw.line(
            screen, (35, 45, 40),
            (x, 0), (x, HEIGHT)
        )
    for y in range(0, HEIGHT, 20):
        pygame.draw.line(
            screen, (35, 45, 40),
            (0, y), (WIDTH, y)
        )
    # Draw snake and food
    snake.draw(screen)
    food.draw(screen)
    # Create score and level text
    score_text = font.render(
        f"Score: {score}", True, WHITE
    )
    level_text = font.render(
        f"Level: {level}", True, GREEN
    )
    # Show score in the top left corner
    screen.blit(score_text, (10, 10))
    # Show level in the top right corner
    screen.blit(
        level_text,
        (WIDTH - level_text.get_width() - 10, 10)
    )
    # Game Over screen
    if game_over:
        screen.fill(BACKGROUND)

        if won:
            message = big_font.render(
                "YOU WIN!", True, GREEN
            )
        else:
            message = big_font.render(
                "GAME OVER", True, RED
            )

        result = font.render(
            f"Score: {score} | Level: {level}",
            True, WHITE
        )

        restart = font.render(
            "Press R to restart", True, GREEN
        )

        quit_text = font.render(
            "Press Q to quit", True, WHITE
        )

        screen.blit(
            message,
            message.get_rect(center=(300, 220))
        )

        screen.blit(
            result,
            result.get_rect(center=(300, 290))
        )

        screen.blit(
            restart,
            restart.get_rect(center=(300, 350))
        )

        screen.blit(
            quit_text,
            quit_text.get_rect(center=(300, 390))
        )

    # Update display
    pygame.display.flip()
    # Control snake speed
    clock.tick(speed)
# Close Pygame
pygame.quit()
