import pygame

class FloatingText(pygame.sprite.Sprite):
    def __init__(self, x, y, text, color):
        super().__init__()
        self.font = pygame.font.SysFont("Arial", 22, bold = True)
        self.image = self.font.render(text, True, color)
        self.rect = self.image.get_rect(center = (x, y))

        self.alpha = 255
        self.speed_y = -1.5
        self.fade_speed = 4

    def update(self):
        self.rect.y += self.speed_y

        self.alpha -= self.fade_speed
        if self.alpha <= 0:
            self.kill()
        else:
            self.image.set_alpha(self.alpha)