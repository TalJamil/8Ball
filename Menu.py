import pygame
import os

class Menu:
    def __init__(self, screen, is_vs_bot=False):
        self.screen = screen
        self.width, self.height = screen.get_size()

        # מצב
        self.vs_bot = is_vs_bot
        self.difficulty = None
        self.selected_difficulty_text = "1 VS 1"
        self.new_game_selected = False
        self.show_rules = False

        # עיצוב
        self.font = pygame.font.SysFont("Arial", 42)
        self.title_font = pygame.font.SysFont("Arial", 70)
        self.small_font = pygame.font.SysFont("Arial", 32)
        self.button_color = (30, 100, 50)
        self.hover_color = (60, 180, 90)
        self.background = pygame.transform.smoothscale(
            pygame.image.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "background.jpg")),
            (self.width, self.height)
        )

        # כפתורים
        self.buttons = {
            "New Game": pygame.Rect(self.width // 2 - 120, 165, 240, 65),
            "Game Rules": pygame.Rect(self.width // 2 - 120, 245, 240, 65),
            "Easy": pygame.Rect(20, self.height - 230, 155, 60),
            "Medium": pygame.Rect(20, self.height - 155, 155, 60),
            "Hard": pygame.Rect(20, self.height - 80, 155, 60),
            "VS Bot": pygame.Rect(self.width - 175, self.height - 155, 155, 60),
            "1 VS 1": pygame.Rect(self.width - 175, self.height - 80, 155, 60)
        }

    def draw(self):
        self.screen.blit(self.background, (0, 0))
        title = self.title_font.render("8Ball Pool", True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(self.width // 2, 90)))

        # תצוגת מצב
        if self.vs_bot:
            mode = f"Mode: VS BOT ({self.difficulty})"
        else:
            mode = "Mode: 1 VS 1"
        mode_text = self.small_font.render(mode, True, (255, 255, 0))
        self.screen.blit(mode_text, mode_text.get_rect(center=(self.width // 2, 345)))

        # ציור כפתורים
        mouse = pygame.mouse.get_pos()
        for text, rect in self.buttons.items():
            color = self.hover_color if rect.collidepoint(mouse) else self.button_color
            pygame.draw.rect(self.screen, color, rect, border_radius=10)
            label = self.font.render(text, True, (255, 255, 255))
            self.screen.blit(label, label.get_rect(center=rect.center))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for text, rect in self.buttons.items():
                if rect.collidepoint(event.pos):
                    if text == "New Game":
                        self.new_game_selected = True
                    elif text == "VS Bot":
                        self.vs_bot = True
                        self.difficulty = self.difficulty or "Easy"
                        self.selected_difficulty_text = self.difficulty
                    elif text == "1 VS 1":
                        self.vs_bot = False
                        self.difficulty = None
                        self.selected_difficulty_text = "1 VS 1"
                    elif text in ["Easy", "Medium", "Hard"]:
                        self.vs_bot = True  # רמת קושי רלוונטית רק נגד הבוט
                        self.difficulty = text
                        self.selected_difficulty_text = text
                    elif text == "Game Rules":
                        self.show_rules = True
                        self.new_game_selected = False

        if self.new_game_selected:
            if self.vs_bot and self.difficulty:
                return True
            elif self.selected_difficulty_text == "1 VS 1":
                return True
        return False
