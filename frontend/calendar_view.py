import flet as ft
from datetime import datetime, date
calendar = __import__("calendar")

class CalendarView(ft.Column):
    def __init__(self, db, on_select_date=None):
        super().__init__()
        self.db = db
        self.on_select_date = on_select_date
        
        self.current_year = datetime.now().year
        self.current_month = datetime.now().month
        
        self.expand = True
        self.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        
        self.header_text = ft.Text(size=20, weight=ft.FontWeight.BOLD)
        self.grid = ft.GridView(
            expand=True,
            runs_count=7,
            max_extent=50,
            spacing=5,
            run_spacing=5,
            padding=10
        )
        
        self.controls = [
            ft.Row(
                [
                    ft.IconButton(icon=ft.Icons.CHEVRON_LEFT, on_click=self.prev_month),
                    self.header_text,
                    ft.IconButton(icon=ft.Icons.CHEVRON_RIGHT, on_click=self.next_month),
                ],
                alignment=ft.MainAxisAlignment.CENTER
            ),
            ft.Container(
                content=self.grid,
                expand=True,
                padding=10,
                border_radius=10
            )
        ]

    def did_mount(self):
        # Wird erst aufgerufen, wenn das Control sicher auf der Seite ist
        self.update_calendar()

    def update_calendar(self):
        month_name = calendar.month_name[self.current_month]
        self.header_text.value = f"Historie: {month_name} {self.current_year}"
        
        self.grid.controls.clear()
        
        days_header = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
        for d in days_header:
            self.grid.controls.append(
                ft.Container(
                    content=ft.Text(d, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                    alignment=ft.alignment.Alignment(0, 0),
                    height=30
                )
            )
            
        try:
            month_history = self.db.get_month_history(self.current_year, self.current_month)
        except Exception:
            month_history = {}
            
        cal = calendar.Calendar(firstweekday=0)
        month_days = cal.monthdayscalendar(self.current_year, self.current_month)
        
        for week in month_days:
            for day in week:
                if day == 0:
                    self.grid.controls.append(ft.Container())
                else:
                    date_str = f"{self.current_year}-{self.current_month:02d}-{day:02d}"
                    status = month_history.get(date_str, None)
                    
                    bg_color = "grey"
                    if status == 1:
                        bg_color = "green"
                    elif status == 0:
                        bg_color = "red"
                        
                    def on_day_click(e, d_str=date_str):
                        if self.on_select_date:
                            self.on_select_date(d_str)

                    day_container = ft.Container(
                        content=ft.Text(str(day), text_align=ft.TextAlign.CENTER),
                        alignment=ft.alignment.Alignment(0, 0),
                        bgcolor=bg_color,
                        border_radius=8,
                        ink=True,
                        on_click=on_day_click
                    )
                    self.grid.controls.append(day_container)
                    
        if self.page:
            self.update()

    def prev_month(self, e):
        self.current_month -= 1
        if self.current_month < 1:
            self.current_month = 12
            self.current_year -= 1
        self.update_calendar()

    def next_month(self, e):
        self.current_month += 1
        if self.current_month > 12:
            self.current_month = 1
            self.current_year += 1
        self.update_calendar()