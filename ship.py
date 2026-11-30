"""Player ship: image loading, movement, turbo and drawing."""
import random

import pygame


class Ship:
    """Represents the player's spaceship in both game modes."""

    # Engine positions inside ship.png (as fractions of image size)
    ENGINE_X_FRACTIONS = (67 / 160, 93 / 160)
    ENGINE_Y_FRACTION = 153 / 160

    def __init__(self, ai_settings, screen):
        """Load the ship image and set the starting position."""
        self.ai_settings = ai_settings
        self.screen = screen
        self.screen_rect = screen.get_rect()

        self.base_image = self._load_image()
        self.image = self.base_image
        self.rect = self.image.get_rect()

        # Movement flags
        self.moving_right = False
        self.moving_left = False
        self.moving_up = False
        self.moving_down = False
        self.turbo = False

        self.sideways = False
        # Float coordinate along the axis of movement
        self.center = 0.0
        self.set_mode(ai_settings.game_mode)

    def _load_image(self):
        """Load ship.png and scale it; use a simple fallback if missing."""
        size = (self.ai_settings.ship_width, self.ai_settings.ship_height)
        try:
            image = pygame.image.load(
                self.ai_settings.ship_image_path).convert_alpha()
        except (pygame.error, FileNotFoundError):
            image = self._build_fallback_image()
        return pygame.transform.scale(image, size)

    @staticmethod
    def _build_fallback_image():
        """Draw a basic triangular ship in case the PNG cannot be loaded."""
        image = pygame.Surface((160, 160), pygame.SRCALPHA)
        points = [(80, 5), (150, 150), (80, 120), (10, 150)]
        pygame.draw.polygon(image, (90, 200, 255), points)
        return image

    def set_mode(self, mode):
        """Rotate and place the ship for the given game mode."""
        self.sideways = mode == self.ai_settings.MODE_SIDEWAYS
        self.moving_right = False
        self.moving_left = False
        self.moving_up = False
        self.moving_down = False

        margin = self.ai_settings.ship_margin
        if self.sideways:
            # Rotate clockwise so the nose points to the right
            self.image = pygame.transform.rotate(self.base_image, -90)
            self.rect = self.image.get_rect()
            self.rect.left = self.screen_rect.left + margin
            self.rect.centery = self.screen_rect.centery
            self.center = float(self.rect.centery)
        else:
            self.image = self.base_image
            self.rect = self.image.get_rect()
            self.rect.centerx = self.screen_rect.centerx
            self.rect.bottom = self.screen_rect.bottom - margin
            self.center = float(self.rect.centerx)

    def current_speed(self):
        """Return the ship speed, doubled while turbo is active."""
        speed = self.ai_settings.ship_speed_factor
        if self.turbo:
            speed *= self.ai_settings.turbo_multiplier
        return speed

    def update(self):
        """Move the ship according to the flags, staying inside the screen."""
        speed = self.current_speed()
        if self.sideways:
            direction = int(self.moving_down) - int(self.moving_up)
            limit = self.screen_rect.height
            half = self.rect.height / 2
        else:
            direction = int(self.moving_right) - int(self.moving_left)
            limit = self.screen_rect.width
            half = self.rect.width / 2

        self.center += direction * speed
        self.center = max(half, min(self.center, limit - half))

        if self.sideways:
            self.rect.centery = round(self.center)
        else:
            self.rect.centerx = round(self.center)

    def _draw_flame(self, position, direction, length, outer, inner):
        """Draw one engine flame as two nested triangles."""
        perpendicular = (-direction[1], direction[0])
        half_width = self.base_image.get_width() / 20
        for scale, color in ((1.0, outer), (0.55, inner)):
            half = half_width * scale
            tip_length = length * scale
            points = [
                (position[0] + perpendicular[0] * half,
                 position[1] + perpendicular[1] * half),
                (position[0] - perpendicular[0] * half,
                 position[1] - perpendicular[1] * half),
                (position[0] + direction[0] * tip_length,
                 position[1] + direction[1] * tip_length),
            ]
            pygame.draw.polygon(self.screen, color, points)

    def _draw_flames(self):
        """Draw both engine flames; they grow and turn blue in turbo."""
        if self.turbo:
            length = random.randint(26, 38)
            outer, inner = (60, 170, 255), (220, 245, 255)
        else:
            length = random.randint(10, 16)
            outer, inner = (255, 140, 30), (255, 240, 170)

        width, height = self.base_image.get_size()
        offset_y = (self.ENGINE_Y_FRACTION - 0.5) * height
        for fraction in self.ENGINE_X_FRACTIONS:
            offset_x = (fraction - 0.5) * width
            if self.sideways:
                position = (self.rect.centerx - offset_y,
                            self.rect.centery + offset_x)
                direction = (-1, 0)
            else:
                position = (self.rect.centerx + offset_x,
                            self.rect.centery + offset_y)
                direction = (0, 1)
            self._draw_flame(position, direction, length, outer, inner)

    def blitme(self):
        """Draw the engine flames and the ship at its current location."""
        self._draw_flames()
        self.screen.blit(self.image, self.rect)
