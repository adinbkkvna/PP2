import math
import os
from array import array
from pathlib import Path

import pygame
from persistence import CHOICES, leaderboard, load_settings, save_run, write
from racer import ADD_COIN, Race
from ui import UI

STEP = 1 / 60

def sound_effect():
    mixer = pygame.mixer.get_init()

    if not mixer:
        return None
    #короткий сигнал прямо в Python
    rate, _, channels = mixer
    samples = array("h")

    for i in range(rate // 9):
        volume = 3300 * (1 - 9 * i / rate)
        sample = round(volume * math.sin(2 * math.pi * 640 * i / rate))
        samples.extend([sample] * channels)

    return pygame.mixer.Sound(buffer=samples)

def main():
    pygame.mixer.pre_init(44100, -16, 1)
    pygame.init()
    screen = pygame.display.set_mode((604, 600))
    pygame.display.set_caption("Circuit Racer")
    clock = pygame.time.Clock()
    ui = UI(screen)
    tone = sound_effect()
    settings = load_settings()
    rows = leaderboard()

    name = ""
    page = "Menu"
    race = None
    elapsed = 0
    running = True
    ui.draw(page, race, settings, name, rows)
    while running:
        elapsed += min(clock.tick(60) / 1000, 0.1)

        for event in pygame.event.get():
            action = None
            if event.type == pygame.QUIT:
                running = False
                break
            if page == "Race" and event.type == ADD_COIN:
                race.add_coin()
            elif page == "Name" and event.type == pygame.TEXTINPUT:
                typed = "".join(
                    char for char in event.text if char.isprintable()
                )
                name = (name + typed)[:16]
            elif page == "Name" and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif event.key == pygame.K_RETURN:
                    action = "Start"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, button_action in ui.buttons:
                    if rect.collidepoint(event.pos):
                        action = button_action
                        break

            if action == "Quit":
                running = False
            elif action == "Play":
                page = "Name"
                pygame.key.start_text_input()
            elif action == "Start" and name.strip():
                name = name.strip()
                pygame.key.stop_text_input()

                race = Race(settings, ui.fonts[19])
                elapsed = 0
                page = "Race"
            elif action in ("Leaderboard", "Settings", "Menu"):
                pygame.key.stop_text_input()
                page = action
                if page == "Leaderboard":
                    rows = leaderboard()
            elif action in CHOICES:
                options = CHOICES[action]
                current_index = options.index(settings[action])
                next_index = (current_index + 1) % len(options)

                settings[action] = options[next_index]
                write("settings.json", settings)
            if action:
                if settings["sound"] and tone:
                    tone.play()
                ui.draw(page, race, settings, name, rows)

        while page == "Race" and elapsed >= STEP:
            before = (race.coin_count, race.bonus, race.notice)
            race.update(STEP)
            elapsed -= STEP
            if race.outcome:
                pygame.time.set_timer(ADD_COIN, 0)
                save_run(name, race.score, int(race.distance))
                page = "Result"

            after = (race.coin_count, race.bonus, race.notice)
            if settings["sound"] and tone and (race.outcome or before != after):
                tone.play()
        if page != "Race":
            elapsed = 0
        ui.draw(page, race, settings, name, rows)
        
        pygame.display.flip()
    pygame.quit()
if __name__ == "__main__":
    main()