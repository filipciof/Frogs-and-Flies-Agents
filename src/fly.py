import pygame
import random
import math

class Fly:
    def __init__(self, start_x, end_x, start_y, end_y):
        self.width = 10
        self.height = 10

        self.start_x = start_x
        self.end_x = end_x
        self.start_y = start_y
        self.end_y = end_y

        self.amplitude = random.uniform(15, (self.end_y - self.start_y) / 2)
        self.center_y = random.uniform(
            self.start_y + self.amplitude,
            self.end_y - self.amplitude
        )

        self.phase = random.uniform(0, 2 * math.pi)
        self.frequency = random.uniform(1, 3)

        self.t = 0
        self.duration = 5

    def draw(self, screen):
        pygame.draw.rect(screen, (0, 0, 0), (self.x, self.y, self.width, self.height))

    def sinusoidal(self):
        return self.center_y + self.amplitude * math.sin(
            2 * math.pi * self.frequency * self.t + self.phase
        )

    def update(self, dt):
        self.t = min(self.t + dt / self.duration, 1)
        self.x = self.start_x + (self.end_x - self.start_x) * self.t
        self.y = self.sinusoidal()

        if self.t >= 1:
            self.t = 0
    
            self.amplitude = random.uniform(
                15, (self.end_y - self.start_y) / 2
            )
    
            self.center_y = random.uniform(
                self.start_y + self.amplitude,
                self.end_y - self.amplitude
            )
    
            self.phase = random.uniform(0, 2 * math.pi)
            self.frequency = random.uniform(1, 3)
