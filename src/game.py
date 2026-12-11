import pygame
import random

from .frog import Frog
from .fly import Fly

WIDTH = 640
HEIGHT = 480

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

# Actions
WAIT = 0
JUMP = 1
TONGUE = 2

class Game:
    def __init__(self):
        # Score bar
        self.score_bar_x = 0
        self.score_bar_y = 0
        self.score_bar_width = WIDTH
        self.score_bar_height = 30

        # Water
        self.water_x = 0
        self.water_y = (1 - 0.4) * HEIGHT
        self.water_width = WIDTH
        self.water_height = HEIGHT * 0.4

        # Grass
        self.grass_width = WIDTH
        self.grass_height = 25
        self.grass_x = 0
        self.grass_y = self.water_y - self.grass_height

        # Frogs and lillies
        self.frog_width = 30
        self.frog_height = 20

        self.lily_width = 200
        self.lily_height = 100
        self.left_lily_x = WIDTH * 0.1
        self.right_lily_x = WIDTH * (1 - 0.1) - self.lily_width
        self.lily_y = (1 - 0.3) * HEIGHT

        # Centering frog on lily
        self.gap = 15
        self.left_frog1_x = self.left_lily_x + (self.lily_width - self.frog_width) / 2 - self.frog_width * 0.5 - self.gap
        self.right_frog1_x = self.right_lily_x + (self.lily_width - self.frog_width) / 2 - self.frog_width * 0.5 - self.gap

        self.left_frog2_x = self.left_lily_x + (self.lily_width - self.frog_width) / 2 + self.frog_width * 0.5 + self.gap
        self.right_frog2_x = self.right_lily_x + (self.lily_width - self.frog_width) / 2 + self.frog_width * 0.5 + self.gap
        self.init_frog_y = self.lily_y + (self.lily_height - self.frog_height) / 2

        # Day-night cycle
        self.sky_t = 0
        self.sky_interval = 28
        self.sky_index = 0

        # Frogs
        self.frog1 = Frog(self.left_frog1_x, self.right_frog1_x, self.init_frog_y, COLORS["frog1"])
        self.frog2 = Frog(self.left_frog2_x, self.right_frog2_x, self.init_frog_y, COLORS["frog2"])
        self.frogs = [self.frog1, self.frog2]

        # Flies
        self.fly_width = 10
        self.fly_height = 10

        self.fly_start_x = -self.fly_width
        self.fly_end_x = WIDTH

        self.fly_start_y = self.frog1.init_y - self.frog1.jump_height + self.frog1.height
        self.fly_end_y = self.grass_y - self.fly_height

        self.flies: list[Fly] = []

        self.fly_spawn_t = 0
        self.fly_spawn_interval = random.uniform(2, 5)

        # Scoring
        self.scores = {self.frog1: 0, self.frog2: 0}
        self.left_score_x = WIDTH * 0.25
        self.right_score_x = WIDTH * 0.75
        self.score_y = self.score_bar_y + self.score_bar_height / 2

        self.game_over = False

    def get_state(self):
        return {
            "frogs": [
                {
                    "x": frog.x,
                    "y": frog.y,
                    "side": frog.side,
                    "is_jumping": frog.is_jumping,
                    "jump_t": frog.jump_t,
                    "is_tongue_out": frog.is_tongue_out,
                    "tongue_t": frog.tongue_t,
                }
                for frog in self.frogs
            ],
            "flies": [
                {
                    "x": fly.x,
                    "y": fly.y,
                    "vx": (fly.end_x - fly.start_x) / fly.duration,
                }
                for fly in self.flies
            ],
        }

    def step(self, actions, dt=1 / 60):
        rewards = [0, 0]

        for frog, action in zip(self.frogs, actions):
            if action == JUMP and not frog.is_jumping:
                frog.is_jumping = True
                frog.jump_t = 0

            if action == TONGUE and not frog.is_tongue_out:
                frog.is_tongue_out = True
                frog.tongue_t = 0

        for frog in self.frogs:
            frog.update(dt)
    
        self.fly_spawn_t += dt
    
        if self.fly_spawn_t >= self.fly_spawn_interval:
            start_x, end_x = random.choice([
                (self.fly_start_x, self.fly_end_x),
                (self.fly_end_x, self.fly_start_x)
            ])
    
            self.flies.append(
                Fly(start_x, end_x, self.fly_start_y, self.fly_end_y)
            )
    
            self.fly_spawn_t = 0
            self.fly_spawn_interval = random.uniform(2, 5)
    
        for fly in self.flies:
            fly.update(dt)
    
        for i, frog in enumerate(self.frogs):
            tongue = frog.tongue_hitbox
    
            if tongue is not None:
                for fly in self.flies:
                    if fly.is_alive and tongue.colliderect(fly.hitbox):
                        fly.is_alive = False
                        self.scores[frog] += 1
                        rewards[i] += 1
    
        self.flies = [fly for fly in self.flies if fly.is_alive]
    
        self.sky_t += dt
    
        if self.sky_t >= self.sky_interval:
            self.sky_t -= self.sky_interval
            self.sky_index += 1
    
            if self.sky_index >= len(SKY_COLORS):
                self.game_over = True
        
        return self.get_state(), rewards, self.game_over

    def draw(self):
        self.screen.fill(SKY_COLORS[self.sky_index])
    
        pygame.draw.rect(self.screen, COLORS["water"], (self.water_x, self.water_y, self.water_width, self.water_height))
        pygame.draw.rect(self.screen, COLORS["grass"], (self.grass_x, self.grass_y, self.grass_width, self.grass_height))
    
        pygame.draw.ellipse(self.screen, COLORS["grass"], (self.left_lily_x, self.lily_y, self.lily_width, self.lily_height))
        pygame.draw.ellipse(self.screen, COLORS["grass"], (self.right_lily_x, self.lily_y, self.lily_width, self.lily_height))
    
        for fly in self.flies:
            fly.draw(self.screen)
    
        for frog in self.frogs:
            frog.draw(self.screen)
    
        pygame.draw.rect(self.screen, (0, 0, 0), (self.score_bar_x, self.score_bar_y, self.score_bar_width, self.score_bar_height))
    
        score1_text = self.score_font.render(f"{self.scores[self.frog1]:03d}", True, self.frog1.color)
        score2_text = self.score_font.render(f"{self.scores[self.frog2]:03d}", True, self.frog2.color)
        
        self.screen.blit(
            score1_text,
            score1_text.get_rect(center=(self.left_score_x, self.score_y))
        )
    
        self.screen.blit(
            score2_text,
            score2_text.get_rect(center=(self.right_score_x, self.score_y))
        )
    
        pygame.display.flip()

    def game_loop(self):
        self.running = True

        while self.running:
            dt = self.clock.tick(60) / 1000

            # 1. Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
        
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT and not self.frog1.is_jumping:
                        self.frog1.is_jumping = True
                        self.frog1.jump_t = 0
                    elif event.key == pygame.K_RIGHT and not self.frog2.is_jumping:
                        self.frog2.is_jumping = True
                        self.frog2.jump_t = 0
                    elif event.key == pygame.K_SPACE and not self.frog1.is_tongue_out:
                        self.frog1.is_tongue_out = True
                        self.frog1.tongue_t = 0
                    elif event.key == pygame.K_DOWN and not self.frog2.is_tongue_out:
                        self.frog2.is_tongue_out = True
                        self.frog2.tongue_t = 0

            # 2. Update the game
            for frog in self.frogs:
                frog.update(dt)
        
            self.fly_spawn_t += dt
        
            if self.fly_spawn_t >= self.fly_spawn_interval:
                start_x, end_x = random.choice([
                    (self.fly_start_x, self.fly_end_x),
                    (self.fly_end_x, self.fly_start_x)
                ])
        
                self.flies.append(
                    Fly(start_x, end_x, self.fly_start_y, self.fly_end_y)
                )
        
                self.fly_spawn_t = 0
                self.fly_spawn_interval = random.uniform(2, 5)
        
            for fly in self.flies:
                fly.update(dt)
        
            for frog in self.frogs:
                tongue = frog.tongue_hitbox
        
                if tongue is not None:
                    for fly in self.flies:
                        if fly.is_alive and tongue.colliderect(fly.hitbox):
                            fly.is_alive = False
                            self.scores[frog] += 1
        
            self.flies = [fly for fly in self.flies if fly.is_alive]
        
            self.sky_t += dt
        
            if self.sky_t >= self.sky_interval:
                self.sky_t -= self.sky_interval
                self.sky_index += 1
        
                if self.sky_index >= len(SKY_COLORS):
                    break

            # 3. Draw the frame
            self.screen.fill(SKY_COLORS[self.sky_index])
        
            pygame.draw.rect(self.screen, COLORS["water"], (self.water_x, self.water_y, self.water_width, self.water_height))
            pygame.draw.rect(self.screen, COLORS["grass"], (self.grass_x, self.grass_y, self.grass_width, self.grass_height))
        
            pygame.draw.ellipse(self.screen, COLORS["grass"], (self.left_lily_x, self.lily_y, self.lily_width, self.lily_height))
            pygame.draw.ellipse(self.screen, COLORS["grass"], (self.right_lily_x, self.lily_y, self.lily_width, self.lily_height))
        
            for fly in self.flies:
                fly.draw(self.screen)
        
            for frog in self.frogs:
                frog.draw(self.screen)
        
            pygame.draw.rect(self.screen, (0, 0, 0), (self.score_bar_x, self.score_bar_y, self.score_bar_width, self.score_bar_height))
        
            score1_text = self.score_font.render(f"{self.scores[self.frog1]:03d}", True, self.frog1.color)
            score2_text = self.score_font.render(f"{self.scores[self.frog2]:03d}", True, self.frog2.color)
            
            self.screen.blit(
                score1_text,
                score1_text.get_rect(center=(self.left_score_x, self.score_y))
            )
        
            self.screen.blit(
                score2_text,
                score2_text.get_rect(center=(self.right_score_x, self.score_y))
            )
        
            pygame.display.flip()

    def run(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        score_font_size = 32
        self.score_font = pygame.font.Font(None, score_font_size)

        self.game_loop()

        if self.running:
            end_font = pygame.font.Font(None, 80)
            end_text = end_font.render("The End", True, (255, 255, 255))

            end_rect = end_text.get_rect(
                center=(WIDTH / 2, HEIGHT / 2)
            )

            self.screen.blit(end_text, end_rect)
            pygame.display.flip()

            while self.running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False

                self.clock.tick(60)

        pygame.quit()
