import pygame
import math

from game.Ball import Ball
from game.Cue import Cue
from game.PlayerTracker import PlayerTracker
from game.BotPlayer import BotPlayer
from Inteface.Drawable import Drawable
class Table(Drawable):
    def __init__(self, screen, is_vs_bot=False, difficulty="Easy"):
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.margin = 40

        # צבעים ומידות שולחן
        self.table_color = (0, 100, 0)
        self.frame_color = (90, 40, 10)
        self.pocket_radius = 18

        # שחקנים
        self.current_player = 1
        self.trackers = {
            1: PlayerTracker(1),
            2: PlayerTracker(2)
        }
        self.player_types = {1: None, 2: None}

        # בוט
        self.is_vs_bot = is_vs_bot
        self.difficulty = difficulty
        self.bot_think_time = 0
        if is_vs_bot:
            self.bot = BotPlayer(difficulty, self)

        # מצב משחק
        self.can_shoot = True
        self.shot_taken = False
        self.ball_in_hand = False
        self.game_over = False
        self.winner = None

        # חוקיות
        self.first_ball_hit = None
        self.foul_committed = False
        self.turn_checked = False
        self.retain_turn = False
        self.open_table = True  # האם הסוגים עוד לא חולקו בתחילת המכה

        # הודעת ניצחון
        self.black_pot_time = None
        self.show_win_message = False
        self.winner_reason = ""
        self.pending_game_over = False

        # מי שיחק על ה-8 לפני המכה הנוכחית
        self.cleared_before_shot = set()

        # דגל חדש: האם הבוט ירה בתורו
        self.bot_shot_taken = False

        # יצירת כיסים וכדורים
        self.pockets = self._create_pockets()
        self.balls = self._create_balls()
        cue_ball = next(ball for ball in self.balls if ball.number == 0)
        self.cue = Cue(cue_ball)

    def _create_pockets(self):
        return [
            (self.margin, self.margin),
            (self.width // 2, self.margin),
            (self.width - self.margin, self.margin),
            (self.margin, self.height - self.margin),
            (self.width // 2, self.height - self.margin),
            (self.width - self.margin, self.height - self.margin),
        ]

    def _create_balls(self):
        colors = [
            (255, 0, 0), (255, 165, 0), (255, 255, 0),
            (0, 128, 0), (0, 0, 255), (75, 0, 130),
            (128, 0, 128), (0, 0, 0),
            (255, 0, 0), (255, 165, 0), (255, 255, 0),
            (0, 128, 0), (0, 0, 255), (75, 0, 130), (128, 0, 128)
        ]
        balls = []
        start_x = self.width // 2 + 100
        start_y = self.height // 2
        # סידור חוקי: 8 במרכז, ובפינות האחוריות כדור מלא וכדור מפוספס
        rack = iter([1, 9, 2, 10, 8, 3, 4, 11, 5, 12, 6, 13, 14, 7, 15])

        for row in range(5):
            for i in range(row + 1):
                number = next(rack)
                x = start_x + row * 25
                y = start_y - row * 13 + i * 26
                is_striped = number >= 9
                balls.append(Ball(x, y, colors[number - 1], number, is_striped))

        balls.append(Ball(self.width // 4, self.height // 2, (255, 255, 255), 0))  # כדור לבן
        return balls

    def _is_free_spot(self, x, y):
        """האם אפשר להניח את הכדור הלבן בנקודה הזו"""
        cue_ball = self.cue.cue_ball
        edge = self.margin + cue_ball.radius
        if not (edge <= x <= self.width - edge and edge <= y <= self.height - edge):
            return False
        if any(math.hypot(x - px, y - py) < self.pocket_radius + cue_ball.radius for px, py in self.pockets):
            return False
        return all(math.hypot(x - b.x, y - b.y) >= cue_ball.radius + b.radius
                   for b in self.balls if b is not cue_ball)

    def _reset_cue_ball(self):
        """מחזיר את הלבן לנקודת הפתיחה, או לנקודה הפנויה הקרובה אליה"""
        x, y = self.width // 4, self.height // 2
        spots = [(x, y + step * sign) for step in range(0, y - self.margin, 5) for sign in (1, -1)]
        cue_ball = self.cue.cue_ball
        cue_ball.x, cue_ball.y = next((s for s in spots if self._is_free_spot(*s)), (x, y))
        cue_ball.velocity = [0, 0]

    def handle_event(self, event):
        # מניעת פעולות כאשר המשחק נגמר
        if self.game_over or self.pending_game_over:
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.cue.increase_power()
            elif event.key == pygame.K_DOWN:
                self.cue.decrease_power()

        # "Ball in hand" – הזזת כדור לבן (רק לשחקן האנושי בתורו)
        if self.ball_in_hand and self.can_shoot and (not self.is_vs_bot or self.current_player == 1):
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                x, y = event.pos
                if self._is_free_spot(x, y):
                    self.cue.cue_ball.x = x
                    self.cue.cue_ball.y = y
                    self.ball_in_hand = False
                return  # הלחיצה הזו רק מניחה את הכדור, המכה בלחיצה הבאה

        # ירייה רגילה - רק אם זה תור השחקן האנושי
        if self.can_shoot and (not self.is_vs_bot or self.current_player == 1):
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.cue.charging = True
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self.cue.shoot():
                    self.can_shoot = False
                    self.shot_taken = True

    def draw(self):
        self._draw_table()
        self._handle_physics_and_collisions()
        self._handle_turns()
        self._draw_ui()

        # טיפול בהשהייה לפני הודעת ניצחון
        if self.pending_game_over:
            if pygame.time.get_ticks() - self.black_pot_time >= 3000:
                self.game_over = True
                self.show_win_message = True
                self.pending_game_over = False

        if self.game_over and self.show_win_message:
            self._draw_game_over()

    def _draw_table(self):
        pygame.draw.rect(self.screen, self.frame_color, (0, 0, self.width, self.height))
        pygame.draw.rect(self.screen, self.table_color,
                         (self.margin, self.margin, self.width - 2 * self.margin, self.height - 2 * self.margin))

        for pocket in self.pockets:
            pygame.draw.circle(self.screen, (0, 0, 0), pocket, self.pocket_radius)

    def _handle_physics_and_collisions(self):
        # עדכון עוצמה לפי העכבר
        if self.cue.charging:
            dx = pygame.mouse.get_pos()[0] - self.cue.cue_ball.x
            dy = pygame.mouse.get_pos()[1] - self.cue.cue_ball.y
            self.cue.power = min(math.hypot(dx, dy), self.cue.max_power)

        balls_to_remove = []

        for i, ball1 in enumerate(self.balls):
            for j in range(i + 1, len(self.balls)):
                ball2 = self.balls[j]
                ball1.check_collision(ball2, self)

        for ball in self.balls:
            ball.update()
            ball.check_wall_collision(self.width, self.height, self.margin)

            # בדיקת כיס
            for pocket in self.pockets:
                if math.hypot(ball.x - pocket[0], ball.y - pocket[1]) < self.pocket_radius + 3:
                    self._handle_pocket(ball, balls_to_remove)
                    break

            ball.draw(self.screen)

        for ball in balls_to_remove:
            if ball in self.balls:
                self.balls.remove(ball)

    def _handle_pocket(self, ball, balls_to_remove):
        if ball.number == 0:
            # פגיעה בכדור לבן
            self._reset_cue_ball()
            self.ball_in_hand = True
            self.foul_committed = True
        elif ball.number == 8:
            tracker = self.trackers[self.current_player]
            # כל עוד לא חולקו סוגים, אף אחד לא סיים את הכדורים שלו
            if tracker.ball_type is None or tracker.remaining_balls():
                self.winner = 3 - self.current_player
                self.winner_reason = f"Player {self.current_player} potted the 8-ball too early!\nPlayer {self.winner} wins!"
            else:
                self.winner = self.current_player
                self.winner_reason = f"Player {self.current_player} wins by potting all balls and the 8-ball!"
            balls_to_remove.append(ball)
            self.black_pot_time = pygame.time.get_ticks()
            self.show_win_message = False
            self.pending_game_over = True
        else:
            # אם טרם נבחר סוג, קבע סוג לפי הכדור הראשון שהוכנס
            if self.player_types[1] is None and self.player_types[2] is None:
                self._assign_player_types(ball)
                self.retain_turn = True  # השאר את התור אצל השחקן
                self.trackers[self.current_player].pot_ball(ball.number)
            else:
                # אם הכנסת כדור שלך
                if self.player_types[self.current_player] == ('striped' if ball.is_striped else 'solid'):
                    self.retain_turn = True
                    self.trackers[self.current_player].pot_ball(ball.number)
                else:
                    # הכנסת כדור של היריב (במכה שבה חולקו הסוגים זו לא עבירה)
                    if not self.open_table:
                        self.foul_committed = True
                    self.trackers[3 - self.current_player].pot_ball(ball.number)
            balls_to_remove.append(ball)

    def _assign_player_types(self, ball):
        current_type = 'striped' if ball.is_striped else 'solid'
        self.player_types[self.current_player] = current_type
        self.player_types[3 - self.current_player] = 'solid' if current_type == 'striped' else 'striped'
        self.trackers[self.current_player].set_type(ball.is_striped)
        self.trackers[3 - self.current_player].set_type(not ball.is_striped)

    def _handle_turns(self):
        if all(ball.velocity == [0, 0] for ball in self.balls):
            # עצירה מוחלטת
            self.can_shoot = True

            # מעבר תור לשחקן אנושי
            if self.shot_taken and not self.turn_checked:
                self._evaluate_turn()
                self.turn_checked = True
                self.shot_taken = False

            # מעבר תור לבוט
            if self.is_vs_bot and self.current_player == 2 and not self.game_over and not self.pending_game_over:
                if not self.bot_shot_taken:
                    if self.bot_think_time == 0:
                        self.bot_think_time = pygame.time.get_ticks()
                    elif pygame.time.get_ticks() - self.bot_think_time >= 1500:
                        self.ball_in_hand = False  # הבוט משחק מנקודת הפתיחה
                        self.bot.play_turn()
                        self.bot_shot_taken = True
                        self.bot_think_time = 0
                else:
                    if not self.turn_checked:
                        self._evaluate_turn()
                        self.turn_checked = True
                        self.bot_shot_taken = False

            # ציור המקל - רק לשחקן האנושי
            if not (self.is_vs_bot and self.current_player == 2):
                if not self.ball_in_hand:
                    self.cue.draw(self.screen, self.balls)

        else:
            self.turn_checked = False

    def _evaluate_turn(self):
        # בדיקת פגיעה ראשונה לא חוקית (אם הסוגים כבר היו מחולקים לפני המכה)
        if not self.open_table and self.first_ball_hit is not None:
            if not self._is_legal_first_hit(self.first_ball_hit):
                self.foul_committed = True

        if self.foul_committed:
            self.current_player = 3 - self.current_player
        elif self.retain_turn:
            pass  # לא מחליפים תור
        else:
            self.current_player = 3 - self.current_player

        # איפוס סטייטים לתור הבא
        self.retain_turn = False
        self.foul_committed = False
        self.first_ball_hit = None
        self.cleared_before_shot = self._cleared_players()
        self.open_table = self.player_types[1] is None

    def _cleared_players(self):
        """השחקנים שסיימו את כל הכדורים שלהם ומשחקים על ה-8"""
        return {pid for pid, t in self.trackers.items() if t.ball_type and not t.remaining_balls()}

    def _is_legal_first_hit(self, ball):
        """הכדור הראשון שנפגע: מהסוג של השחקן, או ה-8 אם סיים את כולם"""
        if self.current_player in self.cleared_before_shot:
            return ball.number == 8
        if ball.number == 8:
            return False
        return self.player_types[self.current_player] == ('striped' if ball.is_striped else 'solid')

    def _draw_ui(self):
        font = pygame.font.SysFont("Arial", 28)
        player_text = f"Player {self.current_player}'s Turn"
        type_text = self.player_types[self.current_player].capitalize() if self.player_types[self.current_player] else "Type: N/A"
        # על המסגרת, מימין לכיס האמצעי
        turn_label = font.render(f"{player_text}  |  {type_text}", True, (255, 255, 255))
        self.screen.blit(turn_label, turn_label.get_rect(midleft=(self.width // 2 + 40, self.margin // 2)))
        # כותרת יציאה בפינה שמאלית עליונה (מעל הכיס)
        font_hint = pygame.font.SysFont("Arial", 20, bold=True)
        hint_text = font_hint.render("To exit or stop game press Esc in keyboard", True, (255, 255, 255))
        # מיקום: מעט מימין ומעט מתחת לשוליים, לא על החור
        self.screen.blit(hint_text, (self.margin + 10, 10))
        # הכדור הלבן ביד השחקן
        human_turn = not (self.is_vs_bot and self.current_player == 2)
        if self.ball_in_hand and self.can_shoot and human_turn and not self.pending_game_over:
            hand = font.render("Ball in hand - click to place the cue ball", True, (255, 255, 0))
            self.screen.blit(hand, hand.get_rect(center=(self.width // 2, self.height // 2 - 120)))
        # מד עוצמה
        bar_x = self.width - 30
        bar_y = self.margin
        bar_height = self.height - 2 * self.margin
        bar_fill = int((self.cue.power / self.cue.max_power) * bar_height)
        pygame.draw.rect(self.screen, (100, 100, 100), (bar_x, bar_y, 15, bar_height))
        pygame.draw.rect(self.screen, (255, 0, 0), (bar_x, bar_y + bar_height - bar_fill, 15, bar_fill))
        pygame.draw.rect(self.screen, (255, 255, 255), (bar_x, bar_y, 15, bar_height), 2)

        # תצוגת שחקנים
        font_small = pygame.font.SysFont("Arial", 15)
        for pid in [1, 2]:
            tracker = self.trackers[pid]
            btype = tracker.ball_type or "N/A"
            potted = ','.join(map(str, tracker.potted)) if tracker.potted else "None"
            remain = ','.join(map(str, tracker.remaining_balls())) if tracker.ball_type else "?"
            info = f"Player {pid} | Type: {btype} | Potted: {potted} | Remaining: {remain}"
            self.screen.blit(font_small.render(info, True, (255, 255, 255)),
                             (70 if pid == 1 else self.width // 2 + 40, self.height - 28))

    def _draw_game_over(self):
        # מציג הודעת ניצחון עם רקע כהה
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        font = pygame.font.SysFont("Arial", 48, bold=True)
        msg = f"Player {self.winner} Wins!"
        win_text = font.render(msg, True, (255, 215, 0))
        rect = win_text.get_rect(center=(self.width // 2, self.height // 2 - 40))
        self.screen.blit(win_text, rect)
        # סיבה לניצחון/הפסד
        font_small = pygame.font.SysFont("Arial", 28)
        reason_lines = self.winner_reason.split('\n')
        for i, line in enumerate(reason_lines):
            reason_text = font_small.render(line, True, (255, 255, 255))
            reason_rect = reason_text.get_rect(center=(self.width // 2, self.height // 2 + 10 + i * 35))
            self.screen.blit(reason_text, reason_rect)
        info = font_small.render("Press ESC to return to menu", True, (255, 255, 255))
        self.screen.blit(info, info.get_rect(center=(self.width // 2, self.height // 2 + 90)))