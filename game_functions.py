"""Game helper functions: events, bullets and screen drawing."""
import sys
from time import sleep

import pygame

from alien import Alien
from background import Background
from bullet import Bullet

# Lazily created shared resources
_background = None
_shoot_sound = None
_sound_loaded = False
_fonts = {}


def quit_game():
    """Shut down Pygame and exit the program."""
    pygame.quit()
    sys.exit()


def _get_background(ai_settings):
    """Return the shared Background, creating it on first use."""
    global _background
    if _background is None:
        _background = Background(ai_settings)
    return _background


def _get_font(size, bold=False):
    """Return a cached font of the requested size."""
    key = (size, bold)
    if key not in _fonts:
        _fonts[key] = pygame.font.SysFont(
            "segoeui,arial,helvetica", size, bold=bold)
    return _fonts[key]


def _play_shoot_sound(ai_settings):
    """Play the shoot sound; stay silent if audio is unavailable."""
    global _shoot_sound, _sound_loaded
    if not _sound_loaded:
        _sound_loaded = True
        if pygame.mixer.get_init():
            try:
                _shoot_sound = pygame.mixer.Sound(
                    ai_settings.shoot_sound_path)
                _shoot_sound.set_volume(0.4)
            except (pygame.error, FileNotFoundError):
                _shoot_sound = None
    if _shoot_sound is not None:
        _shoot_sound.play()


def fire_bullet(ai_settings, screen, ship, bullets):
    """Fire a bullet if the active bullet limit has not been reached."""
    if len(bullets) < ai_settings.bullets_allowed:
        bullets.add(Bullet(ai_settings, screen, ship))
        _play_shoot_sound(ai_settings)


def get_fleet_layout(ai_settings, alien):
    """Return (columns, rows, step_x, step_y) of the fleet grid."""
    width, height = alien.rect.size
    if ai_settings.is_sideways:
        step_x, step_y = int(width * 1.6), int(height * 1.4)
        along = (ai_settings.screen_height - 2 * 40) // step_y
        return 3, max(1, along), step_x, step_y
    step_x, step_y = int(width * 1.8), int(height * 1.5)
    along = (ai_settings.screen_width - 2 * 150) // step_x
    return max(1, along), 3, step_x, step_y


def create_fleet(ai_settings, screen, aliens):
    """Create a full fleet: at the top (classic) or at the right (sideways)."""
    sample = Alien(ai_settings, screen)
    columns, rows, step_x, step_y = get_fleet_layout(ai_settings, sample)
    ai_settings.fleet_direction = 1

    for row in range(rows):
        for column in range(columns):
            alien = Alien(ai_settings, screen)
            if ai_settings.is_sideways:
                # "column" runs along the vertical axis, "row" away from the edge
                alien.x = ai_settings.screen_width - 80 - alien.rect.width \
                    - row * step_x
                alien.y = 40 + column * step_y
            else:
                alien.x = 150 + column * step_x
                alien.y = 110 + row * step_y
            alien.rect.x = round(alien.x)
            alien.rect.y = round(alien.y)
            aliens.add(alien)


def reset_round(ai_settings, screen, ship, aliens, bullets):
    """Clear the field and place a fresh fleet and ship."""
    aliens.empty()
    bullets.empty()
    create_fleet(ai_settings, screen, aliens)
    ship.set_mode(ai_settings.game_mode)


def start_new_game(ai_settings, screen, stats, ship, aliens, bullets):
    """Start a new game after Game Over."""
    ai_settings.initialize_dynamic_settings()
    stats.reset_stats()
    reset_round(ai_settings, screen, ship, aliens, bullets)


def toggle_game_mode(ai_settings, screen, ship, aliens, bullets):
    """Switch between classic and sideways modes and rebuild the field."""
    ai_settings.toggle_mode()
    reset_round(ai_settings, screen, ship, aliens, bullets)


