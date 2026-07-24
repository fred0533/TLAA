import sqlite3
from dataclasses import dataclass
import json
from datetime import date

@dataclass
class Task:
    id: int
    name: str
    base_score: int
    interval: str
    task_type: str

class DatabaseManager:
    def __init__(self, db_name="athlete_tasks_v2.db"):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # Tabelle für die aktuellen Aufgaben im Roster
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                base_score INTEGER NOT NULL,
                interval TEXT NOT NULL,
                task_type TEXT NOT NULL
            )
        ''')
        
        # Automatische Bereinigung, falls noch eine alte 'history'-Tabelle mit 'won' existiert
        try:
            self.cursor.execute("SELECT won FROM history LIMIT 1")
            # Wenn kein Fehler geworfen wird, existiert die alte Spalte -> Tabelle löschen
            self.cursor.execute("DROP TABLE history")
        except Exception:
            pass # Tabelle ist entweder schon im neuen Format oder noch gar nicht da

        # Neue, saubere Tabelle für die Kalender-Snapshots und den Tagesstatus
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                date TEXT PRIMARY KEY,
                status INTEGER,
                snapshot TEXT
            )
        ''')
        self.conn.commit()

    # --- METHODEN FÜR DIE AUFGABEN (ROSTER) ---

    def create_task(self, name, base_score, interval, task_type):
        self.cursor.execute('''
            INSERT INTO tasks (name, base_score, interval, task_type)
            VALUES (?, ?, ?, ?)
        ''', (name, base_score, interval, task_type))
        self.conn.commit()

    def get_all_tasks(self):
        self.cursor.execute('SELECT * FROM tasks')
        rows = self.cursor.fetchall()
        return [Task(id=row[0], name=row[1], base_score=row[2], interval=row[3], task_type=row[4]) for row in rows]

    # --- METHODEN FÜR DIE HISTORIE (ZEITREISE & KALENDER) ---

    def save_daily_snapshot(self, day_str, tasks_list, won_status):
        """Speichert den Zustand des Tages (Tasks als JSON und ob gewonnen/verloren)"""
        tasks_json = json.dumps(tasks_list)
        self.cursor.execute("""
            INSERT OR REPLACE INTO history (date, status, snapshot) 
            VALUES (?, ?, ?)
        """, (day_str, won_status, tasks_json))
        self.conn.commit()

    def get_daily_snapshot(self, day_str):
        """Lädt den gespeicherten Zustand für einen bestimmten Tag"""
        self.cursor.execute("SELECT status, snapshot FROM history WHERE date = ?", (day_str,))
        row = self.cursor.fetchone()
        if row and row[1]:
            return row[0], json.loads(row[1])
        return None, None

    def get_month_history(self, year, month):
        """Gibt alle Historien-Einträge eines Monats als Dictionary zurück: {'YYYY-MM-DD': status}"""
        month_str = f"{year}-{month:02d}%"
        self.cursor.execute("""
            SELECT date, status FROM history WHERE date LIKE ?
        """, (month_str,))
        
        rows = self.cursor.fetchall()
        return {row[0]: row[1] for row in rows}

    def get_wins_losses(self, period="day", like_date=None):
        """Berechnet Siege und Niederlagen basierend auf der history-Tabelle"""
        if like_date:
            month_str = f"{like_date}%"
            self.cursor.execute("SELECT status FROM history WHERE date LIKE ?", (month_str,))
        else:
            self.cursor.execute("SELECT status FROM history")
            
        results = self.cursor.fetchall()
        
        # Zählt alle Einsen (Siege/erfolgreiche Tage) zusammen
        wins = sum(1 for r in results if r[0] == 1)
        # Der Rest sind Niederlagen
        losses = len(results) - wins
        
        return wins, losses

    def get_history_for_date(self, date_str):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT snapshot FROM history WHERE date = ?", (date_str,))
            row = cursor.fetchone()
            if row and row[0]:
                try:
                    return json.loads(row[0])
                except Exception:
                    return None
        return None
    def get_history_for_date(self, date_str):
        # Passe "database.db" an, falls deine Datenbankdatei anders heißt
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute("SELECT snapshot FROM history WHERE date = ?", (date_str,))
        row = cursor.fetchone()
        conn.close()
        
        if row and row[0]:
            try:
                return json.loads(row[0])
            except Exception:
                return None
        return None