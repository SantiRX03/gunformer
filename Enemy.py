import pygame
import math
import random
from Player import GRAVITY
from Particles import Particle

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, color):
        super().__init__()
        self.image = pygame.image.load("assests/Enemy/Idle/0.png").convert_alpha()

        tint_surface = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
        tint_surface.fill(color)
        self.image.blit(tint_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.vel_y = 0
        self.in_air = True

        self.max_health = 100
        self.health = 100

        self.enemy_type = random.choice(['melee', 'ranged'])
        self.speed = 1.5 if self.enemy_type == 'melee' else 0

        self.shoot_cooldown = 1900
        self.last_shot = pygame.time.get_ticks()

    def draw_health_bar(self, screen):
        if self.health > 0:
            pygame.draw.rect(screen, (255, 0, 0), (self.rect.x, self.rect.y - 10, 40, 5))
            health_width = int(40 * (self.health / self.max_health))
            pygame.draw.rect(screen, (0, 255, 0), (self.rect.x, self.rect.y - 10, health_width, 5))

    def update(self, player, enemy_bullet_group, platform_group, current_enemy_color):
        if self.health <= 0:
            self.kill()
            return
        tint_surface = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
        tint_surface.fill(current_enemy_color)

        # reloading the image
        self.image = pygame.image.load("assests/Enemy/Idle/0.png").convert_alpha()
        self.image.blit(tint_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        dx = 0
        dy = 0

        dist_x = player.rect.centerx - self.rect.centerx
        dist_y = player.rect.centery - self.rect.centery
        distance = math.hypot(dist_x, dist_y)

        if self.enemy_type == 'melee' and distance < 300:
            if dist_x > 5:
                sensor_x = self.rect.right + 10
                sensor_y = self.rect.bottom + 5

                theres_floor = any(plat.rect.collidepoint(sensor_x, sensor_y) for plat in platform_group)
                if theres_floor:
                    self.rect.x += self.speed
            elif dist_x < 0:
                sensor_x = self.rect.left - 10
                sensor_y = self.rect.bottom + 5

                theres_floor = any(plat.rect.collidepoint(sensor_x, sensor_y) for plat in platform_group)
                if theres_floor:
                    self.rect.x -= self.speed

        elif self.enemy_type == 'ranged' and distance < 600:
            current_time = pygame.time.get_ticks()
            if 0 < self.rect.x < 1000:
                if current_time - self.last_shot > self.shoot_cooldown:
                    angle = math.degrees(math.atan2(dist_y, dist_x))
                    projectile = EnemyBullet(self.rect.centerx, self.rect.centery, angle, (255, 0, 0))
                    enemy_bullet_group.add(projectile)

                    self.last_shot = current_time

        self.vel_y += GRAVITY
        if self.vel_y > 10:
            self.vel_y = 10
        dy += self.vel_y

        self.rect.x += dx
        for platform in platform_group:
            if self.rect.colliderect(platform.rect):
                if dx > 0:
                    self.rect.right = platform.rect.left
                if dx < 0:
                    self.rect.left = platform.rect.right

        self.rect.y += dy
        self.in_air = True

        for platform in platform_group:
            if self.rect.colliderect(platform.rect):
                if self.vel_y > 0:
                    self.rect.bottom = platform.rect.top
                    self.vel_y = 0
                    self.in_air = False
                elif self.vel_y < 0:
                    self.rect.top = platform.rect.bottom
                    self.vel_y = 0
class FlyingEnemy(pygame.sprite.Sprite):
    def __init__(self, x, y, color, custom_health = 75):
        super().__init__()
        raw_img = pygame.image.load("assests/Enemy/Idle/0.png").convert_alpha()
        self.base_image = pygame.transform.scale(raw_img, (34, 24))
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(topleft = (x, y))

        self.max_health = custom_health
        self.health = custom_health
        self.speed = 1.5
        self.start_y = y
        self.hover_offset = random.uniform(0, 6.28)

        self.shoot_cooldown = 2100
        self.last_shot = pygame.time.get_ticks()

    def draw_health_bar(self, screen):
        if self.health > 0:
            pygame.draw.rect(screen, (255, 0, 0), (self.rect.x, self.rect.y - 8, self.rect.width, 4))
            w = int(self.rect.width * (self.health / self.max_health))
            pygame.draw.rect(screen, (0, 255, 0), (self.rect.x, self.rect.y - 8, w, 4))

    def update(self, player, enemy_bullet_group, platform_group, current_color):
        if self.health <= 0:
            self.kill()
            return

        tint = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
        tint.fill(current_color)
        self.image = self.base_image.copy()
        self.image.blit(tint, (0, 0), special_flags = pygame.BLEND_RGBA_MULT)

        dist_x = player.rect.centerx - self.rect.centerx
        dist_y = player.rect.centery - self.rect.centery
        distance = math.hypot(dist_x, dist_y)

        if 120 < abs(dist_x) < 500:
            self.rect.x += self.speed if dist_x > 0 else -self.speed

        time_sec = pygame.time.get_ticks() / 350.0
        self.rect.y = self.start_y + int(math.sin(time_sec + self.hover_offset) * 18)

        if 0 < self.rect.x < 1000 and distance < 450:
            current_time = pygame.time.get_ticks()
            if current_time - self.last_shot > self.shoot_cooldown:
                angle = math.degrees(math.atan2(dist_y, dist_x))
                proj = EnemyBullet(self.rect.centerx, self.rect.centery, angle, (255, 0, 0))
                proj.speed = 4
                enemy_bullet_group.add(proj)
                self.last_shot = current_time
class ShieldEnemy(pygame.sprite.Sprite):
    def __init__(self, x, y, color):
        super().__init__()
        raw_img = pygame.image.load("assests/Enemy/Idle/0.png").convert_alpha()
        self.base_image = pygame.transform.scale(raw_img, (44, 44))
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(topleft = (x, y))

        self.max_health = 100
        self.health = 100
        self.speed = 1.2
        self.vel_y = 0
        self.direction = -1
        self.is_shielded = True

        self.fuse_duration = random.randint(7000, 15000)
        self.spawn_time = None

    def draw_health_bar(self, screen):
        if self.health > 0:
            pygame.draw.rect(screen, (255, 0, 0), (self.rect.x, self.rect.y - 12, self.rect.width, 4))
            w = int(self.rect.width * (self.health / self.max_health))
            pygame.draw.rect(screen, (0, 255, 0), (self.rect.x, self.rect.y - 12, w, 4))

            if self.spawn_time is not None:
                elapsed = pygame.time.get_ticks() - self.spawn_time
                ratio = max(0.0, 1.0 - (elapsed / self.fuse_duration))
                pygame.draw.rect(screen, (255, 200, 0), (self.rect.x, self.rect.y - 6, int(self.rect.width * ratio), 3))

    def detonate(self, player, particle_group):
        for _ in range(35):
            spark = Particle(self.rect.centerx, self.rect.centery)
            size = random.randint(6, 12)
            spark.image = pygame.Surface((size, size))
            spark.image.fill(random.choice([255, 100, 0, (255, 255, 0), (255, 0, 0)]))
            spark.velocity_x = random.uniform(-8, 8)
            spark.velocity_y = random.uniform(-8, 8)
            spark.lifetime = random.randint(30, 50)
            particle_group.add(spark)
            player.shake_request = (14, 10)

        dist = math.hypot(player.rect.centerx - self.rect.centerx, player.rect.centery - self.rect.centery)
        if dist < 140 and player.alive and not player.invulnerable and not player.is_rolling:
            player.has_shield = False
            player.invulnerable = False
            player.explode(particle_group)

        self.kill()

    def update(self, player, enemy_bullet_group, platform_group, current_color):
        if self.health <= 0:
            self.kill()
            return

        current_time = pygame.time.get_ticks()

        if self.spawn_time is None and 0 < self.rect.x < 1000:
            self.spawn_time = current_time

        if self.spawn_time is not None:
            elapsed = current_time - self.spawn_time
            if elapsed >= self.fuse_duration:
                self.detonate(player, player.particle_group_ref)
                return

        tint = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
        tint.fill(current_color)
        self.image = self.base_image.copy()
        self.image.blit(tint, (0, 0), special_flags = pygame.BLEND_RGBA_MULT)

        if self.spawn_time is not None and (self.fuse_duration - (current_time - self.spawn_time)) < 2000:
            if (current_time // 100) % 2 == 0:
                self.image.fill((255, 255, 255), special_flags=pygame.BLEND_RGBA_ADD)

        self.direction = 1 if player.rect.centerx > self.rect.centerx else -1
        shield_x = self.rect.width - 6 if self.direction == 1 else 0
        pygame.draw.rect(self.image, (0, 255, 255), (shield_x, 2, 6, self.rect.height - 4))

        dx = 0
        dist_x = player.rect.centerx - self.rect.centerx
        if abs(dist_x) < 15:
            sensor_x = self.rect.centerx + 10 if self.direction == 1 else self.rect.left - 10
            sensor_y = self.rect.bottom + 5
            if any(plat.rect.collidepoint(sensor_x, sensor_y) for plat in platform_group):
                dx =  self.speed * self.direction

        self.vel_y += GRAVITY
        if self.vel_y > 10:
            self.vel_y = 10

        self.rect.x += dx
        self.rect.y += self.vel_y
        for plat in platform_group:
            if self.rect.colliderect(plat.rect) and self.vel_y > 0:
                self.rect.bottom = plat.rect.top
                self.vel_y = 0

class LaserEnemy(pygame.sprite.Sprite):
    def __init__(self, x, y, color, custom_health = 80):
        super().__init__()
        raw_img = pygame.image.load("assests/Enemy/Idle/0.png").convert_alpha()
        self.base_image = pygame.transform.scale(raw_img, (38, 46))
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(topleft = (x, y))

        self.max_health = custom_health
        self.health = custom_health
        self.vel_y = 0

        self.state = "cooldown"
        self.state_timer = pygame.time.get_ticks()
        self.aim_duration = 1500
        self.cooldown_duration = 2500
        self.locked_target = (0, 0)

    def draw_health_bar(self, screen):
        if self.health > 0:
            pygame.draw.rect(screen, (255, 0, 0), (self.rect.x, self.rect.y - 10, self.rect.width, 4))
            w = int(self.rect.width * (self.health / self.max_health))
            pygame.draw.rect(screen, (0, 255, 0), (self.rect.x, self.rect.y - 10, w, 4))

        if self.state == "aiming":
            elapsed = pygame.time.get_ticks() - self.state_timer
            if (self.aim_duration - elapsed) > 400 or (elapsed // 50) % 2 == 0:
                pygame.draw.line(screen, (255, 30, 30), self.rect.center, self.locked_target, 2)

    def update(self, player, enemy_bullet_group, platform_group, current_color):
        if self.health <= 0:
            self.kill()
            return

        tint = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
        tint.fill(current_color)
        self.image = self.base_image.copy()
        self.image.blit(tint, (0, 0), special_flags = pygame.BLEND_RGBA_MULT)

        current_time = pygame.time.get_ticks()

        if 0 < self.rect.x < 1000:
            if self.state == "cooldown":
                if current_time - self.state_timer > self.cooldown_duration:
                    self.state = "aiming"
                    self.state_timer = current_time

            elif self.state == "aiming":
                elapsed = current_time - self.state_timer
                if elapsed < 1000:
                    self.locked_target = player.rect.center

                if elapsed >= self.aim_duration:
                    dist_x = self.locked_target[0] - self.rect.centerx
                    dist_y = self.locked_target[1] - self.rect.centery
                    angle = math.degrees(math.atan2(dist_y, dist_x))

                    proj = EnemyBullet(self.rect.centerx, self.rect.centery, angle, (255, 50, 50))
                    proj.speed = 18
                    enemy_bullet_group.add(proj)

                    self.state = "cooldown"
                    self.state_timer = current_time

        self.vel_y += GRAVITY
        if self.vel_y > 10:
            self.vel_y = 10
        self.rect.y += self.vel_y
        for plat in platform_group:
            if self.rect.colliderect(plat.rect) and self.vel_y > 0:
                self.rect.bottom = plat.rect.top
                self.vel_y = 0

class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, color):
        super().__init__()
        self.image = pygame.Surface((10, 5))
        self.image.fill(color)
        self.image = pygame.transform.rotate(self.image, -angle)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        self.speed = 5
        rad = math.radians(angle)
        self.velocity_x = math.cos(rad) * self.speed
        self.velocity_y = math.sin(rad) * self.speed
        self.spawn_time = pygame.time.get_ticks()

    def update(self, player):
        time_factor = 0.1 if player.time_stopped else 1.0
        self.rect.x += self.velocity_x * time_factor
        self.rect.y += self.velocity_y * time_factor
        if player.time_stopped:
            self.spawn_time += pygame.time.get_ticks() - self.spawn_time
        if pygame.time.get_ticks() - self.spawn_time > 2000:
            self.kill()

class Boss(pygame.sprite.Sprite):
    def __init__(self, x, y, color):
        super().__init__()
        raw_img = pygame.image.load("assests/Enemy/Idle/0.png").convert_alpha()
        self.base_image = pygame.transform.scale(raw_img, (raw_img.get_width() * 4, raw_img.get_height() * 4))
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(topleft = (x,y))

        self.max_health = 1500
        self.health = 1500
        self.vel_y = 0
        self.speed = 3.5
        self.direction = -1
        self.is_boss = True


        self.attack_timer = pygame.time.get_ticks()
        self.attack_cooldown = 2200
        self.state = "idle"
    def draw_health_bar(self, screen):
        if self.health > 0:
            bar_w = 500
            bar_h = 20
            x = (screen.get_width() // 2) - (bar_w // 2)
            y = 70
            pygame.draw.rect(screen, (50, 0, 0), (x, y, bar_w, bar_h))
            fill_w = int(bar_w * (self.health / self.max_health))
            pygame.draw.rect(screen, (50, 0, 0), (x, y, bar_w, bar_h))
            pygame.draw.rect(screen, (255, 50, 50), (x, y, fill_w, bar_h))

    def update(self, player, enemy_bullet_group, platform_group, current_color):
        if self.health <= 0:
            self.kill()
            return

        tint = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
        tint.fill(current_color)
        self.image = self.base_image.copy()
        self.image.blit(tint, (0, 0), special_flags = pygame.BLEND_RGBA_MULT)

        current_time = pygame.time.get_ticks()
        dx = 0

        if self.state == "idle" and current_time - self.attack_timer > self.attack_cooldown:
            self.state = random.choice(["charge", "fan_shot"])
            self.attack_timer = current_time
            self.direction = 1 if player.rect.centerx > self.rect.centerx else -1

        if self.state == "charge":
            dx = self.speed * 2.5 * self.direction
            if current_time - self.attack_timer > 900:
                self.state = "idle"
                self.attack_timer = current_time

        elif self.state == "fan_shot":
            dist_x = player.rect.centerx - self.rect.centerx
            dist_y = player.rect.centery - self.rect.centery
            base_angle = math.degrees(math.atan2(dist_y, dist_x))

            for offset in [-20, -10, 0, 10, 20]:
                proj = EnemyBullet(self.rect.centerx, self.rect.centery, base_angle + offset, current_color)
                proj.speed = 5
                enemy_bullet_group.add(proj)

            self.state = "idle"
            self.attack_timer = current_time

        self.vel_y += GRAVITY
        if self.vel_y > 10:
            self.vel_y = 10

        self.rect.x += dx

        if self.rect.left < 50:
            self.rect.left = 50
        if self.rect.right > 950:
            self.rect.right = 950

        self.rect.y += self.vel_y
        for plat in platform_group:
            if self.rect.colliderect(plat.rect) and self.vel_y > 0:
                self.rect.bottom = plat.rect.top
                self.vel_y = 0