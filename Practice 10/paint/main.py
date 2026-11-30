import pygame
import math
# Initialize Pygame
pygame.init()
# Window settings
WIDTH = 800
HEIGHT = 600
TOOLBAR = 100

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint")

clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (230, 50, 50)
GREEN = (50, 180, 80)
BLUE = (50, 120, 230)
YELLOW = (255, 220, 0)
PURPLE = (150, 50, 200)
PINK = (255, 120, 180)
DARK = (35, 38, 43)
GRAY = (65, 70, 75)

# Create drawing canvas
canvas = pygame.Surface((WIDTH, HEIGHT))
canvas.fill(WHITE)
# Default drawing settings
color = BLACK
tool = "Brush"
brush_size = 5
drawing = False

start_pos = (0, 0)
last_pos = (0, 0)

# Create font
font = pygame.font.SysFont("Arial", 20)
# Available tools
tools = ["Brush", "Rect", "Circle", "Eraser", "Clear"]
# Available colors
colors = [
    BLACK, RED, GREEN, BLUE,
    YELLOW, PURPLE, PINK
]

# Create tool buttons
tool_buttons = []

for i in range(len(tools)):
    rect = pygame.Rect(10 + i * 155, 10, 145, 35)
    tool_buttons.append(rect)

# Create color buttons
color_buttons = []

for i in range(len(colors)):
    rect = pygame.Rect(10 + i * 42, 60, 32, 30)
    color_buttons.append(rect)

# Function for drawing shapes
def draw_shape(surface, mode, start, end, draw_color):

    x1, y1 = start
    x2, y2 = end
    # Draw rectangle
    if mode == "Rect":
        x = min(x1, x2)
        y = min(y1, y2)

        width = abs(x2 - x1)
        height = abs(y2 - y1)

        pygame.draw.rect(
            surface,
            draw_color,
            (x, y, width, height),
            3
        )
    # Draw circle
    elif mode == "Circle":
        radius = int(
            math.sqrt(
                (x2 - x1) ** 2 +
                (y2 - y1) ** 2
            )
        )

        pygame.draw.circle(
            surface,
            draw_color,
            start,
            radius,
            3
        )


running = True
# Main game loop
while running:

    for event in pygame.event.get():
        # Close the window
        if event.type == pygame.QUIT:
            running = False
        # Keyboard controls
        if event.type == pygame.KEYDOWN:
            # Exit the program
            if event.key == pygame.K_ESCAPE:
                running = False
            # Select tools
            elif event.key == pygame.K_p:
                tool = "Brush"

            elif event.key == pygame.K_r:
                tool = "Rect"

            elif event.key == pygame.K_c:
                tool = "Circle"

            elif event.key == pygame.K_e:
                tool = "Eraser"

            # Clear the canvas
            elif event.key == pygame.K_SPACE:
                canvas.fill(WHITE)
        # Mouse button pressed
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                pos = event.pos

                # Check toolbar buttons
                if pos[1] < TOOLBAR:

                    for i in range(len(tool_buttons)):

                        if tool_buttons[i].collidepoint(pos):

                            if tools[i] == "Clear":
                                canvas.fill(WHITE)
                            else:
                                tool = tools[i]

                    # Select drawing color
                    for i in range(len(color_buttons)):

                        if color_buttons[i].collidepoint(pos):
                            color = colors[i]

                # Start drawing on the canvas
                else:
                    drawing = True
                    start_pos = pos
                    last_pos = pos

                    # Draw a single brush point
                    if tool == "Brush":
                        pygame.draw.circle(
                            canvas, color, pos, brush_size
                        )

                    # Erase a single point
                    elif tool == "Eraser":
                        pygame.draw.circle(
                            canvas, WHITE, pos, 15
                        )

        # Mouse movement
        if event.type == pygame.MOUSEMOTION:
            if drawing:
                pos = event.pos
                # Keep drawing below the toolbar
                if pos[1] >= TOOLBAR:
                    # Draw a smooth brush line
                    if tool == "Brush":
                        pygame.draw.line(
                            canvas,
                            color,
                            last_pos,
                            pos,
                            brush_size * 2
                        )
                        pygame.draw.circle(
                            canvas,
                            color,
                            pos,
                            brush_size
                        )
                    # Erase using white color
                    elif tool == "Eraser":
                        pygame.draw.line(
                            canvas,
                            WHITE,
                            last_pos,
                            pos,
                            30
                        )

                        pygame.draw.circle(
                            canvas, WHITE, pos, 15
                        )
                    last_pos = pos
        # Mouse button released
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and drawing:
                # Finish drawing a shape
                if tool == "Rect" or tool == "Circle":
                    end_pos = (
                        event.pos[0],
                        max(TOOLBAR, event.pos[1])
                    )
                    draw_shape(
                        canvas,
                        tool,
                        start_pos,
                        end_pos,
                        color
                    )
                drawing = False

    # Display saved drawings
    screen.blit(canvas, (0, 0))
    # Preview rectangle or circle
    if drawing and (tool == "Rect" or tool == "Circle"):

        mouse_pos = pygame.mouse.get_pos()

        end_pos = (
            mouse_pos[0],
            max(TOOLBAR, mouse_pos[1])
        )

        draw_shape(
            screen,
            tool,
            start_pos,
            end_pos,
            color
        )

    # Draw toolbar background
    pygame.draw.rect(
        screen, DARK, (0, 0, WIDTH, TOOLBAR)
    )
    # Draw tool buttons
    for i in range(len(tools)):

        if tools[i] == tool:
            button_color = BLUE
        else:
            button_color = GRAY

        pygame.draw.rect(
            screen,
            button_color,
            tool_buttons[i],
            border_radius=6
        )

        text = font.render(tools[i], True, WHITE)

        screen.blit(
            text,
            text.get_rect(center=tool_buttons[i].center)
        )
    # Draw color buttons
    for i in range(len(colors)):

        pygame.draw.rect(
            screen,
            colors[i],
            color_buttons[i],
            border_radius=4
        )
        # Highlight selected color
        if colors[i] == color:
            pygame.draw.rect(
                screen,
                WHITE,
                color_buttons[i],
                2,
                border_radius=4
            )
    # Show selected tool
    tool_text = font.render(
        f"Tool: {tool}", True, WHITE
    )

    screen.blit(tool_text, (340, 65))
    # Show current color
    pygame.draw.rect(
        screen, color, (500, 60, 35, 30)
    )
    # Update display
    pygame.display.flip()
    # Limit frame rate
    clock.tick(60)
# Close Pygame
pygame.quit()
