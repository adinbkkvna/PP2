import pygame
from art import car_image, road
from racer import FINISH

BG = "#101c23"
PANEL = "#1d3039"
MINT = "#8cf0c3"
WHITE = "#f1f4ee"
MUTED = "#adc0c4"


class UI:
    def __init__(self, screen):
        self.screen = screen
        self.buttons = []
        self.fonts = {}

        for size in (16, 19, 24, 32, 48):
            self.fonts[size] = pygame.font.SysFont(
                "Arial", size, bold=size >= 24
            )

    def label(self, text, x, y, size=19, color=WHITE, max_width=None):
        surface = self.fonts[size].render(str(text), True, color)

        if max_width and surface.get_width() > max_width:
            ratio = max_width / surface.get_width()
            height = round(surface.get_height() * ratio)

            surface = pygame.transform.smoothscale(
                surface, (max_width, height)
            )

        self.screen.blit(surface, (x, y))

    def button(self, action, caption, x, y, width=256, primary=False):
        rect = pygame.Rect(x, y, width, 46)

        if primary:
            color = MINT
        elif rect.collidepoint(pygame.mouse.get_pos()):
            color = "#38525a"
        else:
            color = PANEL
        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        text_color = BG if primary else WHITE
        self.label(caption, x + 16, y + 10, 19, text_color)
        self.buttons.append((rect, action))

    def draw(self, page, race, settings, name, rows):
        self.screen.fill(BG)
        self.buttons.clear()

        if page == "Race":
            self.draw_race(race)
            return
        if page == "Menu":
            self.label("Circuit Racer", 48, 95, 48)
            self.label("1,500 m / 3 checkpoints", 50, 162, 19, MUTED)

            titles = ("Play", "Leaderboard", "Settings", "Quit")
            for i, title in enumerate(titles):
                self.button(
                    title, title, 48, 232 + 57 * i, primary=i == 0
                )
            preview = pygame.transform.scale(
                car_image(settings["color"]), (80, 160)
            )
            self.screen.blit(preview, (420, 245))

        elif page == "Name":
            self.label("Driver name", 48, 94, 48)
            self.label("Enter your name for the leaderboard.", 50, 166)

            pygame.draw.rect(
                self.screen, PANEL, (48, 225, 425, 52), border_radius=8
            )
            self.label(
                name or "Type here...", 62, 236, 24,
                WHITE if name else MUTED, 392
            )
            self.button(
                "Start", "Start race", 48, 320, primary=bool(name.strip())
            )
            self.button("Menu", "Back", 48, 377)
            self.label("Steer with the arrow keys.", 48, 475, 19, MUTED)

        elif page == "Settings":
            self.label("Settings", 48, 72, 48)

            for i, key in enumerate(("sound", "color", "difficulty")):
                value = settings[key]
                if key == "sound":
                    value = "On" if value else "Off"
                self.button(
                    key, f"{key.title()} / {value}", 48, 176 + 59 * i
                )
            self.screen.blit(car_image(settings["color"]), (384, 235))
            self.button("Menu", "Back", 48, 398)

        elif page == "Leaderboard":
            self.label("Leaderboard", 38, 35, 48)
            headings = ("RANK", "DRIVER", "SCORE", "DISTANCE")
            positions = (42, 115, 362, 468)

            for heading, x in zip(headings, positions):
                self.label(heading, x, 114, 16, MINT)

            for i, row in enumerate(rows):
                y = 148 + 33 * i
                self.label(i + 1, 42, y)
                self.label(row["name"], 115, y, max_width=220)
                self.label(row["score"], 362, y)
                self.label(f"{row['distance']} m", 468, y)

            if not rows:
                self.label(
                    "Complete a run to set the first score.",
                    42, 166, 19, MUTED
                )
            self.button("Menu", "Back", 38, 518)

        elif page == "Result":
            self.label(race.outcome, 48, 72, 48)
            self.label(name, 50, 144, 24, MINT, 480)
            results = (
                ("Score", race.score),
                ("Distance", f"{int(race.distance)} m"),
                ("Coins", race.coin_count)
            )
            for i, (key, value) in enumerate(results):
                self.label(key, 50, 216 + i * 38, 19, MUTED)
                self.label(value, 200, 214 + i * 38, 24)

            self.button("Start", "Retry", 48, 384, primary=True)
            self.button("Menu", "Main Menu", 48, 441)

    def draw_race(self, race):
        road(self.screen, race.offset)

        #клетка линия на каждом чекпойнте и финише
        for gate in (375, 750, 1125, FINISH):
            y = round(
                race.player.rect.centery - (gate - race.distance) * 14
            )
            if -16 <= y < 600:
                for column in range(20):
                    for row in range(2):
                        color = WHITE if (column + row) % 2 else BG

                        pygame.draw.rect(
                            self.screen, color,
                            (40 + column * 16, y + row * 8, 16, 8)
                        )
        race.coins.draw(self.screen)
        race.items.draw(self.screen)
        race.enemies.draw(self.screen)
        self.screen.blit(race.player.image, race.player.rect)

        if race.active == "Shield":
            pygame.draw.ellipse(
                self.screen, "#ce9dff",
                race.player.rect.inflate(10, 10), 2
            )

        #правая информационная панель
        x = 416
        distance = int(race.distance)
        self.label("RACE DISTANCE", x, 25, 16, MINT)
        self.label(f"{distance} m", x, 52, 32)
        self.label(f"{FINISH - distance} m to finish", x, 96, 16, MUTED)

        pygame.draw.rect(self.screen, PANEL, (x, 126, 164, 8))
        progress = int(164 * race.distance / FINISH)
        pygame.draw.rect(self.screen, MINT, (x, 126, progress, 8))
        for i in (1, 2, 3):
            mark_x = x + 41 * i
            pygame.draw.line(
                self.screen, WHITE, (mark_x, 124), (mark_x, 136)
            )
        stats = (
            ("Score", race.score),
            ("Coins", race.coin_count),
            ("Speed", race.speed)
        )
        for i, (key, value) in enumerate(stats):
            self.label(key, x, 164 + 37 * i, 19, MUTED)
            self.label(value, x + 92, 164 + 37 * i)

        self.label("POWER-UP", x, 307, 16, MINT)
        self.label(race.active or "None", x, 334, 24)
        
        if race.active == "Shield":
            self.label("Until hit", x, 370, 19, MUTED)
        elif race.active == "Nitro":
            self.label(f"{race.nitro_time:.1f} s left", x, 370, 19, MUTED)
        if race.notice_time > 0:
            self.label(race.notice, x, 411, 19, MINT)
        for i, text in enumerate(("N   Nitro", "S   Shield", "R   Repair")):
            self.label(text, x, 475 + i * 26, 16, MUTED)