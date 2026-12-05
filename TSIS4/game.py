import random
from collections import deque
from uuid import uuid4
import pygame
from snake import Snake
from food import Food

WIDTH = 600
HEIGHT = 600
CELL = 20

CELLS = {
    (x, y)
    for x in range(0, WIDTH, CELL)
    for y in range(0, HEIGHT, CELL)
}

DIRECTIONS = (
    (CELL, 0),
    (-CELL, 0),
    (0, CELL),
    (0, -CELL)
)

POWER_TYPES = ("Speed", "Slow", "Shield")
POWER_COLORS = {"Speed": (255, 170, 45),"Slow": (70, 175, 255),"Shield": (110, 240, 210)}

POWER_LETTERS = {"Speed": "+","Slow": "-","Shield": "S"}

def neighbours(position):
    x, y = position
    for dx, dy in DIRECTIONS:
        yield x + dx, y + dy

def reachable(start, blocked):
    #возвращает клетки,до которых можно добраться от головы
    seen = {start}
    queue = deque([start])

    while queue:
        current = queue.popleft()
        for cell in neighbours(current):
            if cell in CELLS and cell not in blocked and cell not in seen:
                seen.add(cell)
                queue.append(cell)
    return seen


class Game:
    def __init__(self, username, best):
        self.username = username
        self.best = best
        self.run_id = str(uuid4())

        self.snake = Snake()
        self.food = Food(WIDTH, HEIGHT, self.snake.body)
        self.score = 0
        self.level = 1
        self.walls = set()
        self.finished = False
        self.reason = ""
        self.poison = None
        self.power_position = None
        self.power_kind = None
        self.active_power = None
        self.active_until = 0
        now = pygame.time.get_ticks()
        self.power_spawn = now + 3000
        self.power_expires = 0
        self.poison_spawn = now + 2000
        self.next_move = now + 125
        self.turned = False

    def occupied(self):
        cells = set(self.snake.body) | self.walls
        if self.food.position is not None:
            cells.add(self.food.position)
        if self.poison is not None:
            cells.add(self.poison)
        if self.power_position is not None:
            cells.add(self.power_position)
        return cells

    def free_position(self):
        available = list(CELLS - self.occupied())
        if available:
            return random.choice(available)
        return None

    def generate_food(self):
        blocked = set(self.snake.body) | self.walls
        if self.poison is not None:
            blocked.add(self.poison)
        if self.power_position is not None:
            blocked.add(self.power_position)

        #обычная еда имеет приоритет,если поле почти заполнено
        if not (CELLS - blocked):
            self.poison = None
            self.power_position = None
            self.power_kind = None
            blocked = set(self.snake.body) | self.walls

        self.food.generate(WIDTH, HEIGHT, blocked)
        if self.food.position is None:
            self.finished = True
            self.reason = "Board completed!"

    def generate_walls(self):
        self.walls.clear()
        if self.level < 3:
            return
        head = self.snake.body[0]
        body = set(self.snake.body[1:])
        area = reachable(head, body)

        #не ставим стены на предметы,возле головы,прямо перед ней.
        protected = self.occupied() | set(neighbours(head))
        x, y = head
        dx, dy = self.snake.direction
        for step in (1, 2, 3):
            protected.add((x + dx * step, y + dy * step))

        candidates = list(area - protected)
        random.shuffle(candidates)
        target = min(4 + 2 * (self.level - 3), 28)
        for cell in candidates:
            proposed = self.walls | {cell}
            remaining = reachable(head, body | proposed)
            #удаляется только клетка самого блока,все остальные доступные клетки должны быть достижимы
            if len(remaining) == len(area) - len(proposed):
                self.walls.add(cell)
            if len(self.walls) >= target:
                break

    def turn(self, direction):
        if self.turned:
            return
        old_direction = self.snake.direction
        self.snake.change_direction(*direction)
        if self.snake.direction != old_direction:
            self.turned = True

    def speed(self):
        base = 8 + (self.level - 1) * 2
        if self.active_power == "Speed":
            return base + 4
        if self.active_power == "Slow":
            return max(3, base // 2)
        return base

    def update_items(self, now):
        if self.active_power in ("Speed", "Slow") and now >= self.active_until:
            self.active_power = None
        if self.power_position is not None and now >= self.power_expires:
            self.power_position = None
            self.power_kind = None
            self.power_spawn = now + 3000
        if self.poison is None and now >= self.poison_spawn:
            self.poison = self.free_position()
            self.poison_spawn = now + 2000
        if self.power_position is None and now >= self.power_spawn:
            self.power_position = self.free_position()
            if self.power_position is not None:
                self.power_kind = random.choice(POWER_TYPES)
                self.power_expires = now + 8000
            self.power_spawn = now + 3000
        if self.food.expired():
            self.generate_food()

    def move(self, now):
        x, y = self.snake.body[0]
        dx, dy = self.snake.direction
        next_head = (x + dx, y + dy)

        eating = next_head == self.food.position
        #копия чтобы щит мог отменить столкновение
        old_body = self.snake.body.copy()
        self.snake.move(grow=eating)

        if next_head in self.walls:
            self.finished = True
            self.reason = "Obstacle collision"
            return "crash"
        if self.snake.check_collision(WIDTH, HEIGHT):
            if self.active_power == "Shield":
                self.snake.body = old_body
                self.active_power = None

                #даём время выбрать другое направление
                self.next_move = now + 650
                return "shield"

            self.finished = True
            self.reason = "Wall or self-collision"
            return "crash"
        if eating:
            self.score += self.food.weight
            new_level = self.score // 3 + 1
            if new_level != self.level:
                self.level = new_level
                self.generate_walls()
            self.generate_food()
            return "food"
        if next_head == self.poison:
            self.poison = None
            self.poison_spawn = now + 2500

            #оставляем голову,даже если длина была равна двум
            new_length = max(1, len(self.snake.body) - 2)
            del self.snake.body[new_length:]

            if new_length <= 1:
                self.finished = True
                self.reason = "Poison food"
            return "poison"
        if next_head == self.power_position:
            self.active_power = self.power_kind
            if self.active_power in ("Speed", "Slow"):
                self.active_until = now + 5000
            self.power_position = None
            self.power_kind = None
            self.power_spawn = now + 3000
            return "power"
        return None

    def update(self):
        now = pygame.time.get_ticks()
        self.update_items(now)
        if self.finished or now < self.next_move:
            return None
        self.turned = False
        self.next_move = now + max(1, round(1000 / self.speed()))
        return self.move(now)

    def draw(self, screen, font, settings):
        screen.fill((25, 35, 30))

        if settings["grid"]:
            for x in range(0, WIDTH, CELL):
                pygame.draw.line(screen, (38, 48, 42), (x, 0), (x, HEIGHT))

            for y in range(0, HEIGHT, CELL):
                pygame.draw.line(screen, (38, 48, 42), (0, y), (WIDTH, y))

        for x, y in self.walls:
            pygame.draw.rect(
                screen, (155, 145, 135),
                (x + 1, y + 1, 18, 18), border_radius=3
            )

        self.food.draw(screen)

        if self.poison is not None:
            x, y = self.poison
            pygame.draw.circle(screen, (145, 25, 45), (x + 10, y + 10), 9)
            pygame.draw.line(screen, "white", (x + 6, y + 6), (x + 14, y + 14), 2)
            pygame.draw.line(screen, "white", (x + 14, y + 6), (x + 6, y + 14), 2)

        if self.power_position is not None:
            x, y = self.power_position
            rect = pygame.Rect(x + 1, y + 1, 18, 18)
            pygame.draw.rect(screen, POWER_COLORS[self.power_kind], rect, border_radius=4)
            letter = font.render(POWER_LETTERS[self.power_kind], True, (15, 28, 25))
            screen.blit(letter, letter.get_rect(center=rect.center))

        self.snake.draw(screen, settings["snake_color"])

        if self.active_power == "Shield":
            x, y = self.snake.body[0]
            pygame.draw.circle(screen, (110, 240, 210), (x + 10, y + 10), 12, 2)

        effect = self.active_power or "None"

        if self.active_power in ("Speed", "Slow"):
            seconds = max(0, self.active_until - pygame.time.get_ticks()) / 1000
            effect = f"{effect} {seconds:.1f}s"

        #панель находится под игровым полем и не закрывает еду
        pygame.draw.rect(screen, (16, 24, 20), (0, HEIGHT, WIDTH, 76))

        line1 = f"Score: {self.score}     Level: {self.level}     Personal best: {self.best}"
        screen.blit(font.render(line1, True, "white"), (14, HEIGHT + 8))

        if self.food.position is not None:
            line2 = (
                f"Food: {self.food.weight} pts / {self.food.time_left():.1f}s"
                f"      Power: {effect}"
            )
            screen.blit(font.render(line2, True, (160, 225, 170)), (14, HEIGHT + 39))