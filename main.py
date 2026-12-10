import pygame
import random
from src.frog import Frog
from src.fly import Fly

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
    "grass": (48, 96, 64),
    "water": (24, 48, 112),
    "sky": (128, 172, 216),
    "frog1": (190, 238, 76),
    "frog2": (255, 112, 91),
}

SKY_COLORS = [
    (128, 172, 216),
    (100, 140, 192),
    (76, 108, 160),
    (52, 76, 128),
    (32, 44, 88),
    (16, 20, 40),
]

# Day-night cycle
sky_t = 0
sky_interval = 28
sky_index = 0

# Frogs
frog1 = Frog(left_frog1_x, right_frog1_x, init_frog_y, COLORS["frog1"])
frog2 = Frog(left_frog2_x, right_frog2_x, init_frog_y, COLORS["frog2"])
frogs = [frog1, frog2]

# Flies
fly_width = 10
fly_height = 10

fly_start_x = -fly_width
fly_end_x = WIDTH

fly_start_y = frog1.init_y - frog1.jump_height + frog1.height
fly_end_y = grass_y - fly_height

flies: list[Fly] = []

fly_spawn_t = 0
fly_spawn_interval = random.uniform(2, 5)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# Scoring
scores = {frog1: 0, frog2: 0}

score_font_size = 32
score_font = pygame.font.Font(None, score_font_size)

left_score_x = WIDTH * 0.25
right_score_x = WIDTH * 0.75
score_y = score_bar_y + score_bar_height / 2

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

    fly_spawn_t += dt

    if fly_spawn_t >= fly_spawn_interval:
        start_x, end_x = random.choice([
            (fly_start_x, fly_end_x),
            (fly_end_x, fly_start_x)
        ])

        flies.append(
            Fly(start_x, end_x, fly_start_y, fly_end_y)
        )

        fly_spawn_t = 0
        fly_spawn_interval = random.uniform(2, 5)

    for fly in flies:
        fly.update(dt)

    for frog in frogs:
        tongue = frog.tongue_hitbox

        if tongue is not None:
            for fly in flies:
                if fly.is_alive and tongue.colliderect(fly.hitbox):
                    fly.is_alive = False
                    scores[frog] += 1

    flies = [fly for fly in flies if fly.is_alive]

    sky_t += dt

    if sky_t >= sky_interval:
        sky_t -= sky_interval
        sky_index += 1

        if sky_index >= len(SKY_COLORS):
            break

    # 3. Draw the frame
    screen.fill(SKY_COLORS[sky_index])

    pygame.draw.rect(screen, COLORS["water"], (water_x, water_y, water_width, water_height))
    pygame.draw.rect(screen, COLORS["grass"], (grass_x, grass_y, grass_width, grass_height))

    pygame.draw.ellipse(screen, COLORS["grass"], (left_lily_x, lily_y, lily_width, lily_height))
    pygame.draw.ellipse(screen, COLORS["grass"], (right_lily_x, lily_y, lily_width, lily_height))

    for fly in flies:
        fly.draw(screen)

    for frog in frogs:
        frog.draw(screen)

    pygame.draw.rect(screen, (0, 0, 0), (score_bar_x, score_bar_y, score_bar_width, score_bar_height))

    score1_text = score_font.render(f"{scores[frog1]:03d}", True, frog1.color)
    score2_text = score_font.render(f"{scores[frog2]:03d}", True, frog2.color)
    
    screen.blit(
        score1_text,
        score1_text.get_rect(center=(left_score_x, score_y))
    )

    screen.blit(
        score2_text,
        score2_text.get_rect(center=(right_score_x, score_y))
    )

    pygame.display.flip()

if running:
    end_font = pygame.font.Font(None, 80)
    end_text = end_font.render("The End", True, (255, 255, 255))

    end_rect = end_text.get_rect(
        center=(WIDTH / 2, HEIGHT / 2)
    )

    screen.blit(end_text, end_rect)
    pygame.display.flip()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        clock.tick(60)

pygame.quit()
