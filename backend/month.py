from backend.timeslot import TimeSlot

class Month(TimeSlot):
    def __init__(self, month_string):
        super().__init__(identifier=month_string)
        self.weeks = []  # Ein Monat sammelt Wochen-Objekte

    def add_week(self, week_object):
        self.weeks.append(week_object)

    def calculate_total_score(self):
        # 1. Eigene Monats-Aufgaben auswerten (z.B. "Abo kündigen")
        month_task_score = self.calculate_base_score()
        
        # 2. Die Scores aller dazugehörigen Wochen aufsummieren
        weeks_score = sum(week.calculate_total_score() for week in self.weeks)
        
        return month_task_score + weeks_score