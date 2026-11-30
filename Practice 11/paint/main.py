import pygame
import math
# Initialize Pygame
pygame.init()
# Window settings
WIDTH = 1000
HEIGHT = 700
TOOLBAR = 100

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint - Practice 11")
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

# Limit drawing to the canvas area
canvas.set_clip(
    pygame.Rect(0, TOOLBAR, WIDTH, HEIGHT - TOOLBAR)
)

# Default drawing settings
color = BLACK
tool = "Brush"
brush_size = 5
drawing = False

start_pos = (0, 0)
last_pos = (0, 0)

# Create font
font = pygame.font.SysFont("Arial", 16)

# Available tools
tools = [
    "Brush",
    "Rect",
    "Circle",
    "Square",
    "Right Triangle",
    "Equilateral",
    "Rhombus",
    "Eraser",
    "Clear"
]
# Geometric shape tools
shapes = [
    "Rect",
    "Circle",
    "Square",
    "Right Triangle",
    "Equilateral",
    "Rhombus"
]
# Available colors
colors = [
    BLACK, RED, GREEN, BLUE,
    YELLOW, PURPLE, PINK
]
# Create tool buttons
tool_buttons = []

for i in range(len(tools)):
    rect = pygame.Rect(
        10 + i * 110, 10, 105, 35
    )
    tool_buttons.append(rect)

# Create color buttons
color_buttons = []

for i in range(len(colors)):
    rect = pygame.Rect(
        10 + i * 42, 60, 32, 30
    )
    color_buttons.append(rect)

# Function for drawing geometric shapes
def draw_shape(surface, mode, start, end, draw_color):

    x1, y1 = start
    x2, y2 = end
    # Calculate width and height
    width = abs(x2 - x1)
    height = abs(y2 - y1)
    # Draw rectangle
    if mode == "Rect":

        pygame.draw.rect(
            surface,
            draw_color,
            (min(x1, x2), min(y1, y2), width, height),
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
            surface, draw_color, start, radius, 3
        )
    # Draw square
    elif mode == "Square":
        # All sides must have equal length
        side = min(width, height)
        x = x1
        y = y1
        # Support drawing in different directions
        if x2 < x1:
            x = x1 - side
        if y2 < y1:
            y = y1 - side
        pygame.draw.rect(
            surface,
            draw_color,
            (x, y, side, side),
            3
        )
    # Draw right triangle
    elif mode == "Right Triangle":
        # Create three triangle vertices
        points = [
            (x1, y1),
            (x1, y2),
            (x2, y2)
        ]
        pygame.draw.polygon(
            surface, draw_color, points, 3
        )
    # Draw equilateral triangle
    elif mode == "Equilateral":
        # Calculate equal side length
        side = width
        # Calculate triangle height
        triangle_height = int(
            side * math.sqrt(3) / 2
        )
        left = min(x1, x2)
        right = max(x1, x2)
        # Create three triangle vertices
        points = [
            ((left + right) // 2, y1),
            (left, y1 + triangle_height),
            (right, y1 + triangle_height)
        ]

        pygame.draw.polygon(
            surface, draw_color, points, 3
        )
    # Draw rhombus
    elif mode == "Rhombus":
        # Calculate center coordinates
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2
        # Create four rhombus vertices
        points = [
            (center_x, min(y1, y2)),
            (max(x1, x2), center_y),
            (center_x, max(y1, y2)),
            (min(x1, x2), center_y)
        ]

        pygame.draw.polygon(
            surface, draw_color, points, 3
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
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_p:
                tool = "Brush"
            elif event.key == pygame.K_r:
                tool = "Rect"
            elif event.key == pygame.K_c:
                tool = "Circle"
            elif event.key == pygame.K_s:
                tool = "Square"
            elif event.key == pygame.K_t:
               tool = "Right Triangle"
            elif event.key == pygame.K_a:
                tool = "Equilateral"
            elif event.key == pygame.K_d:
                tool = "Rhombus"
            elif event.key == pygame.K_e:
                tool = "Eraser"
            elif event.key == pygame.K_SPACE:
                canvas.fill(WHITE)
        # Mouse button pressed
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:
                pos = event.pos
                # Check toolbar buttons
                if pos[1] < TOOLBAR:

                    # Select drawing tool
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
                else:
                    # Start drawing
                    drawing = True
                    start_pos = pos
                    last_pos = pos
                    # Draw brush point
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

                # Draw only below the toolbar
                if pos[1] >= TOOLBAR:

                    # Draw brush line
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
                # Save geometric shape on canvas
                if tool in shapes:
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
    # Preview geometric shape
    if drawing and tool in shapes:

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
        text = font.render(
            tools[i], True, WHITE
        )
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
    # Display selected tool
    tool_text = font.render(
        f"Tool: {tool}", True, WHITE
    )
    screen.blit(tool_text, (340, 65))
    # Display selected color
    pygame.draw.rect(
        screen, color, (550, 60, 35, 30)
    )
    # Update display
    pygame.display.flip()
    # Limit frame rate
    clock.tick(60)
# Close Pygame
pygame.quit()