def check_keydown_events(event, ai_settings, screen, stats, ship, aliens,
                         bullets):
    """Respond to key presses."""
    if event.key == pygame.K_RIGHT:
        ship.moving_right = True
    elif event.key == pygame.K_LEFT:
        ship.moving_left = True
    elif event.key == pygame.K_UP:
        ship.moving_up = True
    elif event.key == pygame.K_DOWN:
        ship.moving_down = True
    elif event.key == pygame.K_SPACE:
        if stats.game_active:
            fire_bullet(ai_settings, screen, ship, bullets)
    elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
        ship.turbo = True
    elif event.key == pygame.K_m:
        toggle_game_mode(ai_settings, screen, ship, aliens, bullets)
    elif event.key == pygame.K_h:
        ai_settings.show_controls = not ai_settings.show_controls
    elif event.key == pygame.K_RETURN:
        if not stats.game_active:
            start_new_game(ai_settings, screen, stats, ship, aliens, bullets)
    elif event.key == pygame.K_q:
        quit_game()


def check_keyup_events(event, ship):
    """Respond to key releases."""
    if event.key == pygame.K_RIGHT:
        ship.moving_right = False
    elif event.key == pygame.K_LEFT:
        ship.moving_left = False
    elif event.key == pygame.K_UP:
        ship.moving_up = False
    elif event.key == pygame.K_DOWN:
        ship.moving_down = False
    elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
        ship.turbo = False


def check_events(ai_settings, screen, stats, ship, aliens, bullets):
    """Respond to keypresses and window events."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            quit_game()
        elif event.type == pygame.KEYDOWN:
            check_keydown_events(event, ai_settings, screen, stats, ship,
                                 aliens, bullets)
        elif event.type == pygame.KEYUP:
            check_keyup_events(event, ship)


def check_bullet_alien_collisions(ai_settings, screen, stats, ship, aliens,
                                  bullets):
    """Destroy hit aliens, add score and start a new wave when all are gone."""
    collisions = pygame.sprite.groupcollide(bullets, aliens, True, True)
    for hit_aliens in collisions.values():
        stats.score += ai_settings.alien_points * len(hit_aliens)
    stats.high_score = max(stats.high_score, stats.score)

    if not aliens:
        bullets.empty()
        ai_settings.increase_speed()
        stats.level += 1
        create_fleet(ai_settings, screen, aliens)


def update_bullets(ai_settings, screen, stats, ship, aliens, bullets):
    """Move bullets, remove off-screen ones and handle alien hits."""
    bullets.update()
    for bullet in bullets.copy():
        if bullet.is_off_screen():
            bullets.remove(bullet)
    check_bullet_alien_collisions(ai_settings, screen, stats, ship, aliens,
                                  bullets)


def ship_hit(ai_settings, screen, stats, ship, aliens, bullets):
    """Lose a life; restart the round or end the game."""
    stats.ships_left -= 1
    if stats.ships_left > 0:
        reset_round(ai_settings, screen, ship, aliens, bullets)
        sleep(0.5)
    else:
        stats.game_active = False
        bullets.empty()


def check_fleet_edges(ai_settings, aliens):
    """Turn the whole fleet around when any alien touches an edge."""
    for alien in aliens.sprites():
        if alien.check_edges():
            for member in aliens.sprites():
                member.drop()
            ai_settings.fleet_direction *= -1
            break


def aliens_reached_end(ai_settings, screen, aliens):
    """Return True if any alien got past the ship's side of the screen."""
    screen_rect = screen.get_rect()
    for alien in aliens.sprites():
        if ai_settings.is_sideways:
            if alien.rect.left <= screen_rect.left:
                return True
        elif alien.rect.bottom >= screen_rect.bottom:
            return True
    return False


def update_aliens(ai_settings, screen, stats, ship, aliens, bullets):
    """Move the fleet and check for collisions with the ship."""
    check_fleet_edges(ai_settings, aliens)
    aliens.update()

    if pygame.sprite.spritecollideany(ship, aliens) \
            or aliens_reached_end(ai_settings, screen, aliens):
        ship_hit(ai_settings, screen, stats, ship, aliens, bullets)


