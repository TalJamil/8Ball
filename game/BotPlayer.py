import math
import random

class BotPlayer:
    """
    שחקן בוט שמחקה תור לפי רמת קושי
    Easy – אקראי לחלוטין
    Medium – יעד קרוב עם רנדום
    Hard – חישוב מסלול לכיס
    """
    def __init__(self, difficulty, table):
        self.difficulty = difficulty
        self.table = table

    def get_target_balls(self, player_type):
        """
        מחזיר רשימת כדורים חוקיים עבור השחקן
        אם לא נשארו – מנסה על ה־8
        """
        if all(
            ball.is_striped != (player_type == 'striped')
            for ball in self.table.balls
            if ball.number not in (0, 8)
        ):
            return [ball for ball in self.table.balls if ball.number == 8]

        return [
            ball for ball in self.table.balls
            if ball.number not in (0, 8) and
               (player_type is None or ball.is_striped == (player_type == 'striped'))
        ]

    def play_turn(self):
        """מבצע את תור הבוט לפי הרמה שנבחרה"""
        if not self.table.can_shoot or not self.table.is_vs_bot or self.table.current_player != 2:
            return

        cue_ball = self.table.cue.cue_ball
        player_type = self.table.player_types[2]
        balls = self.get_target_balls(player_type)

        if not balls:
            return

        if self.difficulty == "Easy":
            self._play_easy(cue_ball, balls)
        elif self.difficulty == "Medium":
            self._play_medium(cue_ball, balls)
        else:
            self._play_hard(cue_ball, balls)

        self.table.can_shoot = False

    def _play_easy(self, cue_ball, balls):
        """מכה רנדומלית לעבר כדור חוקי"""
        ball = random.choice(balls)
        dx, dy = ball.x - cue_ball.x, ball.y - cue_ball.y
        dist = math.hypot(dx, dy)
        if dist == 0:
            return
        norm_x = dx / dist + random.uniform(-0.2, 0.2)
        norm_y = dy / dist + random.uniform(-0.2, 0.2)
        power = min(dist * 0.4, 12)
        cue_ball.velocity[0] = norm_x * power
        cue_ball.velocity[1] = norm_y * power
        self.table.last_shot_target = ball

    def _play_medium(self, cue_ball, balls):
        """מכה לעבר הכדור הקרוב ביותר עם סטייה קלה"""
        ball = min(balls, key=lambda b: math.hypot(b.x - cue_ball.x, b.y - cue_ball.y))
        dx, dy = ball.x - cue_ball.x, ball.y - cue_ball.y
        dist = math.hypot(dx, dy)
        if dist == 0:
            return
        norm_x = dx / dist + random.uniform(-0.08, 0.08)
        norm_y = dy / dist + random.uniform(-0.08, 0.08)
        power = min(dist * 0.5, 13)
        cue_ball.velocity[0] = norm_x * power
        cue_ball.velocity[1] = norm_y * power
        self.table.last_shot_target = ball

    def _play_hard(self, cue_ball, balls):
        """חישוב של מסלול אופטימלי עם זווית לכיס"""
        best_shot = self._find_best_shot(cue_ball, balls)
        if not best_shot:
            # אין מסלול פנוי לכיס – מכה לעבר הכדור הקרוב
            self._play_medium(cue_ball, balls)
            return
        ball, direction, distance = best_shot
        norm_x, norm_y = direction
        power = min(distance * 0.55, 15)
        cue_ball.velocity[0] = norm_x * power
        cue_ball.velocity[1] = norm_y * power
        self.table.last_shot_target = ball

    def _find_best_shot(self, cue_ball, balls):
        """בוחר את הכדור שהכי סביר להכניס – לפי זווית ומרחק"""
        best_score = float('inf')
        best_result = None

        for ball in balls:
            for pocket in self.table.pockets:
                dx_p = pocket[0] - ball.x
                dy_p = pocket[1] - ball.y
                dist_p = math.hypot(dx_p, dy_p)
                if dist_p == 0:
                    continue

                # נקודת פגיעה – מאחורי הכדור
                impact_x = ball.x - (dx_p / dist_p) * ball.radius * 2
                impact_y = ball.y - (dy_p / dist_p) * ball.radius * 2

                dx = impact_x - cue_ball.x
                dy = impact_y - cue_ball.y
                dist = math.hypot(dx, dy)
                if dist == 0:
                    continue

                if self._is_path_blocked(cue_ball.x, cue_ball.y, impact_x, impact_y, ignore_ball=ball):
                    continue

                angle_diff = abs(math.atan2(dy_p, dx_p) - math.atan2(dy, dx))
                angle_diff = min(angle_diff, 2 * math.pi - angle_diff)
                if angle_diff > math.radians(80):
                    continue  # אי אפשר להכניס כדור בזווית כזו
                score = dist + angle_diff * 100

                if score < best_score:
                    best_score = score
                    best_result = (ball, (dx / dist, dy / dist), dist)

        return best_result

    def _is_path_blocked(self, x1, y1, x2, y2, ignore_ball=None):
        """בודק אם יש כדור שמפריע בין cue ל־impact"""
        for ball in self.table.balls:
            if ball.number == 0 or ball is ignore_ball:
                continue
            cx, cy = ball.x, ball.y
            dx, dy = x2 - x1, y2 - y1
            if dx == dy == 0:
                continue
            t = ((cx - x1) * dx + (cy - y1) * dy) / (dx * dx + dy * dy)
            t = max(0, min(1, t))
            closest_x = x1 + t * dx
            closest_y = y1 + t * dy
            dist = math.hypot(closest_x - cx, closest_y - cy)
            if dist < ball.radius * 1.8:
                return True
        return False
