import pygame
from Menu import Menu
from game.Table import Table

def draw_pause_menu(screen, buttons):
    """תפריט פאוז מעל המשחק"""
    font = pygame.font.SysFont("Arial", 48)
    small_font = pygame.font.SysFont("Arial", 32)

    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    title = font.render("Paused", True, (255, 255, 255))
    screen.blit(title, title.get_rect(center=(screen.get_width() // 2, 150)))

    for text, rect in buttons.items():
        pygame.draw.rect(screen, (50, 50, 200), rect, border_radius=10)
        label = small_font.render(text, True, (255, 255, 255))
        screen.blit(label, label.get_rect(center=rect.center))

def draw_rules_menu(screen):
    """מציג את חוקי המשחק"""
    font = pygame.font.SysFont("Arial", 24)
    title_font = pygame.font.SysFont("Arial", 42, bold=True)

    rules = [
        "",
        "1. Each player is assigned a type (solid or striped) after potting the first ball.",
        "2. A player must only pot their assigned type of balls.",
        "3. Potting the opponent's ball is considered a foul.",
        "4. If the cue ball is potted – it's 'ball in hand' for the next player.",
        "5. The first ball hit must be your own type – otherwise it's a foul.",
        "6. The black ball (8) can only be potted after all your balls are cleared.",
        "7. Potting the 8-ball early results in an immediate loss.",
        "",
        "Press ESC to return to the menu."
    ]

    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 245))
    screen.blit(overlay, (0, 0))

    title = title_font.render("Game Rules", True, (255, 255, 0))
    screen.blit(title, title.get_rect(center=(screen.get_width() // 2, 80)))

    y = 150
    for line in rules:
        line_surface = font.render(line, True, (255, 255, 255))
        screen.blit(line_surface, (60, y))
        y += 35

def main():
    pygame.init()
    screen = pygame.display.set_mode((1000, 600))
    pygame.display.set_caption("8Ball Pool")

    clock = pygame.time.Clock()
    menu = Menu(screen)
    table = None
    paused = False
    running = True
    game_started = False
    showing_rules = False
    frozen = None  # תמונת המשחק ברגע העצירה

    pause_buttons = {
        "Resume": pygame.Rect(400, 250, 200, 50),
        "Main Menu": pygame.Rect(400, 320, 200, 50),
        "Exit Game": pygame.Rect(400, 390, 200, 50),
    }

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if showing_rules:
                    showing_rules = False
                    menu.show_rules = False
                elif game_started and table.game_over:
                    # המשחק נגמר – חזרה לתפריט
                    game_started = False
                    menu = Menu(screen)
                elif game_started:
                    paused = not paused
                    table.cue.charging = False
                    frozen = screen.copy()

            if not game_started:
                if not showing_rules and menu.handle_event(event):
                    game_started = True
                    table = Table(screen, is_vs_bot=menu.vs_bot, difficulty=menu.difficulty)
            elif paused:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()
                    if pause_buttons["Resume"].collidepoint(pos):
                        paused = False
                    elif pause_buttons["Main Menu"].collidepoint(pos):
                        game_started = False
                        paused = False
                        menu = Menu(screen)
                    elif pause_buttons["Exit Game"].collidepoint(pos):
                        pygame.quit()
                        return
            else:
                table.handle_event(event)

        # ציור
        if not game_started:
            if menu.show_rules or showing_rules:
                showing_rules = True
                menu.draw()
                draw_rules_menu(screen)
            else:
                menu.draw()
        elif paused:
            screen.blit(frozen, (0, 0))
            draw_pause_menu(screen, pause_buttons)
        else:
            table.draw()

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
