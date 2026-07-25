import flet as ft

class SettingsView(ft.Column):
    def __init__(self, db, on_saved=None):
        super().__init__(expand=True, scroll="auto", horizontal_alignment=ft.CrossAxisAlignment.CENTER)
        self.db = db
        self.on_saved = on_saved

        self.daily_input = ft.TextField(label="Benötigter Score pro Tag", width=280)
        self.status_text = ft.Text("")

        self.controls = [
            ft.Text("Einstellungen", size=24, weight=ft.FontWeight.BOLD),
            ft.Divider(height=20, thickness=2),
            self.daily_input,
            ft.Text(
                "Woche, Monat und Jahr werden automatisch nach dem Serien-Prinzip "
                "ausgewertet (wie im Sport): eine Woche besteht aus 7 Tagen, ein "
                "Monat aus seinen Wochen, ein Jahr aus 12 Monaten. Sobald die "
                "Mehrheit der jeweiligen Teil-Einheiten gewonnen ist, ist die "
                "übergeordnete Einheit gewonnen. Dafür ist keine gesonderte "
                "Einstellung nötig — nur der Tages-Score entscheidet.",
                size=12,
                italic=True,
                width=280,
            ),
            ft.ElevatedButton("Speichern", on_click=self.speichern),
            self.status_text,
        ]

    def did_mount(self):
        self.lade_werte()

    def lade_werte(self):
        """Holt den aktuell gespeicherten Tages-Score aus der DB und füllt das Feld."""
        self.daily_input.value = str(self.db.get_daily_threshold())
        self.status_text.value = ""
        self.update()

    def speichern(self, e):
        try:
            daily = int(self.daily_input.value)
        except (TypeError, ValueError):
            self.status_text.value = "Bitte eine ganze Zahl eingeben."
            self.status_text.color = "red"
            self.update()
            return

        self.db.save_daily_threshold(daily)
        self.status_text.value = "Gespeichert!"
        self.status_text.color = "green"
        self.update()

        if self.on_saved:
            self.on_saved(daily)