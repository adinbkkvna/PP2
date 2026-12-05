import pygame
class Snake:
    def __init__(self):
        # Starting body positions
        self.body = [
            (300, 300),
            (280, 300),
            (260, 300)
        ]
        # Starting direction: right
        self.direction = (20, 0)

    def change_direction(self, dx, dy):
        # Prevent moving in the opposite direction
        if (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.direction = (dx, dy)

    def move(self, grow=False):
        # Get current head position
        x, y = self.body[0]
        # Calculate new head position
        new_head = (
            x + self.direction[0],
            y + self.direction[1]
        )
        # Add new head
        self.body.insert(0, new_head)
        # Remove tail if snake did not eat food
        if not grow:
            self.body.pop()

    def check_collision(self, width, height):
        # Get head coordinates
        x, y = self.body[0]
        # Check wall collision
        if x < 0 or x >= width:
            return True
        if y < 0 or y >= height:
            return True
        # Check collision with own body
        if self.body[0] in self.body[1:]:
            return True
        return False
    def draw(self, screen, color=(76, 175, 80)):
        for i, (x, y) in enumerate(self.body):
            if i == 0:
                #голова немного светлее
                segment_color = tuple(min(255, value + 45) for value in color)
            else:
                segment_color = color

            pygame.draw.rect(
                screen,
                segment_color,
                (x + 1, y + 1, 18, 18),
                border_radius=4
            )

            if i == 0:
                #контур помогает увидеть голову
                pygame.draw.rect(
                    screen,
                    (245, 245, 235),
                    (x + 1, y + 1, 18, 18),
                    width=1,
                    border_radius=4
                )
