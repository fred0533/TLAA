class Task:
    def __init__(self, name, base_score):
        self.name = name
        self.base_score = base_score
        self.is_completed = False

    def mark_as_done(self):
        self.is_completed = True





