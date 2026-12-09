import pygame

WIDTH = 640
HEIGHT = 480

jump_height = 300
jump_duration = 1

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
gap = 10
left_frog1_x = left_lily_x + (lily_width - frog_width) / 2 - frog_width * 0.5 - gap
right_frog1_x = right_lily_x + (lily_width - frog_width) / 2 - frog_width * 0.5 - gap

left_frog2_x = left_lily_x + (lily_width - frog_width) / 2 + frog_width * 0.5 + gap
right_frog2_x = right_lily_x + (lily_width - frog_width) / 2 + frog_width * 0.5 + gap

frog1_x = left_frog1_x
frog2_x = left_frog2_x

init_frog_y = lily_y + (lily_height - frog_height) / 2
frog1_y = init_frog_y
frog2_y = init_frog_y

LEFT = 0
RIGHT = 1

side1 = LEFT
is_jumping1 = False

side2 = LEFT
is_jumping2 = False

t1 = 0

COLORS = {
    "grass": (159, 255, 159),
    "water": (66, 66, 223),
    "sky": (96, 255, 255),
    "frog1": (66, 223, 66),
    "frog2": (223, 96, 223),
    "tongue": (159, 158, 158),
}


def get_jump_position(t):
    return init_frog_y - 4 * jump_height * t * (1 - t)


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
            if event.key == pygame.K_LEFT and not is_jumping1:
                is_jumping1 = True
                t1 = 0
            elif event.key == pygame.K_RIGHT and not is_jumping2:
                is_jumping2 = True
                t2 = 0


    # 2. Update the game
    if is_jumping1:
        t1 = min(t1 + dt / jump_duration, 1)

        if side1 == LEFT:
            start_x = left_frog1_x
            end_x = right_frog1_x
        else:
            start_x = right_frog1_x
            end_x = left_frog1_x

        frog1_x = start_x + (end_x - start_x) * t1
        frog1_y = get_jump_position(t1)

        if t1 >= 1:
            is_jumping1 = False
            side1 = RIGHT if side1 == LEFT else LEFT

    if is_jumping2:
            t2 = min(t2 + dt / jump_duration, 1)
    
            if side2 == LEFT:
                start_x = left_frog2_x
                end_x = right_frog2_x
            else:
                start_x = right_frog2_x
                end_x = left_frog2_x
    
            frog2_x = start_x + (end_x - start_x) * t2
            frog2_y = get_jump_position(t2)
    
            if t2 >= 1:
                is_jumping2 = False
                side2 = RIGHT if side2 == LEFT else LEFT

    # 3. Draw the frame
    screen.fill(COLORS["sky"])

    pygame.draw.rect(screen, COLORS["water"], (water_x, water_y, water_width, water_height))
    pygame.draw.rect(screen, COLORS["grass"], (grass_x, grass_y, grass_width, grass_height))

    pygame.draw.ellipse(screen, COLORS["grass"], (left_lily_x, lily_y, lily_width, lily_height))
    pygame.draw.ellipse(screen, COLORS["grass"], (right_lily_x, lily_y, lily_width, lily_height))

    pygame.draw.rect(screen, COLORS["frog1"], (frog1_x, frog1_y, frog_width, frog_height))
    pygame.draw.rect(screen, COLORS["frog2"], (frog2_x, frog2_y, frog_width, frog_height))

    pygame.display.flip()

pygame.quit()
