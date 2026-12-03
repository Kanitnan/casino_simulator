"""
database.py - SQLite data layer (Ch10)

Players(player_id PK, username UNIQUE, password_hash, salt, credit)
Rounds (round_id PK, player_id FK -> Players, bet, reels, outcome,
        payout, credit_after, played_at)
Two tables follow normalization: player data is stored once, history refers to it by player_id
"""
import sqlite3

from . import auth

START_CREDIT = 1000

SCHEMA = """
CREATE TABLE IF NOT EXISTS Players (
    player_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    salt          TEXT NOT NULL,
    credit        INTEGER NOT NULL CHECK (credit >= 0)
);
CREATE TABLE IF NOT EXISTS Rounds (
    round_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    player_id    INTEGER NOT NULL REFERENCES Players(player_id),
    bet          INTEGER NOT NULL,
    reels        TEXT NOT NULL,
    outcome      TEXT NOT NULL,
    payout       INTEGER NOT NULL,
    credit_after INTEGER NOT NULL,
    played_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def connect(path="casino.db"):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


def create_player(conn, username, password):
    username = username.strip()
    if not username:
        raise ValueError("Username must not be empty")
    if len(password) < 4:
        raise ValueError("Password must be at least 4 characters")
    salt = auth.make_salt()
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO Players (username, password_hash, salt, credit) "
                "VALUES (?, ?, ?, ?)",
                (username, auth.hash_password(password, salt), salt, START_CREDIT),
            )
    except sqlite3.IntegrityError:
        raise ValueError("This username is already taken")
    return cur.lastrowid


def login(conn, username, password):
    """Return player_id if credentials are correct, otherwise None."""
    row = conn.execute(
        "SELECT player_id, password_hash, salt FROM Players WHERE username = ?",
        (username.strip(),),
    ).fetchone()
    if row and auth.verify_password(password, row["salt"], row["password_hash"]):
        return row["player_id"]
    return None


def get_credit(conn, player_id):
    row = conn.execute(
        "SELECT credit FROM Players WHERE player_id = ?", (player_id,)
    ).fetchone()
    return row["credit"]


def record_round(conn, player_id, result):
    """Update credit + save history in ONE transaction (both succeed or neither)."""
    with conn:
        conn.execute(
            "UPDATE Players SET credit = ? WHERE player_id = ?",
            (result.credit_after, player_id),
        )
        conn.execute(
            "INSERT INTO Rounds (player_id, bet, reels, outcome, payout, credit_after) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (player_id, result.bet, "".join(result.reels), result.outcome,
             result.payout, result.credit_after),
        )


def get_history(conn, player_id, limit=10):
    return conn.execute(
        "SELECT round_id, bet, reels, outcome, payout, credit_after, played_at "
        "FROM Rounds WHERE player_id = ? ORDER BY round_id DESC LIMIT ?",
        (player_id, limit),
    ).fetchall()


def get_stats(conn, player_id):
    row = conn.execute(
        "SELECT COUNT(*) AS rounds, "
        "COALESCE(SUM(bet),0) AS total_bet, "
        "COALESCE(SUM(payout),0) AS total_payout, "
        "COALESCE(SUM(outcome='JACKPOT'),0) AS jackpots, "
        "COALESCE(SUM(outcome='TRIPLE'),0) AS triples "
        "FROM Rounds WHERE player_id = ?",
        (player_id,),
    ).fetchone()
    stats = dict(row)
    stats["net"] = stats["total_payout"] - stats["total_bet"]
    return stats


def reset_credit(conn, player_id):
    """Reset virtual credit to the starting amount (history is kept)."""
    with conn:
        conn.execute(
            "UPDATE Players SET credit = ? WHERE player_id = ?",
            (START_CREDIT, player_id),
        )