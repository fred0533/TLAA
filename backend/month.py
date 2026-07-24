from backend.timeslot import TimeSlot

class Month(TimeSlot):
    def __init__(self, month_string):
        super().__init__(identifier=month_string)
        self.weeks = []  

    def add_week(self, week_object):
        self.weeks.append(week_object)

    def calculate_total_score(self):
        month_task_score = self.calculate_base_score()
        
        weeks_score = sum(week.calculate_total_score() for week in self.weeks)
        
        return month_task_score + weeks_score