# db.py — camada de dados do IC Sensing (SQLite)
# Uma linha por leitura de métrica (modelo tipo Smart Citizen: flexível,
# permite adicionar métricas novas sem migração de schema).

import os
import sqlite3
import time

DB_PATH = os.environ.get("IC_DB_PATH", os.path.join(os.path.dirname(__file__), "ic_sensing.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS rooms (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    slug    TEXT UNIQUE NOT NULL,
    name    TEXT NOT NULL,
    floor   TEXT DEFAULT '',
    token   TEXT UNIQUE NOT NULL,
    created INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS readings (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    room_id INTEGER NOT NULL REFERENCES rooms(id),
    ts      INTEGER NOT NULL,
    metric  TEXT NOT NULL,
    value   REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_readings_room_metric_ts
    ON readings (room_id, metric, ts);
"""

RETENTION_DAYS = 30  # leituras cruas mais antigas são podadas no ingest


def get_db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def add_room(name, slug, floor, token):
    con = get_db()
    con.execute(
        "INSERT INTO rooms (slug, name, floor, token, created) VALUES (?,?,?,?,?)",
        (slug, name, floor, token, int(time.time())),
    )
    con.commit()
    con.close()


def room_by_token(con, token):
    return con.execute("SELECT * FROM rooms WHERE token = ?", (token,)).fetchone()


def insert_readings(con, room_id, ts, metrics):
    """metrics: dict {nome_metrica: valor}. Ignora valores não numéricos."""
    rows = []
    for metric, value in metrics.items():
        try:
            rows.append((room_id, ts, str(metric), float(value)))
        except (TypeError, ValueError):
            continue
    con.executemany(
        "INSERT INTO readings (room_id, ts, metric, value) VALUES (?,?,?,?)", rows
    )
    con.commit()
    return len(rows)


def prune_old(con):
    cutoff = int(time.time()) - RETENTION_DAYS * 86400
    con.execute("DELETE FROM readings WHERE ts < ?", (cutoff,))
    con.commit()


def latest_by_room(con):
    """Última leitura de cada métrica, por sala."""
    rooms = con.execute("SELECT * FROM rooms ORDER BY name").fetchall()
    out = []
    for r in rooms:
        rows = con.execute(
            """SELECT metric, value, ts FROM readings
               WHERE room_id = ? AND id IN (
                   SELECT MAX(id) FROM readings WHERE room_id = ? GROUP BY metric
               )""",
            (r["id"], r["id"]),
        ).fetchall()
        out.append((r, {row["metric"]: {"value": row["value"], "ts": row["ts"]} for row in rows}))
    return out


def history(con, slug, metric, hours):
    room = con.execute("SELECT * FROM rooms WHERE slug = ?", (slug,)).fetchone()
    if room is None:
        return None
    since = int(time.time()) - hours * 3600
    rows = con.execute(
        """SELECT ts, value FROM readings
           WHERE room_id = ? AND metric = ? AND ts >= ? ORDER BY ts""",
        (room["id"], metric, since),
    ).fetchall()
    return [{"ts": row["ts"], "value": row["value"]} for row in rows]
