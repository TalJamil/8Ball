class PlayerTracker:
    def __init__(self, player_id):
        self.player_id = player_id  # מספר השחקן (1 או 2)
        self.ball_type = None  # "solid" או "striped"
        self.potted = []  # רשימת כדורים שהשחקן הכניס

    def set_type(self, is_striped):
        self.ball_type = 'striped' if is_striped else 'solid'

    def pot_ball(self, ball_num):
        if ball_num not in self.potted:
            self.potted.append(ball_num)

    def remaining_balls(self):
        if self.ball_type is None:
            return []
        all_balls = range(1, 8) if self.ball_type == 'solid' else range(9, 16)
        return [b for b in all_balls if b not in self.potted]
