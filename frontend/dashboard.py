import flet as ft
import datetime

class Dashboard(ft.Column):
    def __init__(self, db):
        super().__init__(scroll="auto", expand=True)
        self.db = db

        self.daily_threshold = self.db.get_daily_threshold()

        self.daily_display = ft.Text("Tages-Status: Tag läuft", size=28, weight=ft.FontWeight.BOLD)
        self.progress_bar = ft.ProgressBar(value=0, width=400, bar_height=14, border_radius=6)
        self.streak_display = ft.Text("", size=14, italic=True)

        self.stress_label = ft.Text(
            "Wie stressig/verplant ist heute? (1 = entspannt … 5 = extrem gestresst)",
            size=12
        )
        self.stress_slider = ft.Slider(
            min=1, max=5, divisions=4, value=3, label="{value}",
            width=300, on_change=self.stress_changed
        )
        self.expected_win_display = ft.Text("", size=14, italic=True)
        self.form_display = ft.Text("", size=14, weight=ft.FontWeight.W_500)
        self.clutch_display = ft.Text("", size=14)
        self.consistency_display = ft.Text("", size=14)

        self.weekly_display = ft.Text("Woche: 0:0", size=16, weight=ft.FontWeight.W_500)
        self.monthly_display = ft.Text("Monat: 0:0", size=16, weight=ft.FontWeight.W_500)
        self.yearly_display = ft.Text("Jahr: 0:0", size=16, weight=ft.FontWeight.W_500)

        self.longterm_scoreboard = ft.Row(
            controls=[self.weekly_display, self.monthly_display, self.yearly_display],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )

        self.task_name_input = ft.TextField(label="Wie heißt die Aufgabe?", expand=True)
        self.task_score_input = ft.TextField(label="Gewichtung (unsichtbar)", width=150)
        self.title_text = ft.Text("Heutiges Roster", size=20, weight=ft.FontWeight.BOLD)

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
            self.progress_bar,
            self.streak_display,
            ft.Divider(height=10, thickness=1),
            self.stress_label,
            self.stress_slider,
            self.expected_win_display,
            self.form_display,
            self.clutch_display,
            self.consistency_display,
            self.longterm_scoreboard,
            ft.Divider(height=20, thickness=2),
            ft.Text("Neue Aufgabe ins Roster aufnehmen", size=20, weight=ft.FontWeight.BOLD),
            ft.Row([self.task_name_input, self.task_score_input]),
            ft.Row([self.interval_dropdown, self.type_dropdown, ft.ElevatedButton("Speichern", on_click=self.aufgabe_hinzufuegen)]),
            ft.Divider(height=30, thickness=2),
            self.task_board
        ]

    def did_mount(self):
        self.lade_aufgaben_in_ui()

    def update_scoreboards(self):
        heute = datetime.date.today()
        start_der_woche = heute - datetime.timedelta(days=heute.weekday())

        woche_status, woche_wins, woche_losses = self.db.get_week_status(start_der_woche)
        monat_status, monat_wins, monat_losses, monat_gesamt = self.db.get_month_status(heute.year, heute.month)
        jahr_status, jahr_wins, jahr_losses, jahr_gesamt = self.db.get_year_status(heute.year)
        streak = self.db.get_daily_streak()

        self.weekly_display.value = f"Woche: {woche_status} ({woche_wins}:{woche_losses})"
        self.monthly_display.value = f"Monat: {monat_status} ({monat_wins}:{monat_losses} von {monat_gesamt} Wochen)"
        self.yearly_display.value = f"Jahr: {jahr_status} ({jahr_wins}:{jahr_losses} von {jahr_gesamt} Monaten)"

        if streak >= 1:
            self.streak_display.value = f"🔥 {streak} {'Tag' if streak == 1 else 'Tage'} Streak"
            self.streak_display.color = "orange"
        else:
            self.streak_display.value = "Noch kein Streak – heute ist ein guter Tag dafür!"
            self.streak_display.color = None

        self.update_expected_and_form()
        self.update()

    def update_expected_and_form(self):
        """Aktualisiert die xH-Anzeige (für heute) und das Form-Barometer (letzte 14 Tage)."""
        heute_str = datetime.date.today().strftime("%Y-%m-%d")
        xh = self.db.get_expected_win_probability(heute_str)
        self.expected_win_display.value = f"Erwartete Siegwahrscheinlichkeit heute (xH): {xh * 100:.0f}%"

        summe, n = self.db.get_form_barometer(14)
        if n == 0:
            self.form_display.value = "Form-Barometer: noch keine Daten"
            self.form_display.color = None
        else:
            avg = summe / n
            self.form_display.value = f"Form-Barometer: {summe:+.1f} über {n} Tage (Ø {avg:+.2f}/Tag)"
            if summe > 0.5:
                self.form_display.color = "green"
            elif summe < -0.5:
                self.form_display.color = "red"
            else:
                self.form_display.color = None

        self.update_advanced_stats()

    def update_advanced_stats(self):
        """Aktualisiert Clutch-Faktor und Konsistenz-Score (letzte 30 Tage)."""
        stats = self.db.get_clutch_stats(fenster=30)
        gesamt_siege = stats["knappe_siege"] + stats["deutliche_siege"]
        if gesamt_siege == 0:
            self.clutch_display.value = "Clutch-Faktor: noch keine Siege in den letzten 30 Tagen"
        else:
            quote = stats["knappe_siege"] / gesamt_siege * 100
            self.clutch_display.value = (
                f"Clutch-Faktor: {stats['knappe_siege']}/{gesamt_siege} Siege knapp ({quote:.0f}%) — "
                f"{stats['deutliche_siege']} davon deutlich"
            )

        std, cv, n = self.db.get_score_consistency(fenster=30)
        if std is None:
            self.consistency_display.value = "Konsistenz-Score: noch zu wenig Daten (min. 3 Tage)"
        else:
            if cv < 0.25:
                label = "sehr konstant – klassischer Grinder"
            elif cv < 0.5:
                label = "moderat schwankend"
            else:
                label = "Boom-or-Bust"
            self.consistency_display.value = (
                f"Konsistenz-Score: {label} (Variationskoeffizient {cv:.2f}, σ={std:.1f} über {n} Tage)"
            )

    def stress_changed(self, e):
        """Wird ausgelöst, wenn der Stress-Regler für heute verschoben wird."""
        heute_str = datetime.date.today().strftime("%Y-%m-%d")
        self.db.set_daily_stress(heute_str, int(self.stress_slider.value))
        self.update_expected_and_form()
        self.update()

    def checkbox_changed(self, e):
        current_daily_score = sum(
            row.controls[0].data
            for row in self.daily_tasks_ui.controls
            if row.controls[0].value
        )

        if self.daily_threshold > 0:
            self.progress_bar.value = min(current_daily_score / self.daily_threshold, 1.0)
        else:
            self.progress_bar.value = 1.0 if current_daily_score > 0 else 0.0

        if current_daily_score >= self.daily_threshold:
            self.daily_display.color = "green"
            self.daily_display.value = "Tages-Status: TAG GEWONNEN!"
            self.progress_bar.color = "green"
            status = 1
        else:
            self.daily_display.color = "white"
            self.daily_display.value = "Tages-Status: Tag läuft"
            self.progress_bar.color = None
            status = 0

        heute_str = datetime.date.today().strftime("%Y-%m-%d")
        erledigte_aufgaben = [
            row.controls[0].label
            for task_list in (self.daily_tasks_ui, self.weekly_tasks_ui, self.monthly_tasks_ui)
            for row in task_list.controls
            if row.controls[0].value
        ]
        self.db.save_daily_snapshot(heute_str, erledigte_aufgaben, status, score=current_daily_score, threshold=self.daily_threshold)

        self.update_scoreboards()

    def _task_row(self, task, label_text, checked):
        """Baut eine Zeile aus Checkbox + Lösch-Button für eine Aufgabe."""
        cb = ft.Checkbox(
            label=label_text,
            value=checked,
            data=task.base_score,
            on_change=self.checkbox_changed,
            expand=True,
        )
        delete_btn = ft.IconButton(
            icon=ft.Icons.DELETE_OUTLINE,
            icon_size=18,
            tooltip="Aufgabe endgültig löschen",
            data=task.id,
            on_click=self.aufgabe_loeschen,
        )
        return ft.Row(controls=[cb, delete_btn], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

    def lade_aufgaben_in_ui(self):
        heute_str = datetime.date.today().strftime("%Y-%m-%d")
        _, gespeicherter_stand = self.db.get_daily_snapshot(heute_str)
        aktive_aufgaben = gespeicherter_stand if gespeicherter_stand else []

        self.stress_slider.disabled = False
        self.stress_slider.value = self.db.get_daily_stress(heute_str)

        self.daily_tasks_ui.controls.clear()
        self.weekly_tasks_ui.controls.clear()
        self.monthly_tasks_ui.controls.clear()

        gespeicherte_aufgaben = self.db.get_all_tasks()

        for task in gespeicherte_aufgaben:
            label_text = f"{task.name} ({task.task_type})"
            row = self._task_row(task, label_text, checked=(label_text in aktive_aufgaben))

            if task.interval == "Täglich":
                self.daily_tasks_ui.controls.append(row)
            elif task.interval == "Wöchentlich":
                self.weekly_tasks_ui.controls.append(row)
            elif task.interval == "Monatlich":
                self.monthly_tasks_ui.controls.append(row)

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

    def aufgabe_loeschen(self, e):
        task_id = e.control.data
        self.db.delete_task(task_id)
        self.lade_aufgaben_in_ui()

    def load_historical_day(self, date_str):
        """Zeigt den (nicht mehr editierbaren) Stand eines vergangenen Tages an."""
        status, snapshot = self.db.get_daily_snapshot(date_str)

        if status == 1:
            status_text = "Gewonnen"
        elif status == 0:
            status_text = "Verloren"
        else:
            status_text = "Keine Daten"
        self.title_text.value = f"Archiv: {date_str} ({status_text})"

        self.stress_slider.disabled = True
        self.stress_slider.value = self.db.get_daily_stress(date_str)

        xh = self.db.get_expected_win_probability(date_str)
        self.expected_win_display.value = f"Damalige erwartete Siegwahrscheinlichkeit (xH): {xh * 100:.0f}%"

        perf = self.db.get_performance_over_expected(date_str)
        margin = self.db.get_day_margin_ratio(date_str)
        margin_text = f" | Marge: {margin * 100:+.0f}%" if margin is not None else ""
        if perf is not None:
            self.form_display.value = f"Performance an diesem Tag: {perf:+.2f} (Ist − xH){margin_text}"
            self.form_display.color = "green" if perf > 0 else ("red" if perf < 0 else None)
        else:
            self.form_display.value = f"Marge: {margin * 100:+.0f}%" if margin is not None else ""
            self.form_display.color = None

        self.clutch_display.value = ""
        self.consistency_display.value = ""

        self.daily_tasks_ui.controls.clear()
        self.weekly_tasks_ui.controls.clear()
        self.monthly_tasks_ui.controls.clear()

        if snapshot is not None:
            alle_aufgaben = self.db.get_all_tasks()
            for task in alle_aufgaben:
                label_text = f"{task.name} ({task.task_type})"
                cb = ft.Checkbox(
                    label=label_text,
                    value=(label_text in snapshot),
                    disabled=True
                )
                row = ft.Row(controls=[cb], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                if task.interval == "Täglich":
                    self.daily_tasks_ui.controls.append(row)
                elif task.interval == "Wöchentlich":
                    self.weekly_tasks_ui.controls.append(row)
                elif task.interval == "Monatlich":
                    self.monthly_tasks_ui.controls.append(row)

        self.update()

    def load_live_today(self):
        """Schaltet das Dashboard wieder auf den Live-Modus für heute zurück"""
        self.title_text.value = "Heutiges Roster"
        self.lade_aufgaben_in_ui()
        self.update()

    def update_daily_threshold(self, daily):
        """Wird von der Settings-Seite aufgerufen, wenn ein neuer Tages-Score gespeichert wurde."""
        self.daily_threshold = daily
        self.checkbox_changed(None)