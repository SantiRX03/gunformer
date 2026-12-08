import pygame
import random

class CardDraftMenu:
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width 
        self.screen_height = screen_height

        self.font_title = pygame.font.SysFont("Arial", 40, bold = True)
        self.font_corner = pygame.font.SysFont("Georgia", 18, bold = True)
        self.font_card_title = pygame.font.SysFont("Georgia", 19, bold = True)
        self.font_desc = pygame.font.SysFont("Arial", 15)
        self.font_flavor = pygame.font.SysFont("Georgia", 13, italic = True)

        self.all_cards = [
            {
                "id": "triple_jump", "corner": "0", "name": "THE FOOL",
                "flavor": "\"Just a jump of Fate...\"",
                "desc": "Lets you do a triple jump",
                "unlocked": True
            },
            {
                "id": "piercing", "corner": "XIII", "name": "DEATH",
                "flavor": "\"I'm feeling the death's touch...\"",
                "desc": "Your projectiles go through enemies",
                "unlocked": True
            },
            {
                "id": "mega_blast", "corner": "XVI", "name": "THE TOWER",
                "flavor": "\"Everything crumbles in the fire...\"",
                "desc": "Explosions have double the range",
                "unlocked": True
            },
            {
                "id": "scavenger", "corner": "XVII", "name": "THE STARS",
                "flavor": "\"The fortune shines to you!\"",
                "desc": "The crates have the double of ammo",
                "unlocked": True
            },
            {
                "id": "chrono_core", "corner": "XXI", "name": "THE WORLD",
                "flavor": "\"The time kneels before you.\"",
                "desc": "The time stop from the parry lasts 2 additional seconds",
                "unlocked": True
            },
            {
                "id": "heavy_call", "corner": "A♠", "name": "ACE OF SPADES",
                "flavor": "\"The highest card in the table!\"",
                "desc": "You deal 50% more damage with all your weapons",
                "unlocked": True
            },
            {
                "id": "overclock", "corner": "JKR", "name": "THE JOKER",
                "flavor": "\"I CAN DO ANYTHING!\"",
                "desc": "25% more faster movement and shooting cooldowns",
                "unlocked": True
            },
            {
                "id": "vampirism", "corner": "A♥", "name": "ACE OF HEARTS",
                "flavor": "\"But you refuse...\"",
                "desc": "Grants an extra life",
                "unlocked": True
            },
            {
                "id": "shieldforthem_now", "corner": "Q♥", "name": "QUEEN OF HEARTS",
                "flavor": "\"JUST MONIKA\"",
                "desc": "Gives a shield and 22 bullets",
                "unlocked": True
            },
            {
                "id": "fast_hands", "corner": "J♣", "name": "JACK OF CLUBS",
                "flavor": "\"Be as energetic as you wish\"",
                "desc": "Reloads and the knife coming back are two times faster.",
                "unlocked": True
            }
        ]

        self.current_choices = []
        self.card_rects = []

        card_w, card_h = 240, 350
        spacing = 35
        total_w = (card_w * 3) + (spacing * 2)
        start_x = (screen_width // 2) - (total_w // 2)
        start_y = (screen_height // 2) - (card_h // 2) + 25

        for i in range(3):
            self.card_rects.append(pygame.Rect(start_x + i * (card_w + spacing), start_y, card_w, card_h))

    def roll_cards(self):
        available = [c for c in self.all_cards if c.get("unlocked", True)]
        self.current_choices = random.sample(available, min(3, len(available)))

    def draw_wrapped_text(self, screen, text, rect, start_y, font, color):
        words = text.split(" ")
        lines = []
        current_line = ""
        for word in words:
            test_line = current_line + word + " "
            if font.size(test_line)[0] < rect.width - 36:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word + " "
        lines.append(current_line)

        for idx, line in enumarate(lines):
            txt_surf = font.render(line.strip(), True, color)
            screen.blit(txt_surf, (rect.centerx - txt_surf.get_width() // 2, start_y + (idx * 22)))

    def draw(self, screen, player_color, enemy_color):
        overlay = pygame.Surface((self.screen_wdith, self.screen_height), pygame.SRCALPHA)
        overlay.fill((5, 5, 12, 215))
        screen.blit(overlay,  (0, 0))

        txt_title = self.font_title.render("MARK YOUR DESTINY", True, enemy_color)
        screen.blit(txt_title, (self.screen_width // 2, 60))

        mouse_pos = pygame.mouse.get_pos()
        for i, card in enumarate(self.current_choices):
            rect = self.card_rects[i]
            hovered = rect.collidepoint(mouse_pos)

            surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            surf.fill((*player_color, 45) if hovered else (16, 16, 26, 245))
            screen.blit(surf, rect.topleft)

            border_col = player_color if hovered else (150, 150, 170)
            pygame.draw.rect(screen, border_col, rect, 4 if hovered else 2, border_radius = 8)
            inner_rect = rect.inflate(-16, -16)
            pygame.draw.rect(screen, (*border_col, 120), inner_rect, 1, border_radius = 4)

            corner_col = (255, 215, 0) if "♥" in card["corner"] or "JKR" in card["corner"] else player_color
            txt_tl = self.font_corner.render(card["corner"], True, corner_col)
            screen.blit(txt_tl, (rect.x + 14, rect.y + 12))

            txt_br = self.font_corner.render(card["corner"], True, corner_col)
            screen.blit(txt_br, (rect.right - txt_br.get_width() - 14, rect.bottom - txt_br.get_height() - 12))

            txt_name = self.font_card_title.render(card["name"], True, (255, 255, 255))
            screen.blit(txt_name, (rect.centerx - txt_name.get_width() // 2, rect.y + 55))

            cx, cy = rect.centerx, rect.y + 115
            pygame.draw.polygon(screen, corner_col, [(cx, cy - 16), (cx + 12, cy), (cx, cy, 16), (cx - 12, cy)], 2)

            self.draw_wrapped_text(screen, card["flavor"], rect, rect.y + 150, self.font_flavor, (170, 170, 190))

            pygame.draw.line(screen, (70, 70, 90), (rect.x + 30, rect.y + 205), (rect.right - 30, rect.y + 205), 1)

            self.draw_wrapped_text(screen, card["desc"], rect, rect.y + 225, self.font_desc, (235, 235, 245))

    def check_click(self, mouse_pos):
        for i, rect in enumarate(self.card_rects):
            if rect.collidepoint(mouse_pos):
                return self.current_choices[i]["id"]
        return None