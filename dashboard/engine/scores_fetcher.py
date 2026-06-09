import requests
import os
import time

API_BASE = "https://api.the-odds-api.com/v4"
_cache: dict = {}
CACHE_TTL = 3600

LIGAS = [
    "soccer_chile_campeonato", "soccer_spain_la_liga", "soccer_epl",
    "soccer_italy_serie_a", "soccer_uefa_champs_league", "soccer_germany_bundesliga",
    "soccer_france_ligue_one", "soccer_argentina_primera",
    "basketball_nba", "tennis_atp_french_open",
]


def obtener_resultados_recientes(dias=2):
    api_key = os.getenv("ODDS_API_KEY_PRIMARY")
    if not api_key:
        return []

    resultados = []
    for liga in LIGAS:
        key = f"{liga}_{dias}"
        if key in _cache and time.time() - _cache[key]["ts"] < CACHE_TTL:
            resultados.extend(_cache[key]["data"])
            continue
        try:
            resp = requests.get(
                f"{API_BASE}/sports/{liga}/scores",
                params={"apiKey": api_key, "daysFrom": dias, "dateFormat": "iso"},
                timeout=10,
            )
            if resp.status_code == 200:
                parsed = _parsear(resp.json())
                _cache[key] = {"ts": time.time(), "data": parsed}
                resultados.extend(parsed)
        except Exception:
            continue

    return resultados


def _parsear(eventos):
    out = []
    for ev in eventos:
        if not ev.get("completed"):
            continue
        scores = ev.get("scores") or []
        score_map = {}
        for s in scores:
            try:
                score_map[s["name"]] = int(s["score"])
            except (KeyError, ValueError):
                pass

        local = ev.get("home_team", "")
        visitante = ev.get("away_team", "")
        sl = score_map.get(local)
        sv = score_map.get(visitante)
        if sl is None or sv is None:
            continue

        if sl > sv:
            resultado = "local"
        elif sv > sl:
            resultado = "visitante"
        else:
            resultado = "empate"

        out.append({
            "id": ev.get("id"),
            "deporte": ev.get("sport_key"),
            "liga": ev.get("sport_title"),
            "equipo_local": local,
            "equipo_visitante": visitante,
            "score_local": sl,
            "score_visitante": sv,
            "resultado": resultado,
            "fecha": ev.get("commence_time"),
        })
    return out
