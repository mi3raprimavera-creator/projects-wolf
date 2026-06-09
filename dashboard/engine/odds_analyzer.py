import requests
import os
import time

API_BASE = "https://api.the-odds-api.com/v4"
CACHE_TTL = 1800  # 30 minutos — conserva créditos

_key_index = 0
_cache: dict = {}  # {liga: {"ts": float, "data": list}}


def get_api_key():
    global _key_index
    keys = [k for k in [
        os.getenv("ODDS_API_KEY_PRIMARY"),
        os.getenv("ODDS_API_KEY_SECONDARY"),
        os.getenv("ODDS_API_KEY_TERTIARY"),
        os.getenv("ODDS_API_KEY_QUATERNARY"),
    ] if k]
    if not keys:
        return None
    key = keys[_key_index % len(keys)]
    _key_index = (_key_index + 1) % len(keys)
    return key


def _cache_get(liga: str):
    entry = _cache.get(liga)
    if entry and (time.time() - entry["ts"]) < CACHE_TTL:
        return entry["data"]
    return None


def _cache_set(liga: str, data: list):
    _cache[liga] = {"ts": time.time(), "data": data}


LIGAS_POR_DEPORTE = {
    "soccer": [
        "soccer_chile_campeonato", "soccer_spain_la_liga", "soccer_epl",
        "soccer_italy_serie_a", "soccer_uefa_champs_league", "soccer_germany_bundesliga",
        "soccer_france_ligue_one", "soccer_portugal_primeira_liga", "soccer_argentina_primera"
    ],
    "tennis": ["tennis_atp_paris", "tennis_atp_rome", "tennis_atp_madrid", "tennis_wta"],
    "basketball": ["basketball_nba", "basketball_euroleague", "basketball_ncaab"],
}


def calcular_no_vig(cuotas):
    total_inversa = sum(1 / c for c in cuotas if c and c > 0)
    if total_inversa <= 0:
        return [0] * len(cuotas)
    return [(1 / c) / total_inversa * 100 if c and c > 0 else 0 for c in cuotas]


def buscar_partidos(equipos, deporte="soccer"):
    api_key = get_api_key()
    if not api_key:
        return None, "API key de TheOdds no configurada"

    ligas = LIGAS_POR_DEPORTE.get(deporte, LIGAS_POR_DEPORTE["soccer"])
    todos_partidos = []

    for liga in ligas:
        # Devuelve datos en caché si son frescos (ahorra créditos)
        cached = _cache_get(liga)
        if cached is not None:
            partidos_liga = cached
        else:
            url = f"{API_BASE}/sports/{liga}/odds"
            params = {
                "apiKey": api_key,
                "regions": "eu,us,au",
                "markets": "h2h,totals",
                "oddsFormat": "decimal",
                "dateFormat": "iso",
            }
            try:
                resp = requests.get(url, params=params, timeout=8)
                if resp.status_code == 401:
                    return None, "API key inválida o expirada"
                if resp.status_code == 422:
                    continue  # Liga sin eventos activos
                if resp.status_code == 200:
                    partidos_liga = resp.json()
                    _cache_set(liga, partidos_liga)
                else:
                    continue
            except requests.Timeout:
                continue
            except requests.ConnectionError:
                return None, "Sin conexión a internet o API bloqueada"
            except Exception:
                continue

        for partido in partidos_liga:
            equipos_partido = [
                partido.get("home_team", "").lower(),
                partido.get("away_team", "").lower(),
            ]
            coincide = any(e.lower() in " ".join(equipos_partido) for e in equipos) if equipos else True
            if coincide or not equipos:
                todos_partidos.append(partido)

    if not todos_partidos:
        return None, "demo"

    return todos_partidos, None


