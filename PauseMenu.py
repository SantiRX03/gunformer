import pygame

class PauseMenu:
    def __init__(self, screen_width, screen_height, player_color, enemy_color):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.player_color = player_color
        self.enemy_color = enemy_color

        self.font_title = pygame.font.SysFont("Arial", 55, bold = True)
        self.font_menu = pygame.font.SysFont("Arial", 32, bold = True)

        self.btn_resume_rect = pygame.Rect(screen_width // 2 - 120, screen_height // 2 - 60, 240, 45)
        self.btn_setting_rect = pygame.Rect(screen_width // 2 - 120, screen_height // 2 + 10, 240, 45)
        self.btn_menu_rect = pygame.Rect(screen_width // 2 - 120, screen_height // 2 + 80, 240, 45)

    def draw(self, screen):
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((10, 10, 15, 175))
        screen.blit(overlay(0, 0))

        mouse_pos = pygame.mouse.get_pos()

        txt_title = self.font_title.render("PAUSED", True, self.enemy_color)
        screen.blit(txt_title, (self.screen_width // 2 - txt_title.get_width() // 2, self.screen_height // 2 - 170))

        color_res = self.player_color if self.btn_settings_rect.collidepoint(mouse_pos) else (255, 255, 255)
        txt_res = self.font_menu.render("RESUME", True, color_res)
        screen.blit(txt_res, (self.screen_width // 2 - txt_res.get_width() // 2, self. screen_height // 2 - 50))

        color_set = self.player_color if self.btn_settings_rect.collidepoint(mouse_pos) else (255, 255, 255)
        txt_set = self.font_menu.render("SETTINGS", True, color_set)
        screen.blit(txt_set, (self.screen_width // 2 - txt_set.get_width() // 2, self.screen_height // 2 + 20))

        color_menu = self.player_color if self.btn_menu_rect.collidepoint(mouse_pos) else (255, 255, 255)
        txt_menu = self.font_menu.render("MAIN MENU", True, color_menu)
        screen.blit(txt_menu, (self.screen_width // 2 - txt_menu.get_width() // 2, self.screen_height // 2 + 90))

    def check_click(self, mouse_pos):
        if self.btn_resume_rect.collidepoint(mouse_pos):
            return "resume"
        if self.btn_settings_rect.collidepoint(mouse_pos):
            return "settings"
        if self.btn_menu_rect.collidepoint(mouse_pos):
            return "menu"
        return None