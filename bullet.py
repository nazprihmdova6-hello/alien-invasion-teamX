"""Bullet sprite fired by the player ship."""
import pygame
from pygame.sprite import Sprite


class Bullet(Sprite):
    """A glowing bullet that flies up (classic) or right (sideways)."""

    GLOW_PADDING = 10

    def __init__(self, ai_settings, screen, ship):
        """Create a bullet at the ship's top (or right) center."""
        super().__init__()
        self.screen = screen
        self.screen_rect = screen.get_rect()
        self.color = ai_settings.bullet_color
        self.speed_factor = ai_settings.bullet_speed_factor
        self.sideways = ship.sideways

        if self.sideways:
            width, height = ai_settings.bullet_height, ai_settings.bullet_width
            self.rect = pygame.Rect(0, 0, width, height)
            self.rect.centery = ship.rect.centery
            self.rect.right = ship.rect.right
            self.x = float(self.rect.x)
        else:
            width, height = ai_settings.bullet_width, ai_settings.bullet_height
            self.rect = pygame.Rect(0, 0, width, height)
            self.rect.centerx = ship.rect.centerx
            self.rect.top = ship.rect.top
            self.y = float(self.rect.y)

        self.image = self._build_glow_image()

    def _build_glow_image(self):
        """Pre-render the bullet with a soft glow around a bright core."""
        pad = self.GLOW_PADDING
        width, height = self.rect.size
        surface = pygame.Surface((width + 2 * pad, height + 2 * pad),
                                 pygame.SRCALPHA)
        radius = min(width, height) // 2 + 1

        for step, alpha in enumerate((30, 60, 110)):
            grow = pad - step * 3
            glow_rect = pygame.Rect(pad - grow, pad - grow,
                                    width + 2 * grow, height + 2 * grow)
            pygame.draw.rect(surface, (*self.color, alpha), glow_rect,
                             border_radius=radius + grow)

        core = pygame.Rect(pad, pad, width, height)
        pygame.draw.rect(surface, self.color, core, border_radius=radius)
        pygame.draw.rect(surface, (255, 255, 255), core.inflate(-2, -2),
                         border_radius=radius)
        return surface

    def update(self):
        """Move the bullet in its direction of flight."""
        if self.sideways:
            self.x += self.speed_factor
            self.rect.x = round(self.x)
        else:
            self.y -= self.speed_factor
            self.rect.y = round(self.y)

    def is_off_screen(self):
        """Return True once the bullet has left the screen."""
        if self.sideways:
            return self.rect.left >= self.screen_rect.right
        return self.rect.bottom <= 0

    def draw_bullet(self):
        """Draw the bullet (with its glow) on the screen."""
        glow_rect = self.image.get_rect(center=self.rect.center)
        self.screen.blit(self.image, glow_rect)
