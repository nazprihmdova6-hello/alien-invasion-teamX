"""Alien Invasion: main entry point of the game."""
import pygame
from pygame.sprite import Group

import game_functions as gf
from asset_generator import ensure_assets
from game_stats import GameStats
from settings import Settings
from ship import Ship


def run_game():
    """Initialize the game and run the main loop at 60 FPS."""
    pygame.init()
    ai_settings = Settings()
    screen = pygame.display.set_mode(
        (ai_settings.screen_width, ai_settings.screen_height))
    pygame.display.set_caption("Alien Invasion")

    ensure_assets(ai_settings)
    stats = GameStats(ai_settings)
    ship = Ship(ai_settings, screen)
    bullets = Group()
    aliens = Group()
    gf.create_fleet(ai_settings, screen, aliens)
    clock = pygame.time.Clock()

    while True:
        gf.check_events(ai_settings, screen, stats, ship, aliens, bullets)
        if stats.game_active:
            ship.update()
            gf.update_bullets(ai_settings, screen, stats, ship, aliens,
                              bullets)
            gf.update_aliens(ai_settings, screen, stats, ship, aliens,
                             bullets)
        gf.update_screen(ai_settings, screen, stats, ship, aliens, bullets)
        clock.tick(ai_settings.fps)


if __name__ == "__main__":
    run_game()
