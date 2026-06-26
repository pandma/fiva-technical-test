"""
Capa de persistencia sobre SQLite en memoria.

Concentra todo el SQL aquí para que el motor (`alert_engine.py`) trabaje con
modelos y no con cadenas SQL. Los datetime se guardan como texto ISO.
"""
import sqlite3
from datetime import datetime

from models import User, Tariff, Contract, AlertHistory


def _iso(dt: datetime) -> str:
    return dt.isoformat()


class Database:
    def __init__(self, db_name=":memory:"):
        """Por defecto SQLite en memoria para no requerir instalación extra."""
        self.conn = sqlite3.connect(db_name)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()

    def setup_tables(self):
        self.cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                last_studied_at TEXT
            );
            CREATE TABLE IF NOT EXISTS tariffs (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                price_per_kwh REAL NOT NULL,
                price_per_kw_day REAL NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS contracts (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                tariff_id INTEGER NOT NULL,
                monthly_consumption_kwh REAL NOT NULL,
                contracted_power_kw REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS alert_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                recommended_tariff_id INTEGER NOT NULL,
                estimated_savings_monthly REAL NOT NULL,
                sent_at TEXT NOT NULL
            );
            """
        )
        self.conn.commit()

    def reset(self):
        """Borra y recrea las tablas (aísla los tests)."""
        self.cursor.executescript(
            """
            DROP TABLE IF EXISTS users;
            DROP TABLE IF EXISTS tariffs;
            DROP TABLE IF EXISTS contracts;
            DROP TABLE IF EXISTS alert_history;
            """
        )
        self.conn.commit()
        self.setup_tables()

    # --- inserts (usados por el seed y los tests) ---

    def insert_user(self, user: User):
        self.cursor.execute(
            "INSERT INTO users (id, name, email, last_studied_at) VALUES (?, ?, ?, ?)",
            (user.id, user.name, user.email,
             _iso(user.last_studied_at) if user.last_studied_at else None),
        )
        self.conn.commit()

    def insert_tariff(self, tariff: Tariff):
        self.cursor.execute(
            "INSERT INTO tariffs (id, name, price_per_kwh, price_per_kw_day, updated_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (tariff.id, tariff.name, tariff.price_per_kwh,
             tariff.price_per_kw_day, _iso(tariff.updated_at)),
        )
        self.conn.commit()

    def insert_contract(self, contract: Contract):
        self.cursor.execute(
            "INSERT INTO contracts (id, user_id, tariff_id, monthly_consumption_kwh, "
            "contracted_power_kw) VALUES (?, ?, ?, ?, ?)",
            (contract.id, contract.user_id, contract.tariff_id,
             contract.monthly_consumption_kwh, contract.contracted_power_kw),
        )
        self.conn.commit()

    def insert_alert(self, alert: AlertHistory):
        self.cursor.execute(
            "INSERT INTO alert_history (user_id, recommended_tariff_id, "
            "estimated_savings_monthly, sent_at) VALUES (?, ?, ?, ?)",
            (alert.user_id, alert.recommended_tariff_id,
             alert.estimated_savings_monthly, _iso(alert.sent_at)),
        )
        self.conn.commit()

    # --- lecturas baratas (las usa el score; no son el "estudio caro") ---

    def get_tariff(self, tariff_id: int):
        row = self.cursor.execute(
            "SELECT * FROM tariffs WHERE id = ?", (tariff_id,)
        ).fetchone()
        return Tariff.from_row(row) if row else None

    def get_contract_for_user(self, user_id: int):
        row = self.cursor.execute(
            "SELECT * FROM contracts WHERE user_id = ?", (user_id,)
        ).fetchone()
        return Contract.from_row(row) if row else None

    def get_market_tariffs(self, exclude_id: int):
        rows = self.cursor.execute(
            "SELECT * FROM tariffs WHERE id != ?", (exclude_id,)
        ).fetchall()
        return [Tariff.from_row(r) for r in rows]

    def market_last_update(self):
        row = self.cursor.execute("SELECT MAX(updated_at) AS m FROM tariffs").fetchone()
        return datetime.fromisoformat(row["m"]) if row and row["m"] else None

    def last_alert_at(self, user_id: int):
        row = self.cursor.execute(
            "SELECT MAX(sent_at) AS m FROM alert_history WHERE user_id = ?", (user_id,)
        ).fetchone()
        return datetime.fromisoformat(row["m"]) if row and row["m"] else None

    def eligible_user_rows(self, antispam_cutoff: datetime):
        """Pre-filtro barato en SQL: usuarios con contrato y SIN alerta posterior al cutoff."""
        rows = self.cursor.execute(
            """
            SELECT u.* FROM users u
            JOIN contracts c ON c.user_id = u.id
            WHERE NOT EXISTS (
                SELECT 1 FROM alert_history a
                WHERE a.user_id = u.id AND a.sent_at >= ?
            )
            """,
            (_iso(antispam_cutoff),),
        ).fetchall()
        return [User.from_row(r) for r in rows]

    def set_last_studied_at(self, user_id: int, ts: datetime):
        self.cursor.execute(
            "UPDATE users SET last_studied_at = ? WHERE id = ?", (_iso(ts), user_id)
        )
        self.conn.commit()

    def close(self):
        self.conn.close()


# Instancia simple que se importa en el resto de módulos.
db = Database()
