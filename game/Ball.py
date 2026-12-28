import pygame
import math
import time
from Inteface.Drawable import Drawable

class Ball(Drawable):
    def __init__(self, x, y, color, number, is_striped=False, radius=13):
        """
        יצירת כדור חדש.
        :param x, y: מיקום התחלתי
        :param color: צבע עיקרי
        :param number: מספר הכדור (0 = לבן, 8 = שחור וכו')
        :param is_striped: האם הכדור מפוספס
        :param radius: רדיוס הכדור
        """
        self.x = x
        self.y = y
        self.color = color
        self.number = number
        self.is_striped = is_striped
        self.radius = radius
        self.velocity = [0, 0]  # וקטור מהירות
        self.font = pygame.font.SysFont("Arial", 16, bold=True)
        self.last_collision = {}  # מניעת התנגשויות כפולות בפריימים עוקבים

    def draw(self, screen):
        """מצייר את הכדור עם הצללה, פסים, ומספר"""
        # מסגרת לבנה
        pygame.draw.circle(screen, (255, 255, 255), (int(self.x), int(self.y)), self.radius)

        # צבע פנימי
        inner_radius = self.radius - 2
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), inner_radius)

        # פסים לכדורים מפוספסים
        if self.is_striped:
            stripe_rect = pygame.Rect(self.x - inner_radius, self.y - 4, inner_radius * 2, 8)
            pygame.draw.rect(screen, (255, 255, 255), stripe_rect)

        # צללה קלה
        shadow_color = tuple(max(0, c - 50) for c in self.color)
        pygame.draw.circle(screen, shadow_color, (int(self.x + 2), int(self.y + 2)), inner_radius, 1)

        # נקודת אור לבנה קטנה
        pygame.draw.circle(screen, (255, 255, 255), (int(self.x - 3), int(self.y - 3)), 3)

        # מספר הכדור
        if self.number >= 0:
            text = self.font.render(str(self.number), True, (0, 0, 0))
            rect = text.get_rect(center=(self.x, self.y))
            screen.blit(text, rect)

    def update(self):
        """עדכון מיקום הכדור לפי המהירות, כולל האטה עקב חיכוך"""
        self.x += self.velocity[0]
        self.y += self.velocity[1]

        # חיכוך – האטה הדרגתית
        self.velocity[0] *= 0.985
        self.velocity[1] *= 0.985

        # ברגע שהמהירות נמוכה מספיק – עוצרים
        if abs(self.velocity[0]) < 0.03:
            self.velocity[0] = 0
        if abs(self.velocity[1]) < 0.03:
            self.velocity[1] = 0

    def check_wall_collision(self, width, height, margin):
        """
        בודק האם הכדור פוגע בקירות – ומחזיר אותו פנימה
        :param width, height: גודל המסך
        :param margin: מרווח של שולחן המשחק
        """
        if self.x - self.radius < margin:
            self.x = margin + self.radius
            self.velocity[0] *= -1
        elif self.x + self.radius > width - margin:
            self.x = width - margin - self.radius
            self.velocity[0] *= -1

        if self.y - self.radius < margin:
            self.y = margin + self.radius
            self.velocity[1] *= -1
        elif self.y + self.radius > height - margin:
            self.y = height - margin - self.radius
            self.velocity[1] *= -1

    def check_collision(self, other, table=None):
        """
        בדיקת התנגשות בין שני כדורים, כולל תיקון מיקום ועדכון מהירויות.
        :param other: כדור שני
        :param table: אובייקט שולחן – לצורך שמירה על first_ball_hit
        """
        dx = other.x - self.x
        dy = other.y - self.y
        distance = math.hypot(dx, dy)
        overlap = self.radius + other.radius - distance

        if distance == 0 or overlap <= 0:
            return

        # רישום פגיעה ראשונה של הלבן בכדור
        if table and self.number == 0 and table.first_ball_hit is None and other.number != 0:
            table.first_ball_hit = other

        key = id(other)
        now = time.time()
        if key in self.last_collision and now - self.last_collision[key] < 0.015:
            return
        self.last_collision[key] = now

        # תיקון חפיפה (שתי הכדורים נהדפים אחורה לפי המרחק)
        push_x = dx / distance * (overlap / 2)
        push_y = dy / distance * (overlap / 2)
        self.x -= push_x
        self.y -= push_y
        other.x += push_x
        other.y += push_y

        # חישוב מהירות חדשה לפי שמירת תנע (מניח מסות שוות)
        nx = dx / distance
        ny = dy / distance

        # רכיב טנגנציאלי (מאונך לנורמל)
        tx = -ny
        ty = nx

        # פירוק המהירויות לנורמל וטנגנציאלי
        v1n = self.velocity[0] * nx + self.velocity[1] * ny
        v1t = self.velocity[0] * tx + self.velocity[1] * ty
        v2n = other.velocity[0] * nx + other.velocity[1] * ny
        v2t = other.velocity[0] * tx + other.velocity[1] * ty

        # חילוף מהירויות על הציר הנורמלי בלבד
        v1n_after = v2n
        v2n_after = v1n

        # חיבור חזרה לווקטורי מהירות
        self.velocity[0] = v1n_after * nx + v1t * tx
        self.velocity[1] = v1n_after * ny + v1t * ty
        other.velocity[0] = v2n_after * nx + v2t * tx
        other.velocity[1] = v2n_after * ny + v2t * ty
    