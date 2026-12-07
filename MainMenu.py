import pygame

class MainMenu:
    def __init__(self, screen_width, screen_height, player_color, enemy_color):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.player_color = player_color
        self.enemy_color = enemy_color

        self.font_title = pygame.font.SysFont("Arial", 65, bold = True)
        self.font_sub = pygame.font.SysFont("Arial", 16, bold = True)
        self.font_menu = pygame.font.SysFont("Arial", 35, bold = True)
        self.font_row = pygame.font.SysFont("Arial", 22, bold = True)

        btn_w, btn_h = 240, 52
        center_x = screen_width // 2 - btn_w // 2
        self.btn_start_rect = pygame.Rect(screen_width // 2 - 120, screen_height // 2 - 50, btn_w, btn_h)
        self.btn_lb_rect = pygame.Rect(center_x, screen_height // 2 + 20, btn_w, btn_h)
        self.btn_settings_rect = pygame.Rect(screen_width // 2 - 120, screen_height // 2 + 90, btn_w, btn_h)
        self.btn_quit_rect = pygame.Rect(screen_width // 2 - 120, screen_height // 2 + 160, btn_w, btn_h)
        self.btn_back_rect = pygame.Rect(screen_width // 2 - 110, screen_height // 2 + 150, btn_w, btn_h)
    
    def draw_background(self, screen):
        screen.fill((10, 10, 16))
        for x in range(0, self.screen_width, 50):
            pygame.draw.line(screen, (18, 18, 28), (x, 0), (x, self.screen_height), 1)
        for y in range(0, self.screen_height, 50):
            pygame.draw.line(screen, (18, 18, 28), (0, y), (self.screen_width, y), 1)

    def draw_button(self, screen, rect, text, is_hovered):
        box = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        box.fill((*self.player_color, 50) if is_hovered else (20, 20, 30, 200))
        screen.blit(box, rect.topleft)

        border_col = self.player_color if is_hovered else (120, 120, 140)
        pygame.draw.rect(screen, border_col, rect, 3 if is_hovered else 2)

        txt_col = (255, 255, 255) if is_hovered else (200, 200, 210)
        txt_surf = self.font_menu.render(text, True, txt_col)
        screen.blit(txt_surf, (rect.centerx - txt_surf.get_width() // 2, rect.centery - txt_surf.get_height() // 2))

    def draw(self, screen):
        screen.fill((10, 10, 15))

        mouse_pos = pygame.mouse.get_pos()


        txt_shadow = self.font_title.render("GUNFORMER", True, self.player_color)
        txt_title = self.font_title.render("GUNFORMER", True, self.enemy_color)
        title_x = self.screen_width // 2 - txt_title.get_width() // 2
        screen.blit(txt_shadow, (title_x + 4, 114))
        screen.blit(txt_title, (title_x, 110))

        self.draw_button(screen, self.btn_start_rect, "START GAME", self.btn_start_rect.collidepoint(mouse_pos))
        self.draw_button(screen, self.btn_lb_rect, "LEADERBOARD", self.btn_lb_rect.collidepoint(mouse_pos))
        self.draw_button(screen, self.btn_settings_rect, "SETTINGS", self.btn_settings_rect.collidepoint(mouse_pos))
        self.draw_button(screen, self.btn_quit_rect, "QUIT", self.btn_quit_rect.collidepoint(mouse_pos))

    def draw_leaderboard(self, screen, scores):
        self.draw_background(screen)
        mouse_pos = pygame.mouse.get_pos()

        panel_rect = pygame.Rect(self.screen_width // 2 - 250, self.screen_height // 2 - 200, 500, 320)
        panel_surf = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
        panel_surf.fill((15, 15, 24, 240))
        screen.blit(panel_surf, panel_rect.topleft)
        pygame.draw.rect(screen, self.enemy_color, panel_rect, 2)

        txt_title = self.font_menu.render("--- TOP 5 LEADERBOARD ---", True, self.enemy_color)
        screen.blit(txt_title, (self.screen_width // 2 - txt_title.get_width() // 2, panel_rect.top + 25))

        for idx, entry in enumerate(scores):
            line = f"#{idx + 1}   {entry['initials']}    -    {entry['score']} PTS    ({entry['distance']}m)"
            color_line = (255, 215, 0) if idx == 0 else (255, 255, 255)
            txt_entry = self.font_row.render(line, True, color_line)
            screen.blit(txt_entry, (self.screen_width // 2 - txt_entry.get_width() // 2, panel_rect.top + 85 + (idx * 42)))

        self.draw_button(screen, self.btn_back_rect, "BACK", self.btn_back_rect.collidepoint(mouse_pos))

    def check_click(self, mouse_pos):
        if self.btn_start_rect.collidepoint(mouse_pos):
            return "start"
        if self.btn_lb_rect.collidepoint(mouse_pos):
            return "leaderboard"
        if self.btn_settings_rect.collidepoint(mouse_pos):
            return "settings"
        if self.btn_quit_rect.collidepoint(mouse_pos):
            return "quit"
        return None

    def check_lb_click(self, mouse_pos):
        if self.btn_back_rect.collidepoint(mouse_pos):
            return "back"
        return None
    