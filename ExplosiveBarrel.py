import pygame
import random
import math
from Particles import Particle

class ExplosiveBarrel(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((28))

        self.image.fill((45, 10, 15))
        pygame.draw.rect(self.image, (255, 40, 40), (0, 0, 28, 38), 3)
        pygame.draw.line(self.image, (255, 200, 0), (4, 12), (24, 12), 2)
        pygame.draw.line(self.image, (255, 200, 0), (4, 26), (24, 26), 2)

        self.rect = self.image.get_rect(topleft = (x, y))

    def detonate(self, player, enemy_group, particle_group, register_combo_func):
        player.shake_request = (18, 13)

        for _ in range(50):
            spark = Particle(self.rect.centerx, self.rect.centery)
            size = random.randint(5, 10)
            spark.image = pygame.Surface((size, size))
            spark.image.fill(random.choice([(255, 60, 0), (255, 220, 0), (255, 255, 255)]))
            spark.velocity_x = random.uniform(-12, 12)
            spark.velocity_y = random.uniform(-12, 12)
            particle_group.add(spark)

        for enemy in enemy_group:
            dist = math.hypot(self.rect.centerx - enemy.rect.centerx, self.rect.centery - self.rect.centery)
            if dist <= 200:
                if hasattr(enemy, "allow_damage"):
                    enemy.allow_damage = True
                enemy.health -= 300
                if enemy.health <= 0 and not getattr(enemy, "counted_kill", False):
                    enemy.counted_kill = True
                    register_combo_func(150)

        dist_player = math.hypot(self.rect.centerx - self.rect.centerx, self.rect.centery - self.rect.centery)
        if dist_player < 110 and player.alive and not player.is_rolling and not player.invulnerable:
            if player.has_shield:
                player.break_shield(particle_group)
            else:
                player.explode(particle_group)

        self.kill()