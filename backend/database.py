import sqlite3
from dataclasses import dataclass
import json
import statistics
from datetime import date, timedelta
from pathlib import Path 

@dataclass
class Task:
    id: int
    name: str
    base_score: int
    interval: str
    task_type: str

import os
import sqlite3
from pathlib import Path

class DatabaseManager:
    def __init__(self):
        # 1. Versuch: Der normale Weg für Windows / Desktop
        try:
            user_dir = Path.home() / ".tlaa_app"
            user_dir.mkdir(parents=True, exist_ok=True)
            db_path = user_dir / "athlete_tasks_v2.db"
            
        except PermissionError:
            # 2. Versuch: Der Fallback für Android
            # Wenn Path.home() den Zugriff verweigert, berechnen wir den echten Sandbox-Pfad.
            
            # Holt den absoluten Pfad dieser Code-Datei auf dem Handy
            base_dir = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
            
            # Prüfen, ob wir in der Flet/Android-Struktur sind
            if "files/app" in base_dir:
                # Wir schneiden den Pfad ab "/files/app" ab und legen die DB direkt in "/files".
                # So bleibt die Datenbank erhalten, auch wenn die App geupdatet wird!
                safe_dir = base_dir.split("files/app")[0] + "files"
                db_path = os.path.join(safe_dir, "athlete_tasks_v2.db")
            else:
                # Letzter Notfall-Ausweg
                db_path = "athlete_tasks_v2.db"

        # Verbindung herstellen
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                base_score INTEGER NOT NULL,
                interval TEXT NOT NULL,
                task_type TEXT NOT NULL
            )
        ''')

        try:
            self.cursor.execute("SELECT won FROM history LIMIT 1")
            self.cursor.execute("DROP TABLE history")
        except Exception:
            pass

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                date TEXT PRIMARY KEY,
                status INTEGER,
                snapshot TEXT
            )
        ''')

        self.cursor.execute("PRAGMA table_info(history)")
        spalten = [col[1] for col in self.cursor.fetchall()]
        if "stress" not in spalten:
            self.cursor.execute("ALTER TABLE history ADD COLUMN stress INTEGER")
        if "score" not in spalten:
            self.cursor.execute("ALTER TABLE history ADD COLUMN score INTEGER")
        if "threshold" not in spalten:
            self.cursor.execute("ALTER TABLE history ADD COLUMN threshold INTEGER")

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        self.conn.commit()

    def get_daily_threshold(self):
        self.cursor.execute("SELECT value FROM settings WHERE key = 'daily_threshold'")
        row = self.cursor.fetchone()
        return int(row[0]) if row else 100

    def save_daily_threshold(self, value):
        self.cursor.execute("""
            INSERT INTO settings (key, value) VALUES ('daily_threshold', ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """, (str(value),))
        self.conn.commit()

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

    def delete_task(self, task_id):
        self.cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.conn.commit()

    def save_daily_snapshot(self, day_str, tasks_list, won_status, score=None, threshold=None):
        tasks_json = json.dumps(tasks_list)
        self.cursor.execute("""
            INSERT INTO history (date, status, snapshot, score, threshold)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(date) DO UPDATE SET
                status = excluded.status,
                snapshot = excluded.snapshot,
                score = excluded.score,
                threshold = excluded.threshold
        """, (day_str, won_status, tasks_json, score, threshold))
        self.conn.commit()

    def get_daily_snapshot(self, day_str):
        self.cursor.execute("SELECT status, snapshot FROM history WHERE date = ?", (day_str,))
        row = self.cursor.fetchone()
        if row and row[1]:
            return row[0], json.loads(row[1])
        return None, None

    def get_day_status(self, date_str):
        self.cursor.execute("SELECT status FROM history WHERE date = ?", (date_str,))
        row = self.cursor.fetchone()
        return row[0] if row else None

    def get_day_score(self, date_str):
        self.cursor.execute("SELECT score FROM history WHERE date = ?", (date_str,))
        row = self.cursor.fetchone()
        return row[0] if row and row[0] is not None else None

    def get_day_threshold(self, date_str):
        self.cursor.execute("SELECT threshold FROM history WHERE date = ?", (date_str,))
        row = self.cursor.fetchone()
        if row and row[0] is not None:
            return row[0]
        return self.get_daily_threshold()

    def get_month_history(self, year, month):
        month_str = f"{year}-{month:02d}%"
        self.cursor.execute("""
            SELECT date, status FROM history WHERE date LIKE ?
        """, (month_str,))
        rows = self.cursor.fetchall()
        return {row[0]: row[1] for row in rows}

    def get_history_for_date(self, date_str):
        self.cursor.execute("SELECT snapshot FROM history WHERE date = ?", (date_str,))
        row = self.cursor.fetchone()
        if row and row[0]:
            try:
                return json.loads(row[0])
            except Exception:
                return None
        return None

    def get_daily_streak(self):
        streak = 0
        tag = date.today()
        while self.get_day_status(tag.strftime("%Y-%m-%d")) == 1:
            streak += 1
            tag -= timedelta(days=1)
        return streak

    def get_week_result(self, montag_datum):
        wins, losses = 0, 0
        heute = date.today()
        for i in range(7):
            tag = montag_datum + timedelta(days=i)
            if tag > heute:
                continue
            wins += 1 if self.get_day_status(tag.strftime("%Y-%m-%d")) == 1 else 0
            losses += 1 if self.get_day_status(tag.strftime("%Y-%m-%d")) == 0 else 0
        return wins, losses

    def get_week_status(self, montag_datum):
        wins, losses = self.get_week_result(montag_datum)
        if wins >= 4:
            return "gewonnen", wins, losses
        if losses >= 4:
            return "verloren", wins, losses
        return "läuft", wins, losses

    def get_month_weeks(self, year, month):
        letzter_tag = _letzter_tag_im_monat(year, month)
        montage = set()
        for tag_num in range(1, letzter_tag + 1):
            tag = date(year, month, tag_num)
            montag = tag - timedelta(days=tag.weekday())
            if montag.year == year and montag.month == month:
                montage.add(montag)
        return sorted(montage)

    def get_month_status(self, year, month):
        wochen = self.get_month_weeks(year, month)
        heute = date.today()
        gewonnen, verloren = 0, 0
        for montag in wochen:
            if montag > heute:
                continue
            status, _, _ = self.get_week_status(montag)
            if status == "gewonnen":
                gewonnen += 1
            elif status == "verloren":
                verloren += 1
        gesamt = len(wochen)
        benoetigt = gesamt // 2 + 1
        if gewonnen >= benoetigt:
            return "gewonnen", gewonnen, verloren, gesamt
        if verloren >= benoetigt:
            return "verloren", gewonnen, verloren, gesamt
        return "läuft", gewonnen, verloren, gesamt

    def get_year_status(self, year):
        heute = date.today()
        gewonnen, verloren = 0, 0
        for monat in range(1, 13):
            if date(year, monat, 1) > heute:
                continue
            status, _, _, _ = self.get_month_status(year, monat)
            if status == "gewonnen":
                gewonnen += 1
            elif status == "verloren":
                verloren += 1
        benoetigt = 12 // 2 + 1
        if gewonnen >= benoetigt:
            return "gewonnen", gewonnen, verloren, 12
        if verloren >= benoetigt:
            return "verloren", gewonnen, verloren, 12
        return "läuft", gewonnen, verloren, 12

    def set_daily_stress(self, date_str, stress):
        self.cursor.execute("SELECT date FROM history WHERE date = ?", (date_str,))
        row = self.cursor.fetchone()
        if row is None:
            self.cursor.execute(
                "INSERT INTO history (date, status, snapshot, stress) VALUES (?, ?, ?, ?)",
                (date_str, 0, json.dumps([]), stress)
            )
        else:
            self.cursor.execute("UPDATE history SET stress = ? WHERE date = ?", (stress, date_str))
        self.conn.commit()

    def get_daily_stress(self, date_str):
        self.cursor.execute("SELECT stress FROM history WHERE date = ?", (date_str,))
        row = self.cursor.fetchone()
        if row and row[0] is not None:
            return row[0]
        return 3

    def get_baseline_win_rate(self, vor_datum_str, fenster=14):
        vor_datum = date.fromisoformat(vor_datum_str)
        wins, total = 0, 0
        for i in range(1, fenster + 1):
            tag = vor_datum - timedelta(days=i)
            status = self.get_day_status(tag.strftime("%Y-%m-%d"))
            if status is not None:
                total += 1
                wins += status
        if total < 3:
            return 0.5
        return wins / total

    def get_expected_win_probability(self, date_str, fenster=14, stress_gewicht=0.12):
        baseline = self.get_baseline_win_rate(date_str, fenster)
        stress = self.get_daily_stress(date_str)
        xh = baseline - (stress - 3) * stress_gewicht
        return max(0.05, min(0.95, xh))

    def get_performance_over_expected(self, date_str):
        status = self.get_day_status(date_str)
        if status is None:
            return None
        xh = self.get_expected_win_probability(date_str)
        return status - xh

    def get_form_barometer(self, fenster=14):
        heute = date.today()
        werte = []
        for i in range(fenster):
            tag = heute - timedelta(days=i)
            perf = self.get_performance_over_expected(tag.strftime("%Y-%m-%d"))
            if perf is not None:
                werte.append(perf)
        if not werte:
            return 0.0, 0
        return sum(werte), len(werte)

    def get_day_margin_ratio(self, date_str):
        score = self.get_day_score(date_str)
        schwelle = self.get_day_threshold(date_str)
        if score is None or not schwelle:
            return None
        return (score - schwelle) / schwelle

    def get_clutch_stats(self, fenster=30, knapp_grenze=0.15):
        heute = date.today()
        knappe_siege = deutliche_siege = 0
        knappe_niederlagen = deutliche_niederlagen = 0
        for i in range(fenster):
            tag_str = (heute - timedelta(days=i)).strftime("%Y-%m-%d")
            status = self.get_day_status(tag_str)
            margin = self.get_day_margin_ratio(tag_str)
            if status is None or margin is None:
                continue
            if status == 1:
                if margin < knapp_grenze:
                    knappe_siege += 1
                else:
                    deutliche_siege += 1
            else:
                if margin >= -knapp_grenze:
                    knappe_niederlagen += 1
                else:
                    deutliche_niederlagen += 1
        return {
            "knappe_siege": knappe_siege,
            "deutliche_siege": deutliche_siege,
            "knappe_niederlagen": knappe_niederlagen,
            "deutliche_niederlagen": deutliche_niederlagen,
        }

    def get_score_consistency(self, fenster=30):
        heute = date.today()
        werte = []
        for i in range(fenster):
            tag_str = (heute - timedelta(days=i)).strftime("%Y-%m-%d")
            score = self.get_day_score(tag_str)
            if score is not None:
                werte.append(score)
        if len(werte) < 3:
            return None, None, len(werte)
        std = statistics.pstdev(werte)
        mittelwert = statistics.mean(werte)
        cv = std / mittelwert if mittelwert > 0 else None
        return std, cv, len(werte)


def _letzter_tag_im_monat(year, month):
    if month == 12:
        naechster_monat_erster = date(year + 1, 1, 1)
    else:
        naechster_monat_erster = date(year, month + 1, 1)
    return (naechster_monat_erster - timedelta(days=1)).day