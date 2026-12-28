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
        self.background = pygame.transform.scale(
            pygame.image.load(os.path.join("assets", "background.jpg")),
            (self.width, self.height)
        )

        # כפתורים
        self.buttons = {
            "New Game": pygame.Rect(self.width // 2 - 120, 200, 240, 70),
            "Game Rules": pygame.Rect(self.width // 2 - 120, 300, 240, 70),
            "Easy": pygame.Rect(60, self.height - 240, 180, 60),
            "Medium": pygame.Rect(60, self.height - 160, 180, 60),
            "Hard": pygame.Rect(60, self.height - 80, 180, 60),
            "VS Bot": pygame.Rect(self.width - 240, self.height - 160, 180, 50),
            "1 VS 1": pygame.Rect(self.width - 240, self.height - 90, 180, 50)
        }

    def draw(self):
        self.screen.blit(self.background, (0, 0))
        title = self.title_font.render("Snooker Game", True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(self.width // 2, 100)))

        # תצוגת מצב
        if self.vs_bot:
            bot_text = self.small_font.render("Mode: Playing VS BOT", True, (255, 255, 0))
            self.screen.blit(bot_text, (self.width - 300, self.height - 290))
            if self.difficulty:
                diff = self.small_font.render(f"Selected: {self.difficulty}", True, (255, 255, 255))
                self.screen.blit(diff, (60, self.height - 290))
        else:
            vs_text = self.small_font.render("Mode: 1 VS 1", True, (255, 255, 0))
            self.screen.blit(vs_text, (self.width - 300, self.height - 290))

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
                        self.selected_difficulty_text = ""
                    elif text == "1 VS 1":
                        self.vs_bot = False
                        self.difficulty = None
                        self.selected_difficulty_text = "1 VS 1"
                    elif text in ["Easy", "Medium", "Hard"]:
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
