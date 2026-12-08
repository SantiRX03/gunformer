import pygame
import random
import math
from Particles import Particle
from FloatingText import FloatingText

class AmmoCrate(pygame.sprite.Sprite):
    def __init__(self, x, y, color, is_floating = False, image_path = "assests/Crate/0.png"):
        super().__init__()

        raw_image = pygame.image.load(image_path).convert_alpha()
        
        self.base_image = pygame.transform.scale(raw_image, (36, 36))
        self.image = self.base_image.copy()
        self.color = color

        self.is_floating = is_floating
        self.angle = random.randint(0, 360)
        self.rotation_speed = 1.5
        self.start_y = y
        self.float_offset = random.uniform(0, 6.28)

        self.apply_tint()

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def apply_tint(self):
        tinted = self.base_image.copy()

        tint_surface = pygame.Surface(tinted.get_size(), pygame.SRCALPHA)
        tint_surface.fill(self.color)

        tint_surface.blit(tinted, (0, 0), special_flags = pygame.BLEND_RGBA_MULT)
        tinted.blit(tint_surface, (0, 0), special_flags = pygame.BLEND_RGBA_ADD)
        if self.is_floating:
            tinted = pygame.transform.rotate(tinted, self.angle)

        else:
            self.image = tinted

    def update(self, current_color):
        self.color = current_color
        if self.is_floating:
            self.angle = (self.angle + self.rotation_speed) % 360

            old_center = self.rect.center
            self.apply_tint()
            self.rect = self.image.get_rect(center = old_center)

            time_sec = pygame.time.get_ticks() / 300.0
            self.rect.centery = self.start_y + int(math.sin(time_sec + self.float_offset) * 8)
        else:
            self.apply_tint()

    def break_crate(self, player, particle_group, text_group):

        ammo_gained = random.randint(4, 10)
        player.reserve_ammo += ammo_gained

        if random.random() < 0.15:
            possible_weapons = ["sniper", "shotgun", "minigun", "grenade_launcher", "bazooka"]
            found_weapon = random.choice(possible_weapons)
            clean_name = found_weapon.replace("_", " ").upper()

            if found_weapon in ["minigun", "grenade_launcher", "bazooka"]:
                player.heavy_weapon = found_weapon
                message = f"SPECIAL WEAPON: {clean_name}"
            else:
                if found_weapon not in player.unlocked_weapons:
                    player.unlocked_weapons.append(found_weapon)
                    message = f"UNLOCKED: {clean_name}"
                else:
                    player.reserve_ammo += 12
                    message = f"+{ammo_gained + 12} AMMO"

            player.change_weapon(found_weapon)

            advice = FloatingText(self.rect.centerx, self.rect.top - 10, message, (255, 215, 0))
            text_group.add(advice)

            for _ in range(25):
                spark = Particle(self.rect.centerx, self.rect.centery)
                spark.image.fill((255, 215, 0))
                spark.velocity_x = random.uniform(-7, 7)
                spark.velocity_y = random.uniform(-8, -2)
                particle_group.add(spark)
        elif not player.has_shield and random.random() < 0.05:
            player.has_shield = True
            text_group.add(FloatingText(self.rect.centerx, self.rect.top - 35, "SHIELD ACTIVE!", (0, 220, 255)))
        else:
            advice = FloatingText(self.rect.centerx, self.rect.top - 10, f"+{ammo_gained} AMMO", self.color)
            text_group.add(advice)
            
            for _ in range(15):
                spark = Particle(self.rect.centerx, self.rect.centery)
                spark.image.fill(self.color)
                spark.velocity_x = random.uniform(-5, 5)
                spark.velocity_y = random.uniform(-6, -1)
                particle_group.add(spark)

        self.kill()