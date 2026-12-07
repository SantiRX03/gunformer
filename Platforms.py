import pygame
import random
from Particles import Particle

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, image_path = None, color =None):
        super().__init__()

        if image_path:
            original_image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(original_image, (width, height))

        
            if color:
                tint_surface = pygame.Surface((width, height), pygame.SRCALPHA)
                tint_surface.fill(color)
                self.image.blit(tint_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        
        else:
            self.image = pygame.Surface((width, height))
            self.image.fill(color if color else (0, 0, 0))

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class FragilePlatform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, image_path, color):
        super().__init__()
        raw_img = pygame.image.load(image_path).convert_alpha()
        self.base_image = pygame.transform.scale(raw_img, (width, height))
        self.image = self.base_image.copy()
        self.color = color

        self.apply_tint(self.color)
        self.rect = self.image.get_rect(topleft = (x, y))

        self.triggered = False
        self.trigger_time = 0
        self.duration = 3000
        self.is_fragile = True

    def apply_tint(self, tint_color):
        tinted = self.base_image.copy()
        tint_surface = pygame.Surface(tinted.get_size(), pygame.SRCALPHA)
        tint_surface.fill(tint_color)
        tint_surface.blit(tinted, (0, 0), special_flags = pygame.BLEND_RGBA_MULT)
        tinted.blit(tint_surface, (0, 0), special_flags = pygame.BLEND_RGBA_ADD)
        self.image = tinted

    def trigger(self):
        if not self.triggered:
            self.triggered = True
            self.trigger_time = pygame.time.get_ticks()

    def update(self, particle_group):
        if self.triggered:
            elapsed = pygame.time.get_ticks() - self.trigger_time

            if (elapsed // 100) % 2 == 0:
                self.apply_tint(self.color)

            else:
                self.apply_tint(self.color)


            if elapsed >= self.duration:
                from Particles import Particle
                for _ in range(18):
                    px = random.randint(self.rect.left, self.rect.right)
                    py = random.randint(self.rect.top, self.rect.bottom)
                    spark = Particle(px, py)
                    spark.image.fill(self.color)
                    spark.velocity_x = random.uniform(-3, 3)
                    spark.velocity_y = random.uniform(-2, 4)
                    particle_group.add(spark)

                self.kill()

class JumpPad(pygame.sprite.Sprite):
    def __init__(self, x, y, width = 60, height = 16):
        super().__init__()
        self.width = width
        self.height = height
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)

        self.image.fill((15, 30, 40))
        pygame.draw.rect(self.image, (0, 255, 255), (0, 0, width, height), 3)
        pygame.draw.line(self.image, (255, 255, 255), (10, height // 2), (width - 10, height // 2), 2)

        self.rect = self.image.get_rect(topleft = (x, y))
        self.bounce_force = -20.0
        self.is_jumppad = True

        self.max_uses = 4
        self.uses_left = 4
        self.broken = False
        self.break_time = 0
        self.respawn_time = 7000

        self.draw_pad()
    def draw_pad(self):
        self.image.fill((0, 0, 0, 0))

        if self.broken:
            pygame.draw.rect(self.image, (60, 80, 90, 100), (0, 0, self.width, self.height))
            return

        if self.uses_left >= 3:
            border_color = (0, 255, 255)
        elif self.uses_left == 2:
            border_color = (255, 215, 0)
        else:
            border_color = (255, 60, 60)

        self.image.fill((15, 30, 40))
        pygame.draw.rect(self.image, border_color, (0, 0, self.width, self.height), 3)

        bar_w = (self.width - 16) // self.max_uses
        for i in range(self.uses_left):
            bx = 8 + i * bar_w
            pygame.draw.rect(self.image, (255, 255, 255), (bx, 4, bar_w - 4, self.height - 10))

    def use_pad(self, particle_group = None):
        if self.broken:
            return False

        self.uses_left -= 1

        if self.uses_left <= 0:
            self.broken = True
            self.break_time = pygame.time.get_ticks()

            if particle_group is not None:
                for _ in range(15):
                    spark = Particle(self.rect.centerx, self.rect.centery)
                    spark.image.fill((0, 255, 255))
                    spark.velocity_x = random.uniform(-4, 4)
                    spark.velocity_y = random.uniform(-5, -1)
                    particle_group.add(spark)

        self.draw_pad()
        return True
                

    def update(self, *args):
        if self.broken:
            if pygame.time.get_ticks() - self.break_time >= self.respawn_time:
                self.broken = False
                self.uses_left = self.max_uses
                self.draw_pad()

class MovingPlatform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, image_path, color, move_x = 0, move_y = 0, range_dist = 100):
        super().__init__()
        raw_img = pygame.image.load(image_path).convert_alpha()
        self.base_image = pygame.transform.scale(raw_img, (width, height))
        self.image = self.base_image.copy()
        self.color = color

        tint = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
        tint.fill(color)
        tint.blit(self.image, (0, 0), special_flags = pygame.BLEND_RGBA_MULT)
        self.image.blit(tint, (0, 0), special_flags = pygame.BLEND_RGBA_ADD)

        self.rect = self.image.get_rect(topleft = (x, y))
        self.move_x = move_x
        self.move_y = move_y
        self.range_dist = range_dist
        self.traveled = 0
        self.direction = 1
        self.dx = 0
        self.dy = 0
        self.is_moving = True

    def update(self, *args):
        self.dx = self.move_x * self.direction
        self.dy = self.move_y * self.direction

        self.rect.x += self.dx
        self.rect.y += self.dy
        self.traveled += abs(self.dx) + abs(self.dy)

        if self.traveled >= self.range_dist:
            self.direction *= -1
            self.traveled = 0