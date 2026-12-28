import math
import pygame
from Inteface.Drawable import Drawable
class Cue(Drawable):
    def __init__(self, cue_ball):
        """
        יוצר מקל מכה (Cue) שמכוון ומכה בכדור הלבן.
        :param cue_ball: מופע של כדור הלבן
        """
        self.cue_ball = cue_ball
        self.length = 150
        self.color = (200, 200, 100)
        self.width = 6
        self.power = 50
        self.max_power = 150
        self.min_power = 10
        self.charging = False  # האם השחקן לוחץ להכנת מכה

    def increase_power(self):
        """מגדיל את עוצמת המכה עד למקסימום"""
        self.power = min(self.max_power, self.power + 1)

    def decrease_power(self):
        """מקטין את עוצמת המכה עד למינימום"""
        self.power = max(self.min_power, self.power - 1)

    def shoot(self):
        """מבצע את המכה על פי עוצמה וכיוון לעבר העכבר. מחזיר האם בוצעה מכה"""
        if not self.charging:
            return False
        self.charging = False

        mouse_x, mouse_y = pygame.mouse.get_pos()
        dx = self.cue_ball.x - mouse_x
        dy = self.cue_ball.y - mouse_y
        distance = math.hypot(dx, dy)
        if distance == 0:
            return False

        norm_x = dx / distance
        norm_y = dy / distance
        force = max(self.power, self.min_power) * 0.15
        self.cue_ball.velocity[0] = norm_x * force
        self.cue_ball.velocity[1] = norm_y * force
        return True

    def draw(self, screen, balls):
        """
        מצייר את המקל, את קו הכוונת, ואת סימון המטרה הפוטנציאלית.
        :param screen: המסך שעליו מציירים
        :param balls: כל הכדורים בזירה, לצורך זיהוי פגיעות
        """
        mouse_x, mouse_y = pygame.mouse.get_pos()
        dx = self.cue_ball.x - mouse_x
        dy = self.cue_ball.y - mouse_y
        angle = math.atan2(dy, dx)

        # חישוב קצה אחורי של המקל בהתאם לעוצמה
        cue_offset = self.power * 1.5
        length = self.length + cue_offset if self.charging else self.length
        back_x = self.cue_ball.x - math.cos(angle) * length
        back_y = self.cue_ball.y - math.sin(angle) * length

        # גוף המקל
        pygame.draw.line(screen, (139, 69, 19), (back_x, back_y),
                         (self.cue_ball.x, self.cue_ball.y), self.width)

        # קצה קדמי (לבנבן)
        tip_x = self.cue_ball.x + math.cos(angle) * 8
        tip_y = self.cue_ball.y + math.sin(angle) * 8
        pygame.draw.line(screen, (220, 220, 220), (self.cue_ball.x, self.cue_ball.y), (tip_x, tip_y), self.width)

        # כוונת אדומה – מופעלת רק כאשר בטעינה
        if self.charging:
            aim_length = 40 + self.power * 1.5
            aim_x = self.cue_ball.x + math.cos(angle) * aim_length
            aim_y = self.cue_ball.y + math.sin(angle) * aim_length
            pygame.draw.line(screen, (255, 0, 0), (self.cue_ball.x, self.cue_ball.y), (aim_x, aim_y), 2)

            # הדמיית קו פגיעה אפשרי עם כדור
            ray_origin = (self.cue_ball.x, self.cue_ball.y)
            ray_dir = (math.cos(angle), math.sin(angle))
            for ball in balls:
                if ball == self.cue_ball:
                    continue

                to_ball = (ball.x - ray_origin[0], ball.y - ray_origin[1])
                proj_length = to_ball[0] * ray_dir[0] + to_ball[1] * ray_dir[1]
                if proj_length < 0:
                    continue

                closest_point = (
                    ray_origin[0] + ray_dir[0] * proj_length,
                    ray_origin[1] + ray_dir[1] * proj_length,
                )
                dist_to_ball = math.hypot(closest_point[0] - ball.x, closest_point[1] - ball.y)
                if dist_to_ball < ball.radius:
                    # קו תכלת לנקודת מגע חזויה
                    pygame.draw.line(screen, (0, 255, 255), (self.cue_ball.x, self.cue_ball.y), closest_point, 1)
                    break
