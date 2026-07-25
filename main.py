import flet as ft

from backend.database import DatabaseManager
from frontend.dashboard import Dashboard
from frontend.calendar_view import CalendarView
from frontend.settings_view import SettingsView
from frontend.dataview import Dataview

def main(page: ft.Page):
    page.title = "Think Like an Athlete"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 30

    db = DatabaseManager()

    # 1. Callback definieren, bevor die Views erstellt werden
    def handle_date_selection(date_str):
        dashboard_view.load_historical_day(date_str)
        show_dashboard(None, reset_to_today=False)

    def handle_settings_saved(daily):
        dashboard_view.update_daily_threshold(daily)

    # 2. Views einmalig korrekt mit allen Parametern instanziieren
    dashboard_view = Dashboard(db)
    calendar_view = CalendarView(db, on_select_date=handle_date_selection)
    settings_view = SettingsView(db, on_saved=handle_settings_saved)
    data_view = Dataview(db)

    calendar_view.visible = False
    settings_view.visible = False
    data_view.visible = False

    def show_dashboard(e, reset_to_today=True):
        if reset_to_today:
            # Nur auf "heute" zurückschalten, wenn der Klick direkt vom Nutzer kam
            # (nicht, wenn wir gerade aus dem Kalender einen Archiv-Tag geladen haben)
            dashboard_view.load_live_today()
        dashboard_view.visible = True
        calendar_view.visible = False
        settings_view.visible = False
        data_view.visible = False
        btn_dashboard.disabled = True
        btn_calendar.disabled = False
        page.update()

    def show_calendar(e):
        dashboard_view.visible = False
        calendar_view.visible = True
        settings_view.visible = False
        data_view.visible = False
        btn_dashboard.disabled = False
        btn_calendar.disabled = True
        page.update()

    def show_settings(e):
        dashboard_view.visible = False
        calendar_view.visible = False
        settings_view.visible = True
        btn_dashboard.disabled = False
        btn_calendar.disabled = False
        settings_view.lade_werte()  # Aktuelle Werte frisch aus der DB nachladen
        page.update()

    def show_data(e):
        dashboard_view.visible = False
        calendar_view.visible = False
        settings_view.visible = False
        data_view.visible = True
        btn_dashboard.disabled = False
        btn_calendar.disabled = False
        
        # Diese Zeile ist neu und zwingend notwendig:
        data_view.update_expected_and_form() 
        
        page.update()

    # Navigation Buttons (ElevatedButton für moderne Flet-Versionen)
    btn_dashboard = ft.ElevatedButton("Roster & Dashboard", on_click=show_dashboard, disabled=True)
    btn_calendar = ft.ElevatedButton("Historie & Kalender", on_click=show_calendar, disabled=False)
    btn_data = ft.ElevatedButton("Daten", on_click=show_data, disabled=False)
    btn_settings = ft.IconButton(icon=ft.Icons.SETTINGS, tooltip="Einstellungen", on_click=show_settings)

    # Header: Navigation mittig, Zahnrad oben rechts.
    # Der linke Platzhalter hat dieselbe Breite wie der Settings-Button,
    # damit die Navigation trotz des Zahnrads wirklich zentriert bleibt.
    header = ft.Row(
        controls=[
            ft.Container(width=48),
            ft.Row([btn_dashboard, btn_calendar, btn_data], alignment=ft.MainAxisAlignment.CENTER, expand=True),
            btn_settings,
        ]
    )

    # 3. Views zur Seite hinzufügen
    page.add(
        header,
        ft.Divider(height=20, thickness=2),
        dashboard_view,
        calendar_view,
        settings_view,
        data_view
    )

if __name__ == "__main__":
    ft.run(main)