import pygame
import math
from Player import MC, PLAYER_COLOR
from Enemy import Enemy, Boss
from Platforms import Platform
from Particles import Particle
from LevelManager import LevelManager
from MainMenu import MainMenu
from SettingsMenu import SettingsMenu
from FloatingText import FloatingText
from LeaderboardManager import LeaderboardManager
from PauseMenu import PauseMenu

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 800
ENEMY_COLOR = (255 - PLAYER_COLOR[0], 255 - PLAYER_COLOR[1], 255 - PLAYER_COLOR[2])
game_state = "menu"

# WHY THE FUCK I CHOOSE PYGAMEEEE I SHOULD STICK WITH GODOOOOOOT

pygame.init()
pygame.font.init()

fase_r = math.asin(max(-1.0, min(1.0, PLAYER_COLOR[0] - 187) / 67))
fase_g = math.asin(max(-1.0, min(1.0, PLAYER_COLOR[1] - 187) / 67))
fase_b = math.asin(max(-1.0, min(1.0, PLAYER_COLOR[2] - 187) / 67))
main_menu = MainMenu(SCREEN_WIDTH, SCREEN_HEIGHT, PLAYER_COLOR, ENEMY_COLOR)
settings_menu = SettingsMenu(SCREEN_WIDTH, SCREEN_HEIGHT, PLAYER_COLOR, ENEMY_COLOR)
pause_menu = PauseMenu(SCREEN_WIDTH, SCREEN_HEIGHT, PLAYER_COLOR, ENEMY_COLOR)
previous_state = "menu"
scroll = 0
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SCALED)
pygame.display.set_caption("Gunformer")
clock = pygame.time.Clock()
font_hud = pygame.font.SysFont("Arial", 26, bold = True)
font_gameover = pygame.font.SysFont("Arial", 50, bold = True)
font_sub = pygame.font.SysFont("Arial", 20)
score = 0
distance_traveled = 0
next_boss_distance = 1500
boss_active = False

leaderboard = LeaderboardManager()
player_initials = ""
entering_initials = False

combo_count = 0
combo_multiplier = 1
last_combo_time = 0
COMBO_DURATION = 4000

def reset_game():
    global player, score, distance_traveled, scroll, moving_left, moving_right, moving_right, rolling, next_boss_distance, boss_active, combo_count, combo_multiplier, last_combo_time, player_initials, entering_initials
    bullet_group.empty()
    enemy_group.empty()
    crate_group.empty()
    enemy_bullet_group.empty()
    particle_group.empty()
    platform_group.empty()
    floating_text_group.empty()
    next_boss_distance = 1500
    boss_active = False
    score = 0
    distance_traveled = 0
    scroll = 0
    combo_count = 0
    combo_multiplier = 1
    last_combo_time = 0
    player_initials = ""
    entering_initials = False
    moving_left = False
    moving_right = False
    rolling = False
    level_manager.reset()
    player = MC('player', 0, 200, 3, 5, PLAYER_COLOR)
    level_manager.generate_next_block(platform_group, enemy_group, crate_group, fase_r, fase_g, fase_b)
    level_manager.generate_next_block(platform_group, enemy_group, crate_group)



player = MC('player', 0, 200, 3, 5, PLAYER_COLOR)
#actions of the player
moving_left = False
moving_right = False
level_manager = LevelManager(PLAYER_COLOR, ENEMY_COLOR)

bg = (15, 15, 25)
floating_text_group = pygame.sprite.Group()
bullet_group = pygame.sprite.Group()
enemy_group = pygame.sprite.Group()
enemy_bullet_group = pygame.sprite.Group()
particle_group = pygame.sprite.Group()
platform_group = pygame.sprite.Group()
crate_group = pygame.sprite.Group()


reset_game()

def draw_bg():
    screen.fill(bg)
