# app.py — IC Sensing · Invisible Cartographies (Creative Europe GAP-101255804)
# Plataforma de citizen sensing para museus neuroinclusivos, inspirada no
# Smart Citizen (Fab Lab Barcelona), adaptada ao scope do IC:
# nós ESP-12 por sala → API de ingestão → dashboard sensorial público.
#
# Buinho FabLab — Messejana, Alentejo · CC-BY-SA 4.0

import os
import secrets
import time

from flask import Flask, jsonify, render_template, request

import db
import sensing
from manage import slugify

VERSION = "0.1.1"

app = Flask(__name__)


# ---------------------------------------------------------------- páginas

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/sala/<slug>")
def room_page(slug):
    con = db.get_db()
    room = con.execute("SELECT * FROM rooms WHERE slug = ?", (slug,)).fetchone()
    con.close()
    if room is None:
        return render_template("index.html"), 404
    return render_template("room.html", room=dict(room))


# ---------------------------------------------------------------- API

@app.route("/api/v1/ingest", methods=["POST"])
def ingest():
    """Endpoint chamado pelos nós ESP-12.

    Auth: header `Authorization: Bearer <token da sala>` (ou campo "token"
    no corpo, para simplificar o firmware). Corpo JSON:
      {"readings": {"noise_db": 52.1, "lux": 340, "co2_ppm": 780, ...}}
    """
    body = request.get_json(silent=True) or {}
    auth = request.headers.get("Authorization", "")
    token = auth.removeprefix("Bearer ").strip() or body.get("token", "")

    con = db.get_db()
    room = db.room_by_token(con, token)
    if room is None:
        con.close()
        return jsonify({"error": "invalid token"}), 401

    readings = body.get("readings") or {}
    # aceitar apenas métricas conhecidas — evita lixo na base de dados
    readings = {k: v for k, v in readings.items() if k in sensing.METRICS}
    if not readings:
        con.close()
        return jsonify({"error": "no valid readings"}), 400

    now = int(time.time())
    n = db.insert_readings(con, room["id"], now, readings)
    # poda ocasional de dados antigos (barato: corre 1 em cada ~50 ingests)
    if now % 50 == 0:
        db.prune_old(con)
    con.close()
    return jsonify({"ok": True, "stored": n, "ts": now})


@app.route("/api/v1/rooms")
def rooms():
    """Estado atual de todas as salas — o que o dashboard consome."""
    now = int(time.time())
    con = db.get_db()
    out = []
    for room, latest in db.latest_by_room(con):
        status, per_metric = sensing.room_status(latest, now)
        out.append({
            "slug": room["slug"],
            "name": room["name"],
            "floor": room["floor"],
            "status": status,
            "metrics": {
                m: {
                    "value": d["value"],
                    "ts": d["ts"],
                    "level": per_metric.get(m),
                    "unit": sensing.METRICS[m]["unit"],
                }
                for m, d in latest.items() if m in sensing.METRICS
            },
        })
    con.close()
    return jsonify({"now": now, "rooms": out})


@app.route("/api/v1/rooms/<slug>/history")
def room_history(slug):
    metric = request.args.get("metric", "noise_db")
    if metric not in sensing.METRICS:
        return jsonify({"error": "unknown metric"}), 400
    hours = min(int(request.args.get("hours", 24)), 24 * 7)
    con = db.get_db()
    points = db.history(con, slug, metric, hours)
    con.close()
    if points is None:
        return jsonify({"error": "unknown room"}), 404
    return jsonify({"metric": metric, "unit": sensing.METRICS[metric]["unit"], "points": points})


@app.route("/api/v1/admin/rooms", methods=["POST"])
def admin_add_room():
    """Registar sala remotamente (alternativa ao manage.py quando não há shell,
    ex.: Render Free). Protegido pela env var IC_ADMIN_TOKEN — sem ela definida,
    o endpoint está desligado."""
    admin = os.environ.get("IC_ADMIN_TOKEN", "")
    auth = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
    if not admin or auth != admin:
        return jsonify({"error": "unauthorized"}), 401
    body = request.get_json(silent=True) or {}
    name = (body.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name required"}), 400
    token = secrets.token_hex(16)
    slug = body.get("slug") or slugify(name)
    db.add_room(name, slug, body.get("floor", ""), token)
    return jsonify({"ok": True, "slug": slug, "token": token})


@app.route("/api/v1/version")
def version():
    # doutrina P5: comparar produção com HEAD antes de qualquer debug
    return jsonify({"app": "ic-sensing", "version": VERSION})


if __name__ == "__main__":
    app.run(debug=True, port=5195)
