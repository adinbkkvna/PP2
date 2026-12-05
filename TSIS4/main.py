import json
import math
from array import array
from pathlib import Path
import pygame
import psycopg2
import db
from game import Game, WIDTH, HEIGHT, CELL


SETTINGS_FILE = Path(__file__).with_name("settings.json")

DEFAULTS = {
    "snake_color": [76, 175, 80],
    "grid": True,
    "sound": True
}

BG = (20, 30, 25)
PANEL = (43, 63, 51)
WHITE = (238, 244, 235)
GREEN = (145, 227, 155)
YELLOW = (255, 213, 115)

KEYS = {
    pygame.K_UP: (0, -CELL),
    pygame.K_DOWN: (0, CELL),
    pygame.K_LEFT: (-CELL, 0),
    pygame.K_RIGHT: (CELL, 0)
}


def load_settings():
    result = {
        "snake_color": DEFAULTS["snake_color"].copy(),
        "grid": True,
        "sound": True
    }

    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return result

    if not isinstance(data, dict):
        return result

    color = data.get("snake_color")

    if (
        isinstance(color, list)
        and len(color) == 3
        and all(type(v) is int and 0 <= v <= 255 for v in color)
    ):
        result["snake_color"] = color

    for key in ("grid", "sound"):
        if type(data.get(key)) is bool:
            result[key] = data[key]

    return result


def save_settings(settings):
    temp = SETTINGS_FILE.with_suffix(".tmp")
    temp.write_text(json.dumps(settings, indent=2), encoding="utf-8")
    temp.replace(SETTINGS_FILE)


