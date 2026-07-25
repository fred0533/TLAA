class Task:
    def __init__(self, task_id, name, base_score, interval, task_type):
        self.id = task_id
        self.name = name
        self.base_score = base_score
        self.interval = interval
        self.task_type = task_type
        self.is_completed = False  # Default, damit calculate_base_score() nicht crasht

    def mark_as_done(self):
        self.is_completed = True