def analizar_partido(partido):
    resultado = {
        "id": partido.get("id"),
        "deporte": partido.get("sport_key", "desconocido"),
        "liga": partido.get("sport_title", "Desconocida"),
        "equipo_local": partido.get("home_team", "Local"),
        "equipo_visitante": partido.get("away_team", "Visitante"),
        "comienza_en": partido.get("commence_time", ""),
        "casas": [],
        "cuotas_promedio": {"local": None, "empate": None, "visitante": None},
        "probabilidades_no_vig": {"local": None, "empate": None, "visitante": None},
        "over_under": [],
        "mejor_cuota": {"local": None, "empate": None, "visitante": None},
        "surebet_margen": None,
    }

    bookmakers = partido.get("bookmakers", [])
    todas_cuotas_local = []
    todas_cuotas_empate = []
    todas_cuotas_visitante = []
    mejor_local = {"valor": 0, "casa": ""}
    mejor_empate = {"valor": 0, "casa": ""}
    mejor_visitante = {"valor": 0, "casa": ""}

    for bm in bookmakers:
        casa = bm.get("title", "Desconocida")
        cuotas_h2h = {}
        cuotas_totals = {}
        for mercado in bm.get("markets", []):
            key = mercado.get("key", "")
            for apuesta in mercado.get("outcomes", []):
                nombre = apuesta.get("name", "")
                precio = apuesta.get("price", 0)
                if key == "h2h":
                    cuotas_h2h[nombre] = precio
                elif key == "totals" and apuesta.get("point"):
                    cuotas_totals.setdefault("totals", []).append({
                        "punto": apuesta.get("point"),
                        "nombre": nombre,
                        "cuota": precio,
                    })

        if cuotas_h2h:
            local_odds = cuotas_h2h.get(partido.get("home_team"))
            empate_odds = cuotas_h2h.get("Draw")
            visitante_odds = cuotas_h2h.get(partido.get("away_team"))
            resultado["casas"].append({
                "nombre": casa,
                "local": local_odds,
                "empate": empate_odds,
                "visitante": visitante_odds,
            })
            if local_odds:
                todas_cuotas_local.append(local_odds)
                if local_odds > mejor_local["valor"]:
                    mejor_local = {"valor": local_odds, "casa": casa}
            if empate_odds:
                todas_cuotas_empate.append(empate_odds)
                if empate_odds > mejor_empate["valor"]:
                    mejor_empate = {"valor": empate_odds, "casa": casa}
            if visitante_odds:
                todas_cuotas_visitante.append(visitante_odds)
                if visitante_odds > mejor_visitante["valor"]:
                    mejor_visitante = {"valor": visitante_odds, "casa": casa}

        if cuotas_totals.get("totals"):
            resultado["over_under"].append({"casa": casa, "mercados": cuotas_totals["totals"]})

    if todas_cuotas_local:
        resultado["cuotas_promedio"]["local"] = round(sum(todas_cuotas_local) / len(todas_cuotas_local), 2)
    if todas_cuotas_empate:
        resultado["cuotas_promedio"]["empate"] = round(sum(todas_cuotas_empate) / len(todas_cuotas_empate), 2)
    if todas_cuotas_visitante:
        resultado["cuotas_promedio"]["visitante"] = round(sum(todas_cuotas_visitante) / len(todas_cuotas_visitante), 2)

    resultado["mejor_cuota"]["local"] = mejor_local["valor"] or None
    resultado["mejor_cuota"]["empate"] = mejor_empate["valor"] or None
    resultado["mejor_cuota"]["visitante"] = mejor_visitante["valor"] or None

    campos_no_vig = []
    probs_cuotas = []
    for campo, cuota_prom in resultado["cuotas_promedio"].items():
        if cuota_prom:
            probs_cuotas.append(cuota_prom)
            campos_no_vig.append(campo)

    if probs_cuotas:
        probs = calcular_no_vig(probs_cuotas)
        for campo, prob in zip(campos_no_vig, probs):
            resultado["probabilidades_no_vig"][campo] = round(prob, 1)

    cuotas_arb = [v for v in [
        resultado["mejor_cuota"]["local"] or 0,
        resultado["mejor_cuota"]["empate"] or 0,
        resultado["mejor_cuota"]["visitante"] or 0,
    ] if v > 0]
    if len(cuotas_arb) >= 2:
        resultado["surebet_margen"] = round(sum(1 / c for c in cuotas_arb), 4)

    return resultado