def register_combo(base_points):
    global score, combo_count, combo_multiplier, last_combo_time
    combo_count += 1
    combo_multiplier = min(8, 1 + (combo_count // 3))
    score += base_points * combo_multiplier
    last_combo_time = pygame.time.get_ticks()
running = True
while running:
    if game_state == "menu":
        main_menu.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if event.button == 1:
                    action = main_menu.check_click(event.pos)
                    if action == "start":
                        reset_game()
                        game_state = "playing"
                    elif action == "settings":
                        game_state = "settings"
                    elif action == "quit":
                        running = False
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            game_state = "menu"
    elif game_state == "paused":
        draw_bg()
        platform_group.draw(screen)
        crate_group.draw(screen)
        bullet_group.draw(screen)
        enemy_bullet_group.draw(screen)
        enemy_group.draw(screen)
        particle_group.draw(screen)
        if player.alive:
            player.draw(screen)

        pause_menu.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_ESCAPE, pygame.K_p]:
                    game_state = "playing"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = pause_menu.check_click(event.pos)
                if action == "resume":
                    game_state = "playing"
                elif action == "settings":
                    previous_state = "paused"
                    game_state = "settings"
                elif action == "menu":
                    game_state = "menu"
    elif game_state == "settings":
        settings_menu.draw(screen)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if event.button == 1:
                    action = settings_menu.check_click(event.pos, screen)
                    if action == "back":
                        game_state = previous_state
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    game_state = "menu" 
    
    elif game_state == "playing":
        draw_bg()
        progress = (distance_traveled * 2) / 2000

        r = int(187 + 67 * math.sin(progress + fase_r))
        g = int(187 + 67 * math.sin(progress + fase_g))
        b = int(187 + 67 * math.sin(progress + fase_b))

        player.color = (r, g, b)

        ENEMY_COLOR = (255 - r, 255 - g, 255 - b)

        current_time = pygame.time.get_ticks()
        

        if player.time_stopped:
            if current_time - player.time_stop_start > player.time_stop_duration:
                player.time_stopped = False

        if combo_count > 0 and pygame.time.get_ticks() - last_combo_time > COMBO_DURATION:
            combo_count = 0
            combo_multiplier = 1

        if combo_count > 0:
            txt_combo = font_hud.render(f"COMBO: {combo_count} (x{combo_multiplier})", True (255, 215, 0))
            screen.blit(txt_combo, (20, 90))
        
        #update player actions
        if player.alive:
            player.update_reload()
            player.player_rotation()
            if player.in_air:
                player.update_action(2)#2 = jump
            elif moving_left or moving_right:
                player.update_action(1) #1 = run
            else:
                player.update_action(0) #0 = idle
            player.move(moving_left, moving_right, rolling, platform_group)
            mouse_buttons = pygame.mouse.get_pressed()
            if mouse_buttons[0]:
                    player.shoot(bullet_group)

            if player.rect.right > SCREEN_WIDTH / 2 and moving_right and not boss_active:
                scroll = player.speed
                player.rect.x -= scroll
                distance_traveled += scroll // 2
                for platform in platform_group:
                    platform.rect.x -= scroll
                for enemy in crate_group:
                    enemy.rect.x -= scroll
                for crate in enemy_group:
                    crate.rect.x -= scroll
                for particle in particle_group:
                    particle.rect.x -= scroll
                for bullet in bullet_group:
                    bullet.rect.x -= scroll
                for e_bullet in enemy_bullet_group:
                    e_bullet.rect.x -= scroll
                for txt in floating_text_group:
                    txt.rect.x -= scroll
            else:
                scroll = 0

            bullet_group.update()
            enemy_group.update(player, enemy_bullet_group, platform_group, ENEMY_COLOR)
            enemy_bullet_group.update(player)
            floating_text_group.update()

            if pygame.sprite.spritecollide(player, enemy_bullet_group, True):
                player.explode(particle_group)
            if pygame.sprite.spritecollide(player, enemy_group, False):
                player.explode(particle_group)
            if player.rect.top > 700:
                player.explode(particle_group)

            player.update_animation()
        else:
            pass

        if not player.time_stopped:
            enemy_group.update(player, enemy_bullet_group, platform_group, ENEMY_COLOR)
            enemy_bullet_group.update(player)
            particle_group.update()
        else:
            pass

        if player.alive:
            if not player.invulnerable and not player.is_rolling:
                for e_bullet in enemy_bullet_group:
                    if player.rect.colliderect(e_bullet.rect):
                            player.explode(particle_group)
                for enemy in enemy_group:
                    if player.rect.colliderect(enemy.rect):
                            player.explode(particle_group)
            else:
                for e_bullet in enemy_bullet_group:
                    if player.rect.colliderect(e_bullet.rect):
                        if player.check_perfect_dodge(e_bullet.rect, particle_group):
                            e_bullet.kill()
                for enemy in enemy_group:
                    if player.rect.colliderect(enemy.rect):
                        if player.check_perfect_dodge(enemy.rect, particle_group):
                            enemy.rect.x -= player.direction * 120
            if player.rect.top > SCREEN_HEIGHT:
                player.explode(particle_group)

        level_manager.update_scroll(scroll)
        if level_manager.max_map_x < SCREEN_WIDTH + 200:
            level_manager.generate_next_block(platform_group, enemy_group, crate_group)
        level_manager.clean_old_sprites(platform_group, enemy_group, crate_group)

        if distance_traveled >= next_boss_distance and not boss_active:
            boss_active = True
            enemy_group.empty()
            arena_floor = Platform(0, 600, SCREEN_WIDTH, 60, "assests/Platforms/mainplatform/0.png", player.color)
            platform_group.add(arena_floor)

            boss = Boss(SCREEN_WIDTH - 200, 300, ENEMY_COLOR)
            enemy_group.add(boss)

        if boss_active and len(enemy_group) == 0:
            boss_active = False
            next_boss_distance += 1500
            score += 500

        crate_hits = pygame.sprite.groupcollide(crate_group, bullet_group, False, True)
        for crate in crate_hits:
            crate.break_crate(player, particle_group, floating_text_group)

        if player.alive and player.is_rolling:
            dashed_crates = pygame.sprite.spritecollide(player, crate_group, False)
            for crate in dashed_crates:
                crate.break_crate(player, particle_group, floating_text_group)

        floating_text_group.draw(screen)

        for bullet in bullet_group:
            if getattr(bullet, "is_explosive", False):
                bullet.update(platform_group)
                if pygame.time.get_ticks() - bullet.spawn_time > bullet.fuse_time:
                    score = bullet.detonate(enemy_group, particle_group, score)
                elif bullet.proj_type == "bazooka" and pygame.sprite.spritecollide(bullet, platform_group, False):
                    score = bullet.detonate(enemy_group, particle_group, score)
            else:
                bullet.update()
        for bullet in bullet_group:
            if getattr(bullet, "is_melee", False):
                parried = pygame.sprite.spritecollide(bullet, enemy_bullet_group, True)
                if parried:
                    for _ in range(6):
                        particle_group.add(Particle(bullet.rect.centerx, bullet.rect.centery))

        particle_group.update()
        hits = pygame.sprite.groupcollide(enemy_group, bullet_group, False, True)
        for enemy, bullets in hits.items():
            for bullet in bullets:
                if getattr(bullet, "is_explosive", False):
                    score = bullet.detonate(enemy_group, particle_group, score)
                elif getattr(bullet, "is_melee", False) and not getattr(bullet, "has_hit", False):
                    enemy.health -= 150
                    rad = math.radians(bullet.angle)
                    enemy.rect.x += int(math.cos(rad) * 50)
                    bullet.has_hit = True
                elif player.current_weapon == "shotgun":
                    dist = math.hypot(player.rect.centerx - enemy. rect.centerx, player.rect.centery - enemy.rect.centery)
                    enemy.health -= 100 if dist < 120 else 30
                elif player.current_weapon == "sniper":
                    dist = math.hypot(player.rect.centerx - enemy. rect.centerx, player.rect.centery - enemy.rect.centery)
                    enemy.health -= 75 + dist
                else:
                    enemy.health -= 50

                if enemy.health <= 0:
                    score += 100

        pygame.sprite.groupcollide(platform_group, enemy_bullet_group, False, True)
        for bullet in bullet_group:
            hit_platforms = pygame.sprite.spritecollide(bullet, platform_group, False)
            if hit_platforms:
                for _ in range(8):
                    spark = Particle(bullet.rect.centerx, bullet.rect.centery)
                    particle_group.add(spark)

                bullet.kill()

        pygame.sprite.groupcollide(platform_group, bullet_group, False, True)


        enemy_bullet_group.draw(screen)
        platform_group.draw(screen)
        bullet_group.draw(screen)
        enemy_group.draw(screen)
        particle_group.draw(screen)
        crate_group.draw(screen)
        for enemy in enemy_group:
            enemy.draw_health_bar(screen)

        if player.time_stopped and player.alive:
            time_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            time_overlay.fill((0, 200, 255, 45))
            screen.blit(time_overlay, (0, 0))
        if player.alive:
            player.draw(screen)

        level_manager.update_scroll(scroll)

        if level_manager.max_map_x < SCREEN_WIDTH:
            level_manager.generate_next_block(platform_group, enemy_group, crate_group)

        level_manager.clean_old_sprites(platform_group, enemy_group, crate_group) 
        txt_score = font_hud.render(f"POINTS: {score}", True, (255, 255, 255))
        txt_dist = font_hud.render(f"DISTANCE: {distance_traveled}m", True, (255, 255, 255))
        if player.current_weapon == "glock":
            ammo_text = f"{player.ammo}/∞"
        elif player.current_weapon == "knife":
            ammo_text = "∞"
        else:
            ammo_text = f"{player.ammo} | RES: {player.reserve_ammo}"
        txt_ammo = font_hud.render(f"AMMO: {'RELOADING. . .' if player.is_reloading else ammo_text}", True, (255, 255, 255))

        screen.blit(txt_score, (20, 20))
        screen.blit(txt_dist, (20, 55))
        screen.blit(txt_ammo, (SCREEN_WIDTH - 250, 20))


        if not player.alive:
            if not entering_initials and player_initials == "" and leaderboard.is_high_score(score):
                entering_initials = True
                
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))

            txt_gameover = font_gameover.render("KABOOM!!! GAME OVER", True, ENEMY_COLOR)
            txt_stats = font_sub.render(f"Score: {score} pts |Distance {distance_traveled}m", True, (255, 255, 255))

            screen.blit(txt_gameover, (SCREEN_WIDTH // 2 - txt_gameover.get_width() // 2, 110))
            screen.blit(txt_stats, (SCREEN_WIDTH // 2 - txt_stats.get_width() // 2, 175))

            if entering_initials:
                txt_new = font_hud.render("NEW RECORD! Write your 3 initials", True, (255, 215, 0))
                display_init = player_initials.ljust(3, "_")
                txt_init = font_gameover.render(" ".join(display_init), True, PLAYER_COLOR)
                txt_confirm = font_sub.render("Press ENTER to save it", True, (200, 200, 200))

                screen.blit(txt_new, (SCREEN_WIDTH // 2 - txt_new.get_width() // 2, 240))
                screen.blit(txt_init, (SCREEN_WIDTH // 2 - txt_init.get_width() // 2, 290))
                if len(player_initials) == 3:
                    screen.blit(txt_confirm, (SCREEN_WIDTH // 2 - txt_confirm.get_width() // 2, 230))

            else:
                txt_lb_title = font_hud.render("--- TOP 5 LEADERBOARD ---", True, PLAYER_COLOR)
                screen.blit(txt_lb_title, (SCREEN_WIDTH // 2 - txt_lb_title.get_width() // 2, 230))

                for idx, entry in enumerate(leaderboard.scores):
                    line = f"#{idx + 1}     {entry['initials']}     -   {entry['score']} PTS    ({entry['distance']}m)"
                    color_line = (255, 215, 0) if idx == 0 else (255, 255, 255)
                    txt_entry = font_sub.render(line, True, color_line)
                    screen.blit(txt_entry, (SCREEN_WIDTH // 2 - txt_entry.get_width() // 2, 280 + (idx * 35)))

                txt_restart = font_sub.render("Press ENTER to restart", True, (180, 180, 180))
                screen.blit(txt_entry, (SCREEN_WIDTH // 2 - txt_restart.get_width() // 2, 500))
        for event in pygame.event.get():
            #QUIT
            if event.type == pygame.QUIT:
                running = False
            #keys
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_a and player.alive:
                    moving_left = True
                if event.key == pygame.K_d and player.alive:
                    moving_right = True
                if event.key in [pygame.K_LSHIFT, pygame.K_s] and player.alive:
                    player.trigger_dash()
                if event.key in [pygame.K_SPACE, pygame.K_w] and player.alive:
                    player.trigger_jump()
                if event.type == pygame.MOUSEBUTTONDOWN and player.alive:
                    if event.button == 1:
                        player.shoot(bullet_group)
                if event.key == pygame.K_r and player.alive:
                    player.start_reload()
                if event.key == pygame.K_q and player.alive:
                    player.throw_knife(bullet_group)
                if event.key == pygame.K_1: 
                    player.change_weapon("glock")
                    player.current_weapon = "glock"
                if event.key == pygame.K_2: 
                    player.change_weapon("sniper")
                    player.current_weapon = "sniper"
                    player.sniper_recomposing = False
                if event.key == pygame.K_3: 
                    player.change_weapon("shotgun")
                    player.current_weapon = "shotgun"
                if event.key == pygame.K_4: 
                    player.change_weapon("knife")
                    player.current_weapon = "knife"
                if event.key == pygame.K_5: 
                    player.change_weapon("heavy")
                if not player.alive:
                    if entering_initials:
                        if event.key == pygame.K_BACKSPACE:
                            player_initials = player_initials[:-1]
                        elif event.key == pygame.K_RETURN and len(player_initials) == 3:
                            leaderboard.add_score(player_initials, score, distance_traveled)
                            entering_initials = False
                        elif len(player_initials) < 3 and event.unicode.isalpha():
                            player_initials += event.unicode.upper()
                    else:
                        if event.key == pygame.K_RETURN:
                            reset_game()
                if event.key in [pygame.K_ESCAPE, pygame.K_p] and player.alive:
                    moving_left = False
                    moving_right = False
                    game_state = "paused"
                
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_a:
                    moving_left = False
                if event.key == pygame.K_d:
                    moving_right = False

    pygame.display.update()
    clock.tick(60)
pygame.quit()