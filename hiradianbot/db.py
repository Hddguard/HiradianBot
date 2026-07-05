import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    user_id TEXT,
    user_login TEXT,
    message_id TEXT,
    message_text TEXT,
    score INTEGER NOT NULL,
    action TEXT NOT NULL,
    reason TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS command_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    used_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    command TEXT NOT NULL,
    user_id TEXT NOT NULL,
    user_login TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_stats (
    user_id TEXT PRIMARY KEY,
    user_login TEXT NOT NULL,
    points INTEGER NOT NULL DEFAULT 0,
    rolls INTEGER NOT NULL DEFAULT 0,
    roll_total INTEGER NOT NULL DEFAULT 0,
    best_roll INTEGER,
    worst_roll INTEGER,
    duel_wins INTEGER NOT NULL DEFAULT 0,
    duel_losses INTEGER NOT NULL DEFAULT 0,
    trivia_correct INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS known_domains (
    domain TEXT PRIMARY KEY,
    classification TEXT NOT NULL CHECK(classification IN ('allow','deny','watch')),
    note TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS known_bots (
    user_login TEXT PRIMARY KEY,
    source TEXT NOT NULL DEFAULT 'manual',
    note TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


class Database:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def get_setting(self, key: str, default: str | None = None) -> str | None:
        with self.connect() as conn:
            row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        with self.connect() as conn:
            conn.execute(
                """INSERT INTO settings(key,value) VALUES(?,?)
                ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=CURRENT_TIMESTAMP""",
                (key, value),
            )

    def log_incident(self, *, user_id: str, user_login: str, message_id: str,
                     message_text: str, score: int, action: str, reason: str) -> None:
        with self.connect() as conn:
            conn.execute(
                """INSERT INTO incidents(user_id,user_login,message_id,message_text,score,action,reason)
                VALUES(?,?,?,?,?,?,?)""",
                (user_id, user_login, message_id, message_text, score, action, reason),
            )

    def log_command(self, command: str, user_id: str, user_login: str) -> None:
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO command_usage(command,user_id,user_login) VALUES(?,?,?)",
                (command, user_id, user_login),
            )

    def ensure_user(self, user_id: str, user_login: str) -> None:
        with self.connect() as conn:
            conn.execute(
                """INSERT INTO user_stats(user_id,user_login) VALUES(?,?)
                ON CONFLICT(user_id) DO UPDATE SET user_login=excluded.user_login, updated_at=CURRENT_TIMESTAMP""",
                (user_id, user_login),
            )

    def add_points(self, user_id: str, user_login: str, delta: int) -> int:
        self.ensure_user(user_id, user_login)
        with self.connect() as conn:
            conn.execute("UPDATE user_stats SET points=max(0, points+?), updated_at=CURRENT_TIMESTAMP WHERE user_id=?", (delta, user_id))
            row = conn.execute("SELECT points FROM user_stats WHERE user_id=?", (user_id,)).fetchone()
        return int(row["points"])

    def get_stats(self, user_id: str, user_login: str):
        self.ensure_user(user_id, user_login)
        with self.connect() as conn:
            return conn.execute("SELECT * FROM user_stats WHERE user_id=?", (user_id,)).fetchone()

    def record_roll(self, user_id: str, user_login: str, value: int) -> None:
        self.ensure_user(user_id, user_login)
        with self.connect() as conn:
            conn.execute(
                """UPDATE user_stats SET rolls=rolls+1, roll_total=roll_total+?,
                best_roll=CASE WHEN best_roll IS NULL OR ? > best_roll THEN ? ELSE best_roll END,
                worst_roll=CASE WHEN worst_roll IS NULL OR ? < worst_roll THEN ? ELSE worst_roll END,
                updated_at=CURRENT_TIMESTAMP WHERE user_id=?""",
                (value, value, value, value, value, user_id),
            )

    def record_duel(self, winner_id: str, winner_login: str, loser_id: str, loser_login: str) -> None:
        self.ensure_user(winner_id, winner_login)
        self.ensure_user(loser_id, loser_login)
        with self.connect() as conn:
            conn.execute("UPDATE user_stats SET duel_wins=duel_wins+1, points=points+25, updated_at=CURRENT_TIMESTAMP WHERE user_id=?", (winner_id,))
            conn.execute("UPDATE user_stats SET duel_losses=duel_losses+1, updated_at=CURRENT_TIMESTAMP WHERE user_id=?", (loser_id,))

    def record_trivia_correct(self, user_id: str, user_login: str, points: int = 10) -> None:
        self.ensure_user(user_id, user_login)
        with self.connect() as conn:
            conn.execute("UPDATE user_stats SET trivia_correct=trivia_correct+1, points=points+?, updated_at=CURRENT_TIMESTAMP WHERE user_id=?", (points, user_id))

    def leaderboard(self, limit: int = 5):
        with self.connect() as conn:
            return conn.execute(
                "SELECT user_login, points FROM user_stats ORDER BY points DESC, user_login LIMIT ?",
                (limit,),
            ).fetchall()
