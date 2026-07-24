class TimeSlot:
    def __init__(self, identifier):
        # identifier kann ein Datum ('2026-07-24') oder eine Kalenderwoche ('2026-W30') sein
        self.identifier = identifier
        self.tasks = []
        self.skill_note = ""
        self.take_note = ""

    def add_task(self, task):
        self.tasks.append(task)

    def calculate_base_score(self):
        # Berechnet nur die Punkte der Aufgaben, die direkt diesem Zeitfenster zugeordnet sind
        return sum(task.base_score for task in self.tasks if task.is_completed)
