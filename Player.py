import pygame
import os
import math
import random
from Particles import Particle
from weapon import Glock, Sniper, Shotgun, Knife, Minigun, GrenadeLauncher, Bazooka, Hammer
from bullet import Bullet, Meleeslash, ExplosiveProjectile, HammerProjectile

GRAVITY = 0.75
WEAPON_SIZE = 1
WEAPON_START_X = 300
WEAPON_START_Y = 300
PLAYER_COLOR = (random.randint(120, 255), random.randint(120, 255), random.randint(120, 255))
weapon = Glock()


class MC(pygame.sprite.Sprite):
    def __init__(self, char_type, x, y, scale, speed, color):
        pygame.sprite.Sprite.__init__(self)
        self.alive = True
        self.char_type = char_type
        self.speed = speed
        self.direction = 1

        #vertical velocity
        self.vel_y = 0

        #jumping
        self.jump = False
        self.max_jump = 2
        self.jump_count = 0
        self.in_air = True

        #roll/dash
        self.is_rolling = False
        self.roll_cooldown = 600
        self.last_roll_time = 0
        self.roll_duration = 200
        self.max_dash_speed = 12
        self.invulnerable = False

        #perfect dash/parry
        self.time_stopped = False
        self.time_stop_start = 0
        self.time_stop_duration = 3500


        #animation
        self.flip = False
        self.animation_list = []
        self.frame_index = 0
        self.action = 0
        self.update_time = pygame.time.get_ticks()

        self.color = color

        self.knife_throw = False
        self.knife_return_time = 0
        self.knife_cooldown = 5000
        self.unlocked_weapons = ["glock", "knife"]
        
        self.weapon = Glock()
        self.current_weapon = "glock"
        self.heavy_weapon = None
        self.weapon_uses = 0
        self.sniper_recomposing = False
        self.sniper_recompose_time = 0
        self.angle = 0
        self.weapon_x = x
        self.weapon_y = y
        self.shoot_cooldown = 300
        self.last_shot_time = 0
        self.max_ammo = 5
        self.ammo = 1
        self.reserve_ammo = 10
        self.is_reloading = False
        self.reload_time = 0
        self.reload_cooldown = 1500
        self.infinite_ammo = False

        self.shake_request = None

        self.hammer_unlocked = False

        self.has_shield = False

        self.piercing_bullets = False
        self.vampirism_active = False
        self.vampirism_kills = 0
        self.damage_multiplier = 1.0
        self.fire_rate_multiplier = 1.0
        self.blast_multiplier = 1.0
        self.ammo_drop_multiplier = 1
        self.max_jumps = 2


        #load all images for the players 
        animation_types = ['Idle', 'Run', 'Jump']
        for animation in animation_types:
            temp_list = []
            #count number of files in folder
            num_of_frames = len(os.listdir(f'assests/{self.char_type}/{animation}'))
            for i in range(num_of_frames):
                img = pygame.image.load(f'assests/{self.char_type}/{animation}/{i}.png')
                img = pygame.transform.scale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
                temp_list.append(img)
            self.animation_list.append(temp_list)

        self.image = self.animation_list[self.action][self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)


    def change_weapon(self, weapon_name):
        if weapon_name == "heavy":
            if self.heavy_weapon is None:
                return
            weapon_name = self.heavy_weapon
        if weapon_name not in self.unlocked_weapons and weapon_name != self.heavy_weapon:
            return
        if weapon_name in ["sniper", "shotgun", "minigun", "grenade_launcher", "bazooka"] and not self.infinite_ammo:
            if self.reserve_ammo <= 0 and (self.current_weapon != weapon_name or self.ammo <= 0):
                return

        if weapon_name == "knife" and self.hammer_unlocked:
            weapon_name = "hammer"

        if self.current_weapon == weapon_name:
            return
        
        self.current_weapon = weapon_name

        #If you change weapon it cancels the reloading
        self.is_reloading = False


        if weapon_name == "glock":
            self.weapon = Glock()
            self.shoot_cooldown = 300
            self.max_ammo = 15
            self.ammo = 15
        elif weapon_name == "sniper":
            self.weapon = Sniper()
            self.shoot_cooldown = 500
            self.max_ammo = 5
            self.ammo = min(self.max_ammo, self.reserve_ammo)
            self.reserve_ammo -= self.ammo
            if self.ammo > self.max_ammo:
                self.ammo = self.max_ammo
        elif weapon_name == "shotgun":
            self.weapon = Shotgun()
            self.shoot_cooldown = 500
            self.weapon_uses = 5
            self.max_ammo = 5
            self.reserve_ammo -= self.ammo
            self.ammo = min(self.max_ammo, self.reserve_ammo)
            self.reserve_ammo -= self.ammo
        elif weapon_name == "minigun":
            self.weapon = Minigun()
            self.shoot_cooldown = 90
            self.max_ammo = 30
            self.ammo = min(self.max_ammo, self.reserve_ammo)
            self.reserve_ammo -= self.ammo
        elif weapon_name == "grenade_launcher":
            self.weapon = GrenadeLauncher()
            self.shoot_cooldown = 750
            self.max_ammo = 4
            self.ammo = min(self.max_ammo, self.reserve_ammo)
            self.reserve_ammo -= self.ammo
        elif weapon_name == "bazooka":
            self.weapon = Bazooka()
            self.shoot_cooldown = 1200
            self.max_ammo = 2
            self.ammo = min(self.max_ammo, self.reserve_ammo)
            self.reserve_ammo -= self.ammo
        elif weapon_name == "knife":
            if self.hammer_unlocked:
                self.current_weapon = "hammer"
                self.weapon = Hammer()
                self.shoot_cooldown = 350
            else:
                if self.knife_throw:
                    return
                self.weapon = Knife()
                self.shoot_cooldown = 2000

        if self.current_weapon in ["sniper", "shotgun", "minigun", "grenade_launcher", "bazooka"] and self.ammo > 0:
            self.reserve_ammo += self.ammo

    def player_rotation(self):
        mouse_pos = pygame.mouse.get_pos()
        x_dist = mouse_pos[0] - self.weapon.pos[0]
        y_dist = mouse_pos[1] - self.weapon.pos[1]
        self.angle = math.degrees(math.atan2(y_dist, x_dist))

        img_to_rotate = pygame.transform.flip(self.weapon.base_image, False, True) if self.flip else self.weapon.base_image
        self.weapon.image = pygame.transform.rotozoom(img_to_rotate, self.angle, 1)
        self.weapon.rect = self.weapon.image.get_rect(center = self.weapon.hitbox_rect.center)

    def update_animation(self):
        #update anim
        ANIMATION_COOLDOWN = 100
        #update image depend on c frame
        self.image = self.animation_list[self.action][self.frame_index]
        #check time
        if pygame.time.get_ticks() - self.update_time > ANIMATION_COOLDOWN:
            self.update_time = pygame.time.get_ticks()
            self.frame_index += 1
        # reset anim
        if self.frame_index >= len(self.animation_list[self.action]):
            self.frame_index = 0

    def update_action(self, new_action):
        #check if there is a new action
        if new_action != self.action:
            self.action = new_action
            #update anim settings
            self.frame_index = 0
            self.update_time = pygame.time.get_ticks()
        self.mouse_cords = pygame.mouse.get_pos()
        self.x_change_mouse_player = (self.mouse_cords[0] - self.weapon.hitbox_rect.centerx)
        self.y_change_mouse_player = (self.mouse_cords[1] - self.weapon.hitbox_rect.centery)
        self.angle = math.degrees(math.atan2(self.y_change_mouse_player, self.x_change_mouse_player))
        self.weapon.image = pygame.transform.rotate(self.weapon.base_image, -self.angle)
        self.weapon.rect = self.weapon.image.get_rect(center = self.weapon.hitbox_rect.center)

    def move(self, moving_left, moving_right, rolling, platform_group):
        current_time = pygame.time.get_ticks()
        dx = 0
        dy = 0

        if self.is_rolling:
            if current_time - self.last_roll_time > self.roll_duration:
                self.is_rolling = False
                self.invulnerable = False
            else:
                self.invulnerable = True
                dx = self.speed * 1.7 * self.direction
                dash_velocity = min(5, self.max_dash_speed)
                dx = dash_velocity * self.direction

        if not self.is_rolling:
            if moving_left:
                dx = -self.speed
                self.flip = True
                self.direction = -5
            if moving_right:
                dx = self.speed
                self.flip = False
                self.direction = 5

        if rolling and current_time - self.last_roll_time > self.roll_cooldown:
            self.is_rolling = True
            self.invulnerable = True
            self.last_roll_time = current_time

        if self.knife_throw and current_time - self.knife_return_time > self.knife_cooldown:
            self.knife_throw = False
        #apply gravity
        self.vel_y += GRAVITY
        if self.vel_y > 10:
            self.vel_y
        dy += self.vel_y
        

        self.rect.x += dx
        for platform in platform_group:
            if self.rect.colliderect(platform.rect):
                if dx > 0:
                    self.rect.right = platform.rect.left
                if dx < 0:
                    self.rect.left = platform.rect.right
        self.rect.y += dy

        for platform in platform_group:
            if self.rect.colliderect(platform.rect):
                #check if above platform
                if self.vel_y > 0:
                    self.rect.bottom = platform.rect.top
                    self.vel_y = 0
                    self.in_air = False
                    self.jump_count = 0 
                    if getattr(platform, "is_moving", False):
                        self.rect.x += platform.dx 
                        self.rect.y += platform.dy
                    if getattr(platform, "is_jumppad", False):
                        if platform.broken:
                            continue
                        self.rect.bottom = platform.rect.top
                        self.vel_y = platform.bounce_force
                        self.in_air = True
                        self.jump_count = 0
                        p_group = getattr(self, "particle_group", None)
                        platform.use_pad(p_group)
                    else:
                        self.rect.bottom = platform.rect.top
                        self.vel_y = 0
                        self.in_air = False
                        self.jump_count = 0
                        if getattr(platform, "is_fragile", False):
                                platform.trigger()
                elif self.vel_y < 0:
                    self.rect.top = platform.rect.bottom
                    self.vel_y = 0

        #moves the weapon
        self.weapon_x = self.rect.x + 64
        self.weapon_y = self.rect.y + 50
        self.weapon.pos = pygame.math.Vector2(self.rect.centerx, self.rect.centery)
        self.weapon.hitbox_rect.center = self.weapon.pos
        self.weapon.rect.center = self.weapon.hitbox_rect.center

    def trigger_jump(self):
        if not self.in_air:
            self.vel_y = -16
            self.in_air = True
            self.jump_count = 1
        elif self.in_air and self.jump_count < self.max_jump:
            self.vel_y = -11
            self.jump_count += 1
            

    def trigger_dash(self):
        current_time = pygame.time.get_ticks()
        if not self.is_rolling and (current_time - self.last_roll_time > self.roll_cooldown):
            self.is_rolling = True
            self.invulnerable = True
            self.last_roll_time = current_time

    def shoot(self, bullet_group):
        mouse_pos = pygame.mouse.get_pos()
        dist_x = mouse_pos[0] - self.weapon.rect.centerx
        dist_y = mouse_pos[1] - self.weapon.rect.centery
        self.angle = math.degrees(math.atan2(dist_y, dist_x))

        current_time = pygame.time.get_ticks()
        if self.is_rolling and not self.time_stopped:
            return
        if self.sniper_recomposing:
            if current_time - self.sniper_recompose_time > 1000:
                self.sniper_recomposing = False
            else:
                if self.current_weapon == "sniper":
                    return
        if self.is_reloading:
            return
        if self.current_weapon != "knife":
            if self.ammo <= 0:
                if self.current_weapon == "glock" or self.reserve_ammo > 0:
                    self.start_reload()
                else:
                    self.change_weapon("glock")
                return
        if current_time - self.last_shot_time > self.shoot_cooldown:
            from bullet import Bullet
            self.last_shot_time = current_time
            self.player_rotation()
            if self.current_weapon == "glock":
                new_bullet = Bullet(self.weapon_x, self.weapon_y, self.angle)
                bullet_group.add(new_bullet)
                if not self.infinite_ammo:
                    self.ammo -= 1
            elif self.current_weapon == "sniper":
                new_bullet = Bullet(self.weapon_x, self.weapon_y, self.angle)
                new_bullet.speed = 35
                bullet_group.add(new_bullet)
                if not self.infinite_ammo:
                    self.ammo -= 1
                self.sniper_recomposing = True
                self.sniper_recompose_time = current_time
                self.shake_request = (6, 5)
            elif self.current_weapon == "shotgun":
                for dispersion in [-10, -5, 0, 5, 10]:
                    perdigon = Bullet(self.weapon_x, self.weapon_y, self.angle + dispersion)
                    perdigon.lifetime = 400
                    bullet_group.add(perdigon)
                if not self.infinite_ammo:
                    self.ammo -= 1
                if self.ammo <= 0:
                    self.weapon_uses -= 1
                if self.weapon_uses <= 0:
                    self.change_weapon("glock")
                if self.weapon_uses <= 0:
                    self.current_weapon = "glock"
                self.shake_request = (7, 6)
            elif self.current_weapon == "minigun":
                spread = random.uniform(-6, 6)
                new_bullet = Bullet(self.weapon.rect.centerx, self.weapon.rect.centery, self.angle + spread)
                new_bullet.speed = 18
                bullet_group.add(new_bullet)
                if not self.infinite_ammo:
                    self.ammo -= 1
            elif self.current_weapon == "grenade_launcher":
                grenade = ExplosiveProjectile(self.weapon.rect.centerx, self.weapon.rect.centery, self.angle, "grenade")
                bullet_group.add(grenade)
                if not self.infinite_ammo:
                    self.ammo -= 1
            elif self.current_weapon == "bazooka":
                rocket = ExplosiveProjectile(self.weapon.rect.centerx, self.weapon.rect.centery, self.angle, "bazooka")
                bullet_group.add(rocket)
                if not self.infinite_ammo:
                    self.ammo -= 1
            elif self.current_weapon == "knife":
                    slash = Meleeslash(self, self.color)
                    bullet_group.add(slash)
            elif self.current_weapon == "hammer":
                proj = HammerProjectile(self.weapon.rect.centerx, self.weapon.rect.centery, self.angle)
                bullet_group.add(proj)

    def break_shield(self, particle_group):
        self.has_shield = False
        self.invulnerable = True
        self.invulnerable_timer = pygame.time.get_ticks()
        self.shake_request = (10, 8)

        for _ in range(25):
            spark = Particle(self.rect.cetnerx, self.rect.centery)
            spark.image.fill((0, 220, 255))
            spark.velocity_x = random.uniform(-6, 6)
            spark.velocity_y = random.uniform(-6, 6)
            particle_group.add(spark)
    
    def check_perfect_dodge(self, incoming_hitbox, particle_group):
        current_time = pygame.time.get_ticks()
        if self.is_rolling and (current_time - self.last_roll_time < 400) and not self.time_stopped:
            self.time_stopped = True
            self.time_stop_start = current_time
            for _ in range(25):
                spark = Particle(self.rect.centerx, self.rect.centery)
                spark.image.fill((0, 255, 255))
                spark.velocity_x *= 1.5
                spark.velocity_y *= 1.5
                particle_group.add(spark)
            return True
        return False

    def throw_knife(self, bullet_group):
        if self.current_weapon == "knife" and not self.knife_throw:
            self.player_rotation()

            throw = Bullet(self.weapon.rect.centerx, self.weapon.rect.centery, self.angle)
            throw.image = pygame.transform.rotate(self.weapon.base_image, -self.angle)
            throw.rect = throw.image.get_rect(center = (self.weapon.rect.centerx, self.weapon.rect.centery))
            throw.speed = 22
            throw.is_throw_knife = True
            bullet_group.add(throw)

            self.knife_throw = True
            self.knife_return_time = pygame.time.get_ticks()
            self.change_weapon("glock")
    
    def start_reload(self):
        if self.current_weapon == "knife":
            return
        can_reload = (self.current_weapon == "glock") or (self.reserve_ammo > 0)
        if not self.is_reloading and self.ammo < self.max_ammo and can_reload:
            self.is_reloading = True 
            self.reload_time = pygame.time.get_ticks()

    def update_reload(self):
        if self.is_reloading:
            if pygame.time.get_ticks() - self.reload_time > self.reload_cooldown:
                if self.current_weapon == "glock":
                    self.ammo = self.max_ammo
                else:
                    needed = self.max_ammo - self.ammo
                    to_load = min(needed, self.reserve_ammo)
                    self.ammo += to_load
                    self.reserve_ammo -= to_load
                self.is_reloading = False

    def explode(self, particle_group):
        from Particles import Particle

        for _ in range(40):
            spark = Particle(self.rect.centerx, self.rect.centery)
            spark.image.fill(self.color)

            import random
            spark.velocity_x = random.randint(-7, 7)
            spark.velocity_y = random.randint(-7, 7)
            spark.lifetime = random.randint(30, 50)

            particle_group.add(spark)
        self.alive = False


    def update(self):
        self.player_rotation()

    def draw(self, screen):
        if self.has_shield:
            pygame.draw.circle(screen, (0, 220, 255), self.rect.center, 34, 2)

        if self.time_stopped:
            elapsed = pygame.time.get_ticks() - self.time_stop_start
            ratio = max(0.0, 1.0 - (elapsed / self.time_stop_duration))
            bar_w = 50
            bar_x = self.rect.centerx - (bar_w // 2)
            bar_y = self.rect.bottom + 8

            pygame.draw.rect(screen, (20, 30, 40), (bar_x, bar_y, bar_w, 6))
            pygame.draw.rect(screen, (0, 255, 255), (bar_x, bar_y, int(bar_w * ratio), 6))

        final_image = pygame.transform.flip(self.image, self.flip, False).copy()
        tint_surface = pygame.Surface(final_image.get_size(), pygame.SRCALPHA)
        tint_surface.fill(self.color)
        final_image.blit(tint_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        screen.blit(final_image, self.rect)
        screen.blit(self.weapon.image, (self.weapon_x, self.weapon_y))
        self.update()

        