def make_sound():
    mixer = pygame.mixer.get_init()

    if mixer is None:
        return None

    rate, _, channels = mixer
    samples = array("h")

    for i in range(rate // 12):
        volume = 3500 * (1 - i / (rate // 12))
        sample = int(volume * math.sin(2 * math.pi * 640 * i / rate))
        samples.extend([sample] * channels)

    return pygame.mixer.Sound(buffer=samples)


def main():
    pygame.mixer.pre_init(44100, -16, 1)
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT + 76))
    pygame.display.set_caption("Snake — TSIS 4")

    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 20)
    small = pygame.font.SysFont("Arial", 16)
    title_font = pygame.font.SysFont("Arial", 40, bold=True)

    settings = load_settings()
    tone = make_sound()

    page = "Menu"
    username = ""
    game = None
    rows = []
    message = ""
    saved = False
    database_ready = False
    running = True

    buttons = []
    sliders = []
    pygame.key.start_text_input()

    def label(text, x, y, color=WHITE, style=None):
        selected_font = style or font
        image = selected_font.render(str(text), True, color)
        screen.blit(image, (x, y))

    def button(action, caption, y):
        rect = pygame.Rect(65, y, 270, 44)
        color = (62, 87, 70) if rect.collidepoint(pygame.mouse.get_pos()) else PANEL
        pygame.draw.rect(screen, color, rect, border_radius=7)
        label(caption, rect.x + 14, rect.y + 9)
        buttons.append((rect, action))

    def ensure_database():
        nonlocal database_ready

        if not database_ready:
            db.create_tables()
            database_ready = True

    def store_result():
        nonlocal saved, message

        try:
            db.save_result(game.run_id, game.username, game.score, game.level)
            saved = True
            game.best = max(game.best, game.score)
            message = ""
        except psycopg2.Error:
            saved = False
            message = "Result not saved. Check PostgreSQL and retry."

    while running:
        buttons.clear()
        sliders.clear()
        screen.fill(BG)

        if page == "Menu":
            label("Snake", 65, 48, GREEN, title_font)
            label("Username", 65, 135)

            field = pygame.Rect(65, 166, 470, 46)
            pygame.draw.rect(screen, PANEL, field, border_radius=6)

            #для длинного имени показываем ту что вводят
            shown = username
            while shown and font.size(shown)[0] > field.width - 24:
                shown = shown[1:]

            label(shown or "Type your name...", 78, 177)

            button("Play", "Play", 250)
            button("Leaderboard", "Leaderboard", 307)
            button("Settings", "Settings", 364)
            button("Quit", "Quit", 421)

        elif page == "Game":
            game.draw(screen, font, settings)

        elif page == "Over":
            label("Game over" if game.reason != "Board completed!" else "You win!",
                  65, 65, GREEN, title_font)
            label(game.reason, 65, 135)

            label(f"Score: {game.score}", 65, 205)
            label(f"Level reached: {game.level}", 65, 245)
            label(f"Personal best: {game.best}", 65, 285)

            if saved:
                button("Play", "Retry", 365)
                button("Menu", "Main Menu", 422)
            else:
                button("Save result", "Retry saving", 365)
                button("Menu", "Main Menu", 422)

        elif page == "Leaderboard":
            label("Top 10", 40, 40, GREEN, title_font)

            columns = (30, 85, 320, 390, 460)

            for heading, x in zip(("Rank", "Username", "Score", "Level", "Date"), columns):
                label(heading, x, 120, GREEN, small)

            for i, (name, score, level, date) in enumerate(rows):
                y = 160 + 36 * i
                short_name = name

                while short_name and small.size(short_name)[0] > 215:
                    short_name = short_name[:-1]

                for value, x in zip(
                    (i + 1, short_name, score, level, date.strftime("%d.%m.%Y")),
                    columns
                ):
                    label(value, x, y, WHITE, small)

            if not rows:
                label("No completed games yet.", 40, 170)

            button("Menu", "Back", 555)

        elif page == "Settings":
            label("Settings", 65, 52, GREEN, title_font)
            label("Snake color", 65, 143)

            for i, channel in enumerate(("R", "G", "B")):
                y = 200 + i * 55
                value = settings["snake_color"][i]

                label(f"{channel}: {value}", 65, y - 3)
                bar = pygame.Rect(170, y, 256, 20)
                pygame.draw.rect(screen, PANEL, bar)

                pygame.draw.circle(
                    screen, WHITE, (bar.x + value, bar.centery), 7
                )
                sliders.append((bar, i))

            pygame.draw.rect(
                screen, settings["snake_color"],
                (455, 200, 50, 50), border_radius=8
            )

            grid_text = "On" if settings["grid"] else "Off"
            sound_text = "On" if settings["sound"] else "Off"

            button("Grid", f"Grid: {grid_text}", 390)
            button("Sound", f"Sound: {sound_text}", 445)
            button("Save settings", "Save & Back", 510)

        if message:
            label(message, 20, HEIGHT + 40, YELLOW, small)

        pygame.display.flip()

        #все кнопки в этом списке относятся к видному экрану
        drawn_page = page

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            #после смены страницы старые области кнопок больше не используются
            if page != drawn_page:
                continue

            action = None

            if page == "Menu" and event.type == pygame.TEXTINPUT:
                username = (
                    username + "".join(c for c in event.text if c.isprintable())
                )[:50]

            elif event.type == pygame.KEYDOWN:
                if page == "Menu":
                    if event.key == pygame.K_BACKSPACE:
                        username = username[:-1]
                    elif event.key == pygame.K_RETURN:
                        action = "Play"

                elif page == "Game" and event.key in KEYS:
                    game.turn(KEYS[event.key])

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if page == "Settings":
                    for rect, index in sliders:
                        if rect.collidepoint(event.pos):
                            settings["snake_color"][index] = event.pos[0] - rect.x
                            try:
                                save_settings(settings)
                                message = ""
                            except OSError:
                                message = "Could not save settings."
                for rect, key in buttons:
                    if rect.collidepoint(event.pos):
                        action = key
                        break

            if action == "Quit":
                running = False
            elif action == "Play":
                username = username.strip()
                if not username:
                    message = "Enter your username first."
                    continue

                try:
                    ensure_database()
                    best = db.personal_best(username)
                except psycopg2.Error:
                    message = "Cannot read scores. Check PostgreSQL and config.py."
                    continue

                game = Game(username, best)
                saved = False
                message = ""
                page = "Game"
                pygame.key.stop_text_input()

            elif action == "Leaderboard":
                try:
                    ensure_database()
                    rows = db.top_ten()
                except psycopg2.Error:
                    message = "Cannot load leaderboard. Check PostgreSQL."
                    continue
                message = ""
                page = "Leaderboard"
                pygame.key.stop_text_input()

            elif action == "Settings":
                page = "Settings"
                message = ""
                pygame.key.stop_text_input()
            elif action in ("Grid", "Sound", "Save settings"):
                if action == "Grid":
                    settings["grid"] = not settings["grid"]
                if action == "Sound":
                    settings["sound"] = not settings["sound"]
                    if settings["sound"] and tone:
                        tone.play()

                try:
                    save_settings(settings)
                    message = ""
                except OSError:
                    message = "Could not save settings."
                    continue
                if action == "Save settings":
                    page = "Menu"
                    pygame.key.start_text_input()
            elif action == "Save result":
                store_result()
            elif action == "Menu":
                page = "Menu"
                message = ""
                pygame.key.start_text_input()
        if running and page == "Game":
            event_name = game.update()
            if event_name and settings["sound"] and tone:
                tone.play()
            if game.finished:
                page = "Over"
                store_result()

        clock.tick(60)
    pygame.quit()
if __name__ == "__main__":
    main()