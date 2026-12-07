import pygame
import random

class CardDraftMenu:
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width 
        self.screen_height = screen_height

        self.font_title = pygame.font.SysFont("Arial", 40, bold = True)