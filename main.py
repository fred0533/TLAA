import flet as ft

from backend.database import DatabaseManager
from frontend.dashboard import Dashboard
from frontend.calendar_view import CalendarView

def main(page: ft.Page):
    page.title = "Think Like an Athlete"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 30

    db = DatabaseManager()

    # 1. Callback definieren, bevor die Views erstellt werden
    def handle_date_selection(date_str):
        # 1. Historische Daten ins Dashboard laden
        dashboard_view.load_historical_day(date_str)
        
        # 2. Ansicht auf Dashboard umschalten
        dashboard_view.visible = True
        calendar_view.visible = False
        btn_dashboard.disabled = True
        btn_calendar.disabled = False
        page.update()

    # 2. Views einmalig korrekt mit allen Parametern instanziieren
    dashboard_view = Dashboard(db)
    calendar_view = CalendarView(db, on_select_date=handle_date_selection)
    
    calendar_view.visible = False

    def show_dashboard(e):
        dashboard_view.visible = True
        calendar_view.visible = False
        btn_dashboard.disabled = True
        btn_calendar.disabled = False
        page.update()

    def show_calendar(e):
        dashboard_view.visible = False
        calendar_view.visible = True
        btn_dashboard.disabled = False
        btn_calendar.disabled = True
        page.update()

    # Navigation Buttons (ElevatedButton für moderne Flet-Versionen)
    btn_dashboard = ft.ElevatedButton("Roster & Dashboard", on_click=show_dashboard, disabled=True)
    btn_calendar = ft.ElevatedButton("Historie & Kalender", on_click=show_calendar, disabled=False)

    nav_bar = ft.Row([btn_dashboard, btn_calendar], alignment=ft.MainAxisAlignment.CENTER)

    # 3. Views zur Seite hinzufügen
    page.add(
        nav_bar,
        ft.Divider(height=20, thickness=2),
        dashboard_view,
        calendar_view
    )

if __name__ == "__main__":
    ft.run(main)