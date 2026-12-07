import pygame


class SettingsMenu:
    def __init__(self, screen_width, screen_height, player_color, enemy_color):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.player_color = player_color
        self.enemy_color = enemy_color

        self.font_title = pygame.font.SysFont("Arial", 50, bold = True)
        self.font_menu = pygame.font.SysFont("Arial", 30, bold = True)

        self.fullscreen = False
        self.volume = 0.5

        self.panel_rect = pygame.Rect(screen_width // 2 - 230, screen_height // 2 - 190, 460, 380)
        self.btn_fullscreen_rect = pygame.Rect(screen_width // 2 - 150, screen_height // 2 - 80, 300, 45)
        self.btn_vol_down_rect = pygame.Rect(screen_width // 2 - 170, screen_height // 2 + 10, 50, 45)
        self.btn_vol_up_rect = pygame.Rect(screen_width // 2 + 120, screen_height // 2 + 10, 50, 45)
        self.btn_back_rect = pygame.Rect(screen_width // 2 - 80, screen_height // 2 + 100, 160, 45)

    def draw_button(self, screen, rect, text, is_hovered):
        box = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        box.fill((*self.player_color, 55) if is_hovered else (25, 25, 38, 220))
        screen.blit(box, rect.topleft)

        border_col = self.player_color if is_hovered else (120, 120, 140)
        pygame.draw.rect(screen, border_col, rect, 3 if is_hovered else 2)

        txt_surf = self.font_menu.render(text, True, (255, 255, 255) if is_hovered else (200, 200, 200))
        screen.blit(txt_surf, (rect.centerx - txt_surf.get_width() // 2, rect.centery - txt_surf.get_height() // 2))

    def draw(self, screen):
        screen.fill((10, 10, 15))

        panel_surf = pygame.Surface((self.panel_rect.width, self.panel_rect.height), pygame.SRCALPHA)
        panel_surf.fill((15, 15, 24, 240))
        screen.blit(panel_surf, self.panel_rect.topleft)
        pygame.draw.rect(screen, self.enemy_color, self.panel_rect, 2)

        txt_title = self.font_title.render("SETTINGS", True, self.enemy_color)
        screen.blit(txt_title, (self.screen_width // 2 - txt_title.get_width() // 2, self.screen_height // 2 - 180))

        mouse_pos = pygame.mouse.get_pos()

        text_fs = f"FULLSCREEN:  {'ON' if self.fullscreen else 'OFF'}"
        self.draw_button(screen, self.btn_fullscreen_rect, text_fs, self.btn_fullscreen_rect.collidepoint(mouse_pos))

        self.draw_button(screen, self.btn_vol_down_rect, "-", self.btn_vol_down_rect.collidepoint(mouse_pos))
        self.draw_button(screen, self.btn_vol_up_rect, "+", self.btn_vol_up_rect.collidepoint(mouse_pos))

        bar_rect = pygame.Rect(self.screen_width // 2 - 110, self.screen_height // 2 + 10, 220, 48)
        pygame.draw.rect(screen, (20, 20, 30), bar_rect)
        fill_w = int((bar_rect.width - 4) * self.volume)
        if fill_w > 0:
            pygame.draw.rect(screen, (*self.player_color, 120), (bar_rect.x + 2, bar_rect.y + 2, fill_w, bar_rect.height - 4))
        pygame.draw.rect(screen, (120, 120, 140), bar_rect, 2)

        txt_vol = self.font_menu.render(f"VOL: {int(self.volume * 100)}%", True, (255, 255, 255))
        screen.blit(txt_vol, (bar_rect.centerx - txt_vol.get_width() // 2, bar_rect.centery - txt_vol.get_height() // 2))

        self.draw_button(screen, self.btn_back_rect, "BACK", self.btn_back_rect.collidepoint(mouse_pos))

    def check_click(self, mouse_pos, screen_obj):
        if self.btn_fullscreen_rect.collidepoint(mouse_pos):
            self.fullscreen = not self.fullscreen
            flags = (pygame.FULLSCREEN | pygame.SCALED) if self.fullscreen else pygame.SCALED
            pygame.display.set_mode((self.screen_width, self.screen_height), flags)
        elif self.btn_vol_down_rect.collidepoint(mouse_pos):
            self.volume = max(0.0, self.volume - 0.1)
            pygame.mixer.music.set_volume(self.volume)
        elif self.btn_vol_up_rect.collidepoint(mouse_pos):
            self.volume = max(0.0, self.volume + 0.1)
            pygame.mixer.music.set_volume(self.volume)
        elif self.btn_back_rect.collidepoint(mouse_pos):
            return "back"

        return None
