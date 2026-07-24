from backend.timeslot import TimeSlot


class Day(TimeSlot):
    def __init__(self, date_string):
        # super() leitet den date_string an die Basisklasse TimeSlot weiter
        super().__init__(identifier=date_string)

    def calculate_total_score(self):
        # Für einen Tag ist der Gesamtscore einfach der Score seiner eigenen Tagesaufgaben
        return self.calculate_base_score()
