# sensing.py — índice de conforto sensorial do IC Sensing
#
# O coração do projeto: traduzir leituras cruas dos sensores num semáforo
# sensorial legível por visitantes com hipersensibilidade.
# Estados: calm (calmo) · moderate (moderado) · intense (intenso).
#
# Limiares definidos com base em literatura de acessibilidade sensorial
# (quiet hours em museus usam tipicamente <65 dB como teto; CO2 é o proxy
# standard de ocupação em espaços fechados). São um ponto de partida —
# afinar com a equipa do WP3 depois de dados reais.

METRICS = {
    # metric: (unidade, limiar calm→moderate, limiar moderate→intense, conta para o semáforo?)
    "noise_db": {"unit": "dB", "calm_max": 45, "moderate_max": 65, "drives_status": True},
    "lux":      {"unit": "lx", "calm_max": 200, "moderate_max": 600, "drives_status": True},
    "co2_ppm":  {"unit": "ppm", "calm_max": 700, "moderate_max": 1000, "drives_status": True},
    "temp_c":   {"unit": "°C", "calm_max": None, "moderate_max": None, "drives_status": False},
    "rh_pct":   {"unit": "%", "calm_max": None, "moderate_max": None, "drives_status": False},
}

# Ordem de severidade para agregar o estado da sala (pior métrica ganha)
LEVELS = ["calm", "moderate", "intense"]

STALE_SECONDS = 15 * 60  # sem dados há 15 min → sala marcada offline


def metric_level(metric, value):
    """Nível sensorial de uma métrica individual, ou None se informativa."""
    spec = METRICS.get(metric)
    if not spec or not spec["drives_status"] or value is None:
        return None
    if value <= spec["calm_max"]:
        return "calm"
    if value <= spec["moderate_max"]:
        return "moderate"
    return "intense"


def room_status(latest, now):
    """Estado agregado da sala = pior nível entre as métricas que contam.

    latest: dict {metric: {"value": v, "ts": ts}}
    Devolve (status, per_metric) onde status ∈ calm/moderate/intense/offline.
    """
    per_metric = {}
    worst = -1
    fresh = False
    for metric, data in latest.items():
        level = metric_level(metric, data["value"])
        per_metric[metric] = level
        if data["ts"] >= now - STALE_SECONDS:
            fresh = True
        if level is not None and data["ts"] >= now - STALE_SECONDS:
            worst = max(worst, LEVELS.index(level))
    if not latest or not fresh:
        return "offline", per_metric
    if worst < 0:
        return "calm", per_metric
    return LEVELS[worst], per_metric
