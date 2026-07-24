from backend.timeslot import TimeSlot


class Week(TimeSlot):
    def __init__(self, week_string):
        super().__init__(identifier=week_string)
        self.days = []  # Eine Woche sammelt zusätzlich Tages-Objekte

    def add_day(self, day_object):
        self.days.append(day_object)

    def calculate_total_score(self):
        # 1. Eigene Wochen-Aufgaben auswerten (z.B. "Sonntags Küche putzen")
        week_task_score = self.calculate_base_score()
        
        # 2. Die Scores aller dazugehörigen Tage automatisch aufsummieren
        days_score = sum(day.calculate_total_score() for day in self.days)
        
        return week_task_score + days_score