def _draw_panel(ai_settings, screen, title, lines, anchor, position):
    """Draw a semi-transparent HUD panel with a title and text lines."""
    padding = 12
    gap = 4
    title_image = _get_font(24, bold=True).render(
        title, True, ai_settings.hud_accent_color)
    body_font = _get_font(18)
    line_images = [body_font.render(text, True, ai_settings.hud_text_color)
                   for text in lines]

    width = max([title_image.get_width()]
                + [image.get_width() for image in line_images]) + 2 * padding
    height = (2 * padding + title_image.get_height()
              + sum(image.get_height() + gap for image in line_images))

    panel = pygame.Surface((width, height), pygame.SRCALPHA)
    panel.fill(ai_settings.hud_panel_color)
    pygame.draw.rect(panel, ai_settings.hud_accent_color,
                     panel.get_rect(), width=1)

    y = padding
    panel.blit(title_image, (padding, y))
    y += title_image.get_height() + gap
    for image in line_images:
        panel.blit(image, (padding, y))
        y += image.get_height() + gap

    panel_rect = panel.get_rect()
    setattr(panel_rect, anchor, position)
    screen.blit(panel, panel_rect)


def draw_game_over(ai_settings, screen, stats):
    """Darken the screen and show the Game Over message."""
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    screen.blit(overlay, (0, 0))

    center_x = ai_settings.screen_width // 2
    center_y = ai_settings.screen_height // 2
    lines = (
        ("GAME OVER", 72, True, ai_settings.hud_accent_color, -60),
        (f"Score: {stats.score}    High score: {stats.high_score}",
         30, False, ai_settings.hud_text_color, 10),
        ("Press ENTER to play again  |  Q to quit",
         24, False, ai_settings.hud_text_color, 60),
    )
    for text, size, bold, color, offset in lines:
        image = _get_font(size, bold=bold).render(text, True, color)
        screen.blit(image, image.get_rect(center=(center_x,
                                                  center_y + offset)))


def draw_hud(ai_settings, screen, stats, ship, bullets):
    """Draw the status panel (left) and the controls panel (right)."""
    mode_name = "SIDEWAYS SHOOTER" if ai_settings.is_sideways \
        else "CLASSIC SHOOTER"
    turbo_text = "ON" if ship.turbo else "OFF"
    status_lines = [
        f"Score: {stats.score}",
        f"High score: {stats.high_score}",
        f"Lives: {max(stats.ships_left, 0)}    Level: {stats.level}",
        f"Mode: {mode_name}",
        f"Turbo: {turbo_text}    Bullets: {len(bullets)}/"
        f"{ai_settings.bullets_allowed}",
    ]
    _draw_panel(ai_settings, screen, "ALIEN INVASION", status_lines,
                "topleft", (15, 15))

    if ai_settings.show_controls:
        control_lines = [
            "LEFT / RIGHT : move (classic)",
            "UP / DOWN : move (sideways)",
            "SPACE : fire",
            "SHIFT (hold) : turbo x2",
            "M : switch mode",
            "H : hide / show this panel",
            "Q : quit",
        ]
        _draw_panel(ai_settings, screen, "CONTROLS", control_lines,
                    "topright", (ai_settings.screen_width - 15, 15))


def update_screen(ai_settings, screen, stats, ship, aliens, bullets):
    """Redraw everything on the screen and flip to the new frame."""
    background = _get_background(ai_settings)
    boost = ai_settings.turbo_multiplier if ship.turbo else 1
    background.update(boost)
    background.draw(screen)

    for bullet in bullets.sprites():
        bullet.draw_bullet()
    aliens.draw(screen)
    ship.blitme()
    draw_hud(ai_settings, screen, stats, ship, bullets)
    if not stats.game_active:
        draw_game_over(ai_settings, screen, stats)

    pygame.display.flip()
