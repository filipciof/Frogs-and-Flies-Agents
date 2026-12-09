import pygame
import random
import math
from src.frog import Frog

WIDTH = 640
HEIGHT = 480

# Score bar
score_bar_x = 0
score_bar_y = 0
score_bar_width = WIDTH
score_bar_height = 30

# Water
water_x = 0
water_y = (1 - 0.4) * HEIGHT
water_width = WIDTH
water_height = HEIGHT * 0.4

# Grass
grass_width = WIDTH
grass_height = 25
grass_x = 0
grass_y = water_y - grass_height

# Frogs and lillies
frog_width = 30
frog_height = 20

lily_width = 200
lily_height = 100
left_lily_x = WIDTH * 0.1
right_lily_x = WIDTH * (1 - 0.1) - lily_width
lily_y = (1 - 0.3) * HEIGHT

# Centering frog on lily
gap = 15
left_frog1_x = left_lily_x + (lily_width - frog_width) / 2 - frog_width * 0.5 - gap
right_frog1_x = right_lily_x + (lily_width - frog_width) / 2 - frog_width * 0.5 - gap

left_frog2_x = left_lily_x + (lily_width - frog_width) / 2 + frog_width * 0.5 + gap
right_frog2_x = right_lily_x + (lily_width - frog_width) / 2 + frog_width * 0.5 + gap
init_frog_y = lily_y + (lily_height - frog_height) / 2

COLORS = {
    "grass": (159, 255, 159),
    "water": (66, 66, 223),
    "sky": (96, 255, 255),
    "frog1": (66, 223, 66),
    "frog2": (223, 96, 223),
}

frog1 = Frog(left_frog1_x, right_frog1_x, init_frog_y, COLORS["frog1"])
frog2 = Frog(left_frog2_x, right_frog2_x, init_frog_y, COLORS["frog2"])
frogs = [frog1, frog2]


def sinusoidal(t, center, amplitude, frequency, phase):
    return center + amplitude * math.sin(
        2 * math.pi * frequency * t + phase
    )


fly_width = 10
fly_height = 10

fly_start_x = -fly_width
fly_end_x = WIDTH

fly_start_y = frog1.init_y - frog1.jump_height + frog1.height
fly_end_y = grass_y - fly_height

fly_start_y = frog1.init_y - frog1.jump_height + frog1.height
fly_end_y = grass_y - fly_height

fly_amplitude = random.uniform(15, (fly_end_y - fly_start_y) / 2)

fly_center_y = random.uniform(
    fly_start_y + fly_amplitude,
    fly_end_y - fly_amplitude
)

fly_phase = random.uniform(0, 2 * math.pi)
fly_frequency = random.uniform(1, 3)

fly_t = 0
fly_duration = 5

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

running = True

while running:
    dt = clock.tick(60) / 1000

    # 1. Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT and not frog1.is_jumping:
                frog1.is_jumping = True
                frog1.jump_t = 0
            elif event.key == pygame.K_RIGHT and not frog2.is_jumping:
                frog2.is_jumping = True
                frog2.jump_t = 0
            elif event.key == pygame.K_SPACE and not frog1.is_tongue_out:
                frog1.is_tongue_out = True
                frog1.tongue_t = 0
            elif event.key == pygame.K_DOWN and not frog2.is_tongue_out:
                frog2.is_tongue_out = True
                frog2.tongue_t = 0

    # 2. Update the game
    for frog in frogs:
        frog.update(dt)

    fly_t = min(fly_t + dt / fly_duration, 1)
    fly_x = fly_start_x + (fly_end_x - fly_start_x) * fly_t
    fly_y = sinusoidal(
        fly_t,
        fly_center_y,
        fly_amplitude,
        fly_frequency,
        fly_phase
    )

    if fly_t >= 1:
        fly_t = 0

        fly_amplitude = random.uniform(
            15, (fly_end_y - fly_start_y) / 2
        )

        fly_center_y = random.uniform(
            fly_start_y + fly_amplitude,
            fly_end_y - fly_amplitude
        )

        fly_phase = random.uniform(0, 2 * math.pi)
        fly_frequency = random.uniform(1, 3)

    # 3. Draw the frame
    screen.fill(COLORS["sky"])

    pygame.draw.rect(screen, (0, 0, 0), (score_bar_x, score_bar_y, score_bar_width, score_bar_height))
    pygame.draw.rect(screen, COLORS["water"], (water_x, water_y, water_width, water_height))
    pygame.draw.rect(screen, COLORS["grass"], (grass_x, grass_y, grass_width, grass_height))

    pygame.draw.ellipse(screen, COLORS["grass"], (left_lily_x, lily_y, lily_width, lily_height))
    pygame.draw.ellipse(screen, COLORS["grass"], (right_lily_x, lily_y, lily_width, lily_height))

    pygame.draw.rect(screen, (0, 0, 0), (fly_x, fly_y, fly_width, fly_height))

    for frog in frogs:
        frog.draw(screen)

    pygame.display.flip()

pygame.quit()
