# simulator.py — gera dados de demonstração para o dashboard
# (4 salas fictícias de um museu, 24h de histórico + valores atuais).
# Útil para demos a parceiros antes de haver hardware montado.
#
# Uso: python simulator.py            (semeia histórico e termina)
#      python simulator.py --live     (continua a emitir a cada 30 s, tipo nó real)

import argparse
import math
import random
import secrets
import time

import db

# perfil sensorial de cada sala de demo: (nome, piso, base_ruido, base_lux, base_co2)
ROOMS = [
    ("Main Exhibition Hall", "Floor 0", 55, 420, 800),
    ("Multimedia Room", "Floor 0", 68, 650, 950),
    ("North Corridor", "Floor 1", 48, 300, 650),
    ("Quiet / Sensory Room", "Floor 1", 38, 140, 520),
]


def ensure_rooms():
    con = db.get_db()
    ids = {}
    for name, floor, *_ in ROOMS:
        row = con.execute("SELECT id FROM rooms WHERE name = ?", (name,)).fetchone()
        if row is None:
            slug = name.lower().replace(" / ", "-").replace(" ", "-")
            con.execute(
                "INSERT INTO rooms (slug, name, floor, token, created) VALUES (?,?,?,?,?)",
                (slug, name, floor, secrets.token_hex(16), int(time.time())),
            )
            con.commit()
            row = con.execute("SELECT id FROM rooms WHERE name = ?", (name,)).fetchone()
        ids[name] = row["id"]
    con.close()
    return ids


def sample(base_noise, base_lux, base_co2, ts):
    """Valores plausíveis com ciclo diário (museu abre ~10h, pico ~15h)."""
    hour = (ts % 86400) / 3600.0
    # ocupação: curva suave centrada nas 15h, zero fora de horas
    occupancy = max(0.0, math.sin((hour - 9) / 9 * math.pi)) if 9 <= hour <= 18 else 0.05
    return {
        "noise_db": round(base_noise * (0.75 + 0.35 * occupancy) + random.uniform(-2, 2), 1),
        "lux": round(base_lux * (0.85 + 0.2 * occupancy) + random.uniform(-15, 15)),
        "co2_ppm": round(420 + (base_co2 - 420) * occupancy + random.uniform(-20, 20)),
        "temp_c": round(21.5 + 2.0 * occupancy + random.uniform(-0.3, 0.3), 1),
        "rh_pct": round(48 + random.uniform(-4, 4), 1),
    }


def seed_history(ids, hours=24, step=300):
    now = int(time.time())
    con = db.get_db()
    for name, floor, n, l, c in ROOMS:
        for ts in range(now - hours * 3600, now + 1, step):
            db.insert_readings(con, ids[name], ts, sample(n, l, c, ts))
    con.close()
    print(f"Histórico de {hours}h semeado para {len(ROOMS)} salas.")


def live(ids):
    print("Modo live: a emitir a cada 30 s (Ctrl+C para parar)")
    while True:
        con = db.get_db()
        for name, floor, n, l, c in ROOMS:
            db.insert_readings(con, ids[name], int(time.time()), sample(n, l, c, time.time()))
        con.close()
        time.sleep(30)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    args = ap.parse_args()
    ids = ensure_rooms()
    seed_history(ids)
    if args.live:
        live(ids)
