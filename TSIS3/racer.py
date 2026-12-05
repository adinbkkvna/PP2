import math
import random
import pygame
from coin import Coin
from enemy import Enemy
from player import Player

FINISH = 1500
LANES = (80, 160, 240, 320)
ADD_COIN = pygame.USEREVENT + 1

POWERS = ("Nitro", "Shield", "Repair")
POWER_COLORS = {
    "Nitro": "#67caff",
    "Shield": "#ce9dff",
    "Repair": "#8af2aa"
}

class RoadItem(pygame.sprite.Sprite):
    def __init__(self, kind, lane, font):
        super().__init__()
        self.kind = kind
        self.origin = LANES[lane]
        self.age = 0

        if kind in POWERS:
            size = (34, 34)
        else:
            size = (48, 22)
        self.image = pygame.Surface(size, pygame.SRCALPHA)
        shape = self.image.get_rect()

        if kind in POWERS:
            pygame.draw.circle(
                self.image, POWER_COLORS[kind], shape.center, 16
            )
            letter = font.render(kind[0], True, "#142129")
            self.image.blit(letter, letter.get_rect(center=shape.center))
        elif kind == "Oil":
            pygame.draw.ellipse(self.image, "#141923", shape)
            pygame.draw.ellipse(self.image, "#827bb4", (8, 4, 20, 5))
        else:
            pygame.draw.rect(
                self.image, "#ffad63", shape, border_radius=4
            )
            for x in (5, 20, 35):
                pygame.draw.line(
                    self.image, "#523625",
                    (x, 18), (x + 7, 4), 4
                )
        self.rect = self.image.get_rect()
        self.rect.midbottom = (self.origin, 0)

    def move(self, speed, dt):
        self.age += dt
        self.rect.y += speed
        if self.kind == "Moving barrier":
            shift = round(12 * math.sin(self.age * 4))
            self.rect.centerx = self.origin + shift
        if self.rect.top > 600:
            self.kill()
        elif self.kind in POWERS and self.age >= 2.4:
            self.kill()

class Race:
    def __init__(self, settings, font):
        self.player = Player(settings["color"])
        self.font = font
        difficulties = ["Easy", "Normal", "Hard"]
        self.level = difficulties.index(settings["difficulty"])

        self.enemies = pygame.sprite.Group()
        self.items = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()

        self.coin_count = 0
        self.passed = 0
        self.bonus = 0
        self.distance = 0
        self.offset = 0
        self.until_wave = 0
        self.safe_lane = 1
        self.wave = 0
        self.speed = 5

        self.active = None
        self.nitro_time = 0
        self.oil_time = 0

        self.notice = ""
        self.notice_time = 0
        self.outcome = None

        self.schedule_coin()
    def schedule_coin(self):
        delay = random.randint(1000, 2000)
        pygame.time.set_timer(ADD_COIN, delay, loops=1)

    def add_coin(self):
        self.coins.add(Coin())
        self.schedule_coin()

    @property
    def score(self):
        return (
            int(self.distance)
            + 10 * self.coin_count
            + self.bonus
            + self.passed
        )
    def announce(self, message):
        self.notice = message
        self.notice_time = 1.6
    def spawn_wave(self):
        stage = int(self.distance // 375)
        self.wave += 1

        #Выбор прежней, соседней безопасной полосы
        possible = []
        for lane in range(4):
            if abs(lane - self.safe_lane) <= 1:
                possible.append(lane)

        self.safe_lane = random.choice(possible)

        #На безопасной полосе без препятствий
        lanes = [lane for lane in range(4) if lane != self.safe_lane]
        random.shuffle(lanes)

        #Чем дальше игрок проехал,тем выше шанс второго препятствия
        chance = min(0.95, 0.22 + 0.14 * stage + 0.17 * self.level)
        count = 1

        if random.random() < chance:
            count = 2
        for i, lane in enumerate(lanes[:count]):
            if self.wave % 4 == 0 and i == 0:
                kind = "Moving barrier"
            else:
                kind = random.choice(("Traffic", "Traffic", "Oil", "Barrier"))
            if kind == "Traffic":
                enemy = Enemy()
                enemy.rect.midbottom = (LANES[lane], 0)
                self.enemies.add(enemy)
            else:
                self.items.add(RoadItem(kind, lane, self.font))

        #в каждом втором ряду появляется бонус
        if self.wave % 2 == 0:
            kind = random.choice(POWERS)
            self.items.add(RoadItem(kind, self.safe_lane, self.font))

        #мест между рядами для перестроения
        self.until_wave = max(
            150 + 18 * (8 + self.coin_count // 5),
            400 - 22 * stage - 24 * self.level
        )

    def pickup(self, kind):
        if self.active:
            return
        self.bonus += 25
        if kind == "Repair":
            threats = list(self.enemies)
            for item in self.items:
                if item.kind not in POWERS:
                    threats.append(item)

            ahead = [
                item for item in threats
                if item.rect.top <= self.player.rect.bottom
            ]

            if ahead:
                nearest = max(ahead, key=lambda item: item.rect.bottom)
                nearest.kill()

            self.announce("Repair +25")

        else:
            self.active = kind

            if kind == "Nitro":
                self.nitro_time = 4
            self.announce(kind + " +25")

    def update(self, dt):
        #1 обновляем таймеры
        self.notice_time = max(0, self.notice_time - dt)
        self.oil_time = max(0, self.oil_time - dt)
        self.nitro_time = max(0, self.nitro_time - dt)

        if self.active == "Nitro" and self.nitro_time == 0:
            self.active = None

        #2 двигаем игрока и рассчитываем скорость
        self.player.move()
        self.speed = 5 + self.coin_count // 5

        if self.active == "Nitro":
            self.speed += 3
        if self.oil_time > 0:
            self.speed = max(3, self.speed - 2)

        #3 создаём еще ряд препятствий
        self.until_wave -= self.speed

        if self.until_wave <= 0:
            self.spawn_wave()

        #4 двигаем машины,препятствия и монеты
        for enemy in self.enemies:
            if enemy.move(self.speed):
                enemy.kill()
                self.passed += 1

        for item in self.items:
            item.move(self.speed, dt)
        for coin in self.coins:
            coin.move(5)

        #5 собираем монеты
        collected = pygame.sprite.spritecollide(
            self.player, self.coins, True
        )
        for coin in collected:
            self.coin_count += coin.weight

        #6 проверка коснулся ли игрок бонуса
        contacts = pygame.sprite.spritecollide(
            self.player, self.items, False
        )
        for item in contacts:
            if item.kind in POWERS and not self.active:
                item.kill()
                self.pickup(item.kind)

        #7 проверяем столкновения с машинами и препятствиями
        threats = pygame.sprite.spritecollide(
            self.player, self.enemies, False
        )

        for item in contacts:
            if item.alive() and item.kind not in POWERS:
                threats.append(item)
        for hazard in threats:
            hazard.kill()
            if self.active == "Shield":
                self.active = None
                self.announce("Shield used")
            elif getattr(hazard, "kind", "") == "Oil":
                self.oil_time = 1.2
                self.announce("Oil slick")
            else:
                self.outcome = "Game over"
                return

        #8 увеличиваем дистанцию и проверяем финиш
        old_checkpoint = int(self.distance // 375)

        self.offset += self.speed
        self.distance = min(FINISH, self.offset / 14)

        if self.distance == FINISH:
            self.outcome = "Finish!"

        elif int(self.distance // 375) > old_checkpoint:
            self.announce(f"Checkpoint {old_checkpoint + 1}/3")