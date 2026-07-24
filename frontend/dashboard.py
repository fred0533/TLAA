import flet as ft
import datetime

class Dashboard(ft.Column):
    def __init__(self, db):
        super().__init__(scroll="auto", expand=True)
        self.db = db
        
        self.daily_threshold = 100 
        self.weekly_threshold = 500
        self.monthly_threshold = 2000

        self.daily_display = ft.Text("Tages-Status: Tag läuft", size=28, weight=ft.FontWeight.BOLD)
        
        self.weekly_display = ft.Text("Woche: 0:0", size=16, weight=ft.FontWeight.W_500)
        self.monthly_display = ft.Text("Monat: 0:0", size=16, weight=ft.FontWeight.W_500)
        self.yearly_display = ft.Text("Jahr: 0:0", size=16, weight=ft.FontWeight.W_500)

        self.longterm_scoreboard = ft.Row(
            controls=[self.weekly_display, self.monthly_display, self.yearly_display],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )

        self.task_name_input = ft.TextField(label="Wie heißt die Aufgabe?", expand=True)
        self.task_score_input = ft.TextField(label="Gewichtung (unsichtbar)", width=150)
        self.title_text = ft.Text("Heutiger Status", size=20, weight=ft.FontWeight.BOLD)
        
        self.interval_dropdown = ft.Dropdown(
            label="Intervall",
            options=[
                ft.dropdown.Option("Täglich"),
                ft.dropdown.Option("Wöchentlich"),
                ft.dropdown.Option("Monatlich"),
            ],
            width=150,
            value="Täglich"
        )

        self.type_dropdown = ft.Dropdown(
            label="Typ",
            options=[
                ft.dropdown.Option("Regelmäßig"),
                ft.dropdown.Option("Einmalig"),
            ],
            width=150,
            value="Regelmäßig"
        )
        
        self.daily_tasks_ui = ft.Column()
        self.weekly_tasks_ui = ft.Column()
        self.monthly_tasks_ui = ft.Column()

        self.task_board = ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text("Tagesaufgaben", size=18, weight=ft.FontWeight.BOLD),
                        self.daily_tasks_ui
                    ],
                    expand=True
                ),
                ft.Column(
                    controls=[
                        ft.Text("Wochenaufgaben", size=18, weight=ft.FontWeight.BOLD),
                        self.weekly_tasks_ui
                    ],
                    expand=True
                ),
                ft.Column(
                    controls=[
                        ft.Text("Monatsaufgaben", size=18, weight=ft.FontWeight.BOLD),
                        self.monthly_tasks_ui
                    ],
                    expand=True
                )
            ],
            vertical_alignment=ft.CrossAxisAlignment.START
        )

        self.controls = [
            self.title_text,
            self.daily_display,
            self.longterm_scoreboard,
            ft.Divider(height=20, thickness=2),
            ft.Text("Neue Aufgabe ins Roster aufnehmen", size=20, weight=ft.FontWeight.BOLD),
            ft.Row([self.task_name_input, self.task_score_input]),
            ft.Row([self.interval_dropdown, self.type_dropdown, ft.ElevatedButton("Speichern", on_click=self.aufgabe_hinzufuegen)]),
            ft.Divider(height=30, thickness=2),
            self.task_board
        ]

    def load_historical_date(self, date_str):
        self.title_text.value = f"Historie vom {date_str}"
        # Hier die Daten für den Tag aus der DB laden...
        self.update()

    def did_mount(self):
        # Wird automatisch aufgerufen, sobald das Dashboard auf der Seite ist
        self.update_scoreboards()
        self.lade_aufgaben_in_ui()

    def update_scoreboards(self):
        heute = datetime.date.today()
        
        # Für den Monat und das Jahr nutzen wir das LIKE-Muster von SQLite (z.B. "2026-07-%")
        monat_str = heute.strftime("%Y-%m") + "-%"
        jahr_str = heute.strftime("%Y") + "-%"
        
        monat_wins, monat_losses = self.db.get_wins_losses("Täglich", monat_str)
        jahr_wins, jahr_losses = self.db.get_wins_losses("Täglich", jahr_str)
        
        # Für die Woche bestimmen wir den Montag und fragen die 7 Tage der Woche ab
        start_der_woche = heute - datetime.timedelta(days=heute.weekday())
        woche_wins = 0
        woche_losses = 0
        
        for i in range(7):
            tag_str = (start_der_woche + datetime.timedelta(days=i)).strftime("%Y-%m-%d")
            w, l = self.db.get_wins_losses("Täglich", tag_str)
            woche_wins += w
            woche_losses += l
            
        self.weekly_display.value = f"Woche: {woche_wins}:{woche_losses}"
        self.monthly_display.value = f"Monat: {monat_wins}:{monat_losses}"
        self.yearly_display.value = f"Jahr: {jahr_wins}:{jahr_losses}"
        
        self.update()

    def checkbox_changed(self, e):
        current_daily_score = sum(control.data for control in self.daily_tasks_ui.controls if control.value)
        
        if current_daily_score >= self.daily_threshold:
            self.daily_display.color = "green"
            self.daily_display.value = "Tages-Status: TAG GEWONNEN!"
        else:
            self.daily_display.color = "white"
            self.daily_display.value = "Tages-Status: Tag läuft"
            
        self.update()

    def lade_aufgaben_in_ui(self):
        aktive_aufgaben = []
        
        for task_list in [self.daily_tasks_ui, self.weekly_tasks_ui, self.monthly_tasks_ui]:
            for cb in task_list.controls:
                if cb.value:
                    aktive_aufgaben.append(cb.label)

        self.daily_tasks_ui.controls.clear()
        self.weekly_tasks_ui.controls.clear()
        self.monthly_tasks_ui.controls.clear()
        
        gespeicherte_aufgaben = self.db.get_all_tasks()

        for task in gespeicherte_aufgaben:
            label_text = f"{task.name} ({task.task_type})"
            
            cb = ft.Checkbox(
                label=label_text,
                value=(label_text in aktive_aufgaben),
                data=task.base_score, 
                on_change=self.checkbox_changed 
            )
            
            if task.interval == "Täglich":
                self.daily_tasks_ui.controls.append(cb)
            elif task.interval == "Wöchentlich":
                self.weekly_tasks_ui.controls.append(cb)
            elif task.interval == "Monatlich":
                self.monthly_tasks_ui.controls.append(cb)
        
        self.checkbox_changed(None)

    def aufgabe_hinzufuegen(self, e):
        if self.task_name_input.value and self.task_score_input.value:
            self.db.create_task(
                self.task_name_input.value, 
                int(self.task_score_input.value),
                self.interval_dropdown.value,
                self.type_dropdown.value
            )
            self.task_name_input.value = ""
            self.task_score_input.value = ""
            self.lade_aufgaben_in_ui()

    def load_historical_day(self, date_str):
        status, tasks = self.db.get_daily_snapshot(date_str)
        if tasks is not None:
            # Titel anpassen, damit man sieht, dass man im Archiv ist
            self.title_text.value = f"Archiv: {date_str} ('{'Gewonnen' if status == 1 else 'Verloren'})"
            # Hier deine UI-Elemente (Checkboxes/Tasks) mit den Werten aus 'tasks' befüllen
            # und die Checkboxes auf 'disabled=True' setzen, damit man alte Tage nicht mehr verfälschen kann!
        else:
            self.title_text.value = f"Keine Daten für {date_str}"
        self.update()

    def load_live_today(self):
        """Schaltet das Dashboard wieder auf den Live-Modus für heute zurück"""
        self.title_text.value = "Heutiges Roster"
        # UI für den aktuellen Tag laden und aktivieren
        self.update()

    def load_historical_day(self, date_str):
        self.title_text.value = f"Historie vom {date_str}"
        
        # Snapshot für das Datum aus der Datenbank holen
        snapshot = self.db.get_history_for_date(date_str)
        
        if snapshot:
            # Hier später die Checkboxen mit den Werten aus dem JSON-Snapshot füllen
            pass
        else:
            # Fallback, wenn für diesen Tag noch kein Eintrag existiert
            # Hier kannst du z. B. alle Checkboxen zurücksetzen oder einen Hinweistext anzeigen
            print(f"Kein Datensatz für {date_str} gefunden.")
            
        self.update()