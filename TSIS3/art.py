import pygame
COLORS = {
    "Mint": "#74ecc2",
    "Gold": "#ffd45c",
    "Blue": "#66b4ff",
    "Coral": "#ff715f"
}

ASPHALT = "#313a43"
def car_image(color):
    image = pygame.Surface((40, 80), pygame.SRCALPHA)

    #четыре колеса
    for x in (0, 32):
        for y in (13, 51):
            pygame.draw.rect(
                image, "#10191e", (x, y, 8, 15), border_radius=3
            )

    #кузов
    pygame.draw.rect(
        image, COLORS[color], (4, 2, 32, 76), border_radius=10
    )

    #лобовое,заднее стекло
    pygame.draw.polygon(
        image, "#203744",
        [(9, 20), (31, 20), (28, 33), (12, 33)]
    )
    pygame.draw.rect(
        image, "#203744", (10, 54, 20, 9), border_radius=3
    )

    #передние,задние фары
    for x in (8, 27):
        pygame.draw.rect(image, "#fff4be", (x, 5, 5, 4))
        pygame.draw.rect(image, "#ad3645", (x, 70, 5, 4))

    return image

def road(screen, offset):
    pygame.draw.rect(screen, "#1d302c", (0, 0, 400, 600))
    pygame.draw.rect(screen, ASPHALT, (40, 0, 320, 600))

    for y in range(int(offset) % 60 - 60, 600, 60):
        #три разделители=четыре полосы
        for x in (120, 200, 280):
            pygame.draw.rect(screen, "#859099", (x - 1, y, 3, 26))

        #разноцветные края
        for x in (34, 360):
            pygame.draw.rect(screen, "#ff7964", (x, y, 6, 30))
            pygame.draw.rect(screen, "#eadfcb", (x, y + 30, 6, 30))