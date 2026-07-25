import flet as ft
import datetime

class Dataview(ft.Column):
    def __init__(self, db):
        super().__init__(scroll="auto", expand=True)
        self.db = db

        self.expected_win_display = ft.Text("", size=14, italic=True)
        self.form_display = ft.Text("", size=14, weight=ft.FontWeight.W_500)
        self.clutch_display = ft.Text("", size=14)
        self.consistency_display = ft.Text("", size=14)

        self.controls = [
            self.expected_win_display,
            self.form_display,
            self.clutch_display,
            self.consistency_display]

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

        self.update()
