import pygame
import random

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
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)

        self.image.fill((15, 30, 40))
        pygame.draw.rect(self.image, (0, 255, 255), (0, 0, width, height), 3)
        pygame.draw.line(self.image, (255, 255, 255), (10, height // 2), (width - 10, height // 2), 2)

        self.rect = self.image.get_rect(topleft = (x, y))
        self.bounce_force = -20.0
        self.is_jumppad = True

    def update(self, *args):
        pass