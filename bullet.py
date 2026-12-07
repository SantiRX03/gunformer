import pygame
import math
import random
from Particles import Particle
#I fucking hate tutorial hell
class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle):
        super().__init__()
        #draws the bullet
        self.image = pygame.Surface((10, 5))
        self.image.fill((255, 223, 0))

        # rotates the bullet
        self.image = pygame.transform.rotate(self.image, -angle)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        self.speed = 15
        rad = math.radians(angle)
        self.dx = math.cos(rad) * self.speed
        self.dy = math.sin(rad) * self.speed

        self.spawn_time = pygame.time.get_ticks()
        self.lifetime = 1500


    def update(self):
        #bullet movement
        self.rect.x += self.dx
        self.rect.y += self.dy

        if pygame.time.get_ticks() - self.spawn_time > self.lifetime:
            self.kill()

class Meleeslash(pygame.sprite.Sprite):
    def __init__(self, player, color):
        super().__init__()
        self.player = player
        self.angle = player.angle

        base_surface = pygame.Surface((75, 85), pygame.SRCALPHA)

        pygame.draw.arc(base_surface, color, (0, 0, 75, 85), -1.3, 1.3, 7)

        self.image = pygame.transform.rotate(base_surface, -self.angle)
        self.rect = self.image.get_rect()

        self.spawn_time = pygame.time.get_ticks()
        self.lifetime = 120
        self.is_melee = True
        self.has_hit = False

        self.update_position()

    def update_position(self):
        rad = math.radians(self.angle)
        offset_x = math.cos(rad) * 55
        offset_y = math.sin(rad) * 55

        self.rect.center = (self.player.rect.centerx + offset_x, self.player.rect.centery + offset_y)

    def update(self):
        self.update_position()
        if pygame.time.get_ticks() - self.spawn_time > self.lifetime:
            self.kill()


class ExplosiveProjectile(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, proj_type = "grenade"):
        super().__init__()
        self.proj_type = proj_type
        self.image = pygame.Surface((14, 14), pygame.SRCALPHA)

        if self.proj_type == "grenade":
            pygame.draw.circle(self.image, (100, 255, 100), (7, 7), 7)
            self.speed = 11
            self.fuse_time = 1800
        else:
            pygame.draw.circle(self.image, (255, 120, 0), (0, 2, 16, 10))
            self.image = pygame.transform.rotate(self.image, -angle)
            self.speed = 16
            self.fuse_time = 3000

        self.rect = self.image.get_rect(center = (x, y))
        rad = math.radians(angle)
        self.dx = math.cos(rad) * self.speed
        self.dy = math.sin(rad) * self.speed
        self.spawn_time = pygame.time.get_ticks()
        self.is_explosive = True

    def update(self, platform_group = None):
        if self.proj_type == "grenade":
            self.dy += 0.45
            self.rect.x += self.dx
            if platform_group and pygame.sprite.spritecollide(self, platform_group, False):
                self.dx *= -0.6
                self.rect.x += self.dx

            self.rect.y += self.dy
            if platform_group and pygame.sprite.spritecollide(self, platform_group, False):
                self.dy *= -0.55
                self.dx *= 0.85
                self.rect.y += self.dy

        else:
            self.rect.x += self.dx
            self.rect.y += self.dy

    def detonate(self, enemy_group, particle_group, score, player):
        for _ in range(35):
            spark = Particle(self.rect.centerx, self.rect.centery)
            spark.image.fill(random.choice([(255, 100, 0), (255, 220, 0), (255, 50, 50)]))
            spark.velocity_x = random.uniform(-9, 9)
            spark.velocity_y = random.uniform(-9, 9)
            spark.lifetime = random.randint(25, 45)
            particle_group.add(spark)
            player.shake_request = (14, 10)

        blast_radius = 100
        damage = 250 if self.proj_type == "bazooka" else 180

        for enemy in enemy_group:
            dist = math.hypot(self.rect.centerx - enemy.rect.centerx, self.rect.centery - enemy.rect.centery)
            if dist <= blast_radius:
                enemy.health -= damage
                if enemy.health <= 0:
                    score += 100

        self.kill()
        return score
    
class HammerProjectile(pygame.sprite.Sprite):
    def __init__(self, x, y, angle):
        super().__init__()
        self.proj_type = random.choice(["mini_hammer", "shell"])
        self.damage = 30000
        self.is_hammer_proj = True

        if self.proj_type == "mini_hammer":
            raw_img = pygame.image.load("assests/Weapon/Hammer/0.png").convert_alpha()
            self.base_image = pygame.transform.scale(raw_img, (24, 24))
            self.speed = 10

            rad = math.radians(angle)
            self.dx = math.cos(rad) * self.speed
            self.dy = (math.sin(rad) * self.speed) -10.5
            self.angle = 0
        else:
            surf = pygame.Surface((22, 16), pygame.SRCALPHA)
            pygame.draw.ellipse(surf, (40, 220, 60), (0, 0, 22, 16))
            pygame.draw.ellipse(surf, (255, 255, 255), (0, 0, 22, 16), 2)
            self.base_image = surf
            self.speed = 16

            rad = math.radians(angle)
            self.dx = math.cos(rad) * self.speed
            self.dy = math.sin(rad) * self.speed

        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center = (x, y))
        self.spawn_time = pygame.time.get_ticks()

    def update(self):
        if self.proj_type == "mini_hammer":
            self.dy += 0.45
            self.angle = (self.angle + 18) % 360
            old_center = self.rect.center
            self.image = pygame.transform.rotate(self.base_image, self.angle)
            self.rect = self.image.get_rect(center = old_center)

        self.rect.x += self.dx
        self.rect.y += self.dy

        if pygame.time.get_ticks() - self.spawn_time > 3000:
            self.kill()