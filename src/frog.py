import pygame

LEFT = 0
RIGHT = 1

class Frog:
    def __init__(self, left_x, right_x, init_y, color):
        self.side = LEFT

        self.width = 30
        self.height = 20

        self.left_x = left_x
        self.right_x = right_x
        self.init_y = init_y

        self.x = self.left_x
        self.y = self.init_y

        self.is_jumping = False
        self.jump_t = 0

        self.jump_height = 300
        self.jump_duration = 1

        self.color = color
        self.outline_color = (24, 24, 28)

        self.eye_width = 5
        self.eye_height = 5

        self.is_tongue_out = False
        self.tongue_t = 0

        self.tongue_duration = 0.3
        self.tongue_max_length = 25
        self.tongue_length = 0
        self.tongue_width = 4

    @property
    def hitbox(self):
        return pygame.Rect(
            self.x, self.y, self.width, self.height
        )

    @property
    def tongue_hitbox(self):
        length = int(self.tongue_length)

        if not self.is_tongue_out or length <= 0:
            return None

        body = self.hitbox

        if self.side == LEFT:
            x = body.right
        else:
            x = body.left - length

        y = body.top + int(body.height * 0.65)

        return pygame.Rect(x, y, length, self.tongue_width)
        
    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.hitbox)
        pygame.draw.rect(screen, self.outline_color, self.hitbox, 1)

        if self.side == LEFT:
            x = self.x + self.width * 0.8 - self.eye_width

        elif self.side == RIGHT:
            x = self.x + self.width * 0.2

        y = self.y + self.height * 0.2

        pygame.draw.rect(screen, (0, 0, 0), (x, y, self.eye_width, self.eye_height))

        tongue = self.tongue_hitbox

        if tongue is not None:
            pygame.draw.rect(screen, self.color, tongue)

    def get_jump_position(self):
        return self.init_y - 4 * self.jump_height * self.jump_t * (1 - self.jump_t)

    def update(self, dt):
        if self.is_jumping:
            self.jump_t = min(self.jump_t + dt / self.jump_duration, 1)

            if self.side == LEFT:
                start_x = self.left_x
                end_x = self.right_x
            else:
                start_x = self.right_x
                end_x = self.left_x

            self.x = start_x + (end_x - start_x) * self.jump_t
            self.y = self.get_jump_position()

            if self.jump_t >= 1:
                self.is_jumping = False
                self.side = RIGHT if self.side == LEFT else LEFT

        if self.is_tongue_out:
            self.tongue_t = min(
                self.tongue_t + dt / self.tongue_duration, 1
            )

            self.tongue_length = (
                self.tongue_max_length
                * (1 - abs(2 * self.tongue_t - 1))
            )

            if self.tongue_t >= 1:
                self.is_tongue_out = False
                self.tongue_length = 0
