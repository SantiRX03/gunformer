import pygame

class PauseMenu:
    def __init__(self, screen_width, screen_height, player_color, enemy_color):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.player_color = player_color
        self.enemy_color = enemy_color

        self.font_title = pygame.font.SysFont("Arial", 55, bold = True)
        self.font_menu = pygame.font.SysFont("Arial", 32, bold = True)

        self.panel_rect = pygame.Rect(screen_width // 2 - 180, screen_height // 2 - 170, 360, 340)
        btn_w, btn_h = 240, 48
        center_x = screen_width // 2 - btn_w // 2

        self.btn_resume_rect = pygame.Rect(screen_width // 2 - 120, screen_height // 2 - 60, 240, 45)
        self.btn_settings_rect = pygame.Rect(screen_width // 2 - 120, screen_height // 2 + 10, 240, 45)
        self.btn_menu_rect = pygame.Rect(screen_width // 2 - 120, screen_height // 2 + 80, 240, 45)
    
    def draw_button(self, screen, rect, text, is_hovered):
        box = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        box.fill((*self.player_color, 55) if is_hovered else (25, 25, 38, 220))
        screen.blit(box, rect.topleft)

        border_col = self.player_color if is_hovered else (120, 120, 140)
        pygame.draw.rect(screen, border_col, rect, 3 if is_hovered else 2)

        txt_surf = self.font_menu.render(text, True, (255, 255, 255) if is_hovered else (200, 200, 210))
        screen.blit(txt_surf, (rect.centerx - txt_surf.get_width() // 2, rect.centery - txt_surf.get_height() // 2))

    def draw(self, screen):
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((10, 10, 15, 175))
        screen.blit(overlay, (0, 0))

        panel_surf = pygame.Surface((self.panel_rect.width, self.panel_rect.height), pygame.SRCALPHA)
        panel_surf.fill((15, 15, 24, 240))
        screen.blit(panel_surf, self.panel_rect.topleft)
        pygame.draw.rect(screen, self.enemy_color, self.panel_rect, 2)

        txt_title = self.font_title.render("PAUSED", True, self.enemy_color)
        screen.blit(txt_title, (self.screen_width // 2 - txt_title.get_width() // 2, self.panel_rect.top + 25))

        mouse_pos = pygame.mouse.get_pos()
        self.draw_button(screen, self.btn_resume_rect, "RESUME", self.btn_resume_rect.collidepoint(mouse_pos))
        self.draw_button(screen, self.btn_settings_rect, "SETTINGS", self.btn_settings_rect.collidepoint(mouse_pos))
        self.draw_button(screen, self.btn_menu_rect, "MAIN MENU", self.btn_menu_rect.collidepoint(mouse_pos))

    def check_click(self, mouse_pos):
        if self.btn_resume_rect.collidepoint(mouse_pos):
            return "resume"
        if self.btn_settings_rect.collidepoint(mouse_pos):
            return "settings"
        if self.btn_menu_rect.collidepoint(mouse_pos):
            return "menu"
        return None