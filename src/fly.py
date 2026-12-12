import pygame
import random
import math

class Fly:
    def __init__(self, rng: random.Random, start_x, end_x, start_y, end_y):
        self.rng = rng

        self.width = 10
        self.height = 10

        self.start_x = start_x
        self.end_x = end_x
        self.start_y = start_y
        self.end_y = end_y

        self.color = (20, 20, 24)
        self.outline_color = (232, 232, 232)

        self.amplitude = self.rng.uniform(15, (self.end_y - self.start_y) / 2)
        self.center_y = self.rng.uniform(
            self.start_y + self.amplitude,
            self.end_y - self.amplitude
        )

        self.phase = self.rng.uniform(0, 2 * math.pi)
        self.frequency = self.rng.uniform(1, 3)

        self.t = 0
        self.duration = self.rng.uniform(3, 7)

        self.x = self.start_x
        self.y = self.sinusoidal()

        self.is_alive = True

    @property
    def hitbox(self):
        return pygame.Rect(
            self.x, self.y, self.width, self.height
        )

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.hitbox)
        pygame.draw.rect(screen, self.outline_color, self.hitbox, 1)

    def sinusoidal(self):
        return self.center_y + self.amplitude * math.sin(
            2 * math.pi * self.frequency * self.t + self.phase
        )

    def update(self, dt):
        self.t = min(self.t + dt / self.duration, 1)
        self.x = self.start_x + (self.end_x - self.start_x) * self.t
        self.y = self.sinusoidal()

        if self.t >= 1:
            self.is_alive = False
