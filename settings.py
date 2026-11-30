"""Central configuration for the Alien Invasion game."""
import os


class Settings:
    """Stores every adjustable game parameter in one place."""

    MODE_CLASSIC = "classic"
    MODE_SIDEWAYS = "sideways"

    def __init__(self):
        """Initialize all static game settings."""
        # Screen settings
        self.screen_width = 1100
        self.screen_height = 700
        self.bg_color = (4, 6, 20)
        self.fps = 60

        # Ship settings
        self.ship_speed_factor = 6.0
        self.ship_width = 80
        self.ship_height = 80
        self.ship_margin = 20
        self.turbo_multiplier = 2

        # Bullet settings
        self.bullet_speed_factor = 12.0
        self.bullet_width = 6
        self.bullet_height = 24
        self.bullet_color = (0, 255, 255)
        self.bullets_allowed = 3

        # Alien settings
        self.fleet_drop_speed = 20
        self.ship_limit = 3
        self.speedup_scale = 1.2
        self.score_scale = 1.5

        # Game mode: classic (bottom, left/right) or sideways (left, up/down)
        self.game_mode = self.MODE_CLASSIC

        # Settings that change during the game
        self.show_controls = True
        self.initialize_dynamic_settings()

        # HUD colors
        self.hud_text_color = (170, 235, 255)
        self.hud_accent_color = (255, 80, 150)
        self.hud_panel_color = (10, 16, 40, 170)

        # Asset paths (always relative to this file, not to the terminal)
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.assets_dir = os.path.join(base_dir, "assets")
        self.ship_image_path = os.path.join(self.assets_dir, "ship.png")
        self.shoot_sound_path = os.path.join(
            self.assets_dir, "sounds", "shoot.wav")

    def initialize_dynamic_settings(self):
        """Reset the settings that change as the game progresses."""
        self.alien_speed_factor = 1.5
        self.fleet_direction = 1  # 1 = right / down, -1 = left / up
        self.alien_points = 50

    def increase_speed(self):
        """Make the game harder after the fleet has been destroyed."""
        self.alien_speed_factor *= self.speedup_scale
        self.alien_points = int(self.alien_points * self.score_scale)

    @property
    def is_sideways(self):
        """Return True when the sideways shooter mode is active."""
        return self.game_mode == self.MODE_SIDEWAYS

    def toggle_mode(self):
        """Switch between classic and sideways game modes."""
        if self.is_sideways:
            self.game_mode = self.MODE_CLASSIC
        else:
            self.game_mode = self.MODE_SIDEWAYS
