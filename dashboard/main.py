import os
import sys
import json
import re
import unicodedata
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo
from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(__file__))

_local_env = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(_local_env, override=False)

from engine.nlp_parser import analizar_prompt
from engine.odds_analyzer import buscar_partidos, analizar_partido
from engine.surebet import detectar_surebets, calcular_valor_esperado
from engine.db_manager import (
    init_db, guardar_consulta, obtener_historial, obtener_consulta_por_id,
    obtener_stats_globales, obtener_predicciones_recientes,
)
from engine.goals_model import calcular_modelo_goles, generar_distribucion_goles
from engine.professional_analyst import generar_analisis_profesional
from engine.scheduler import (
    iniciar_scheduler, detener_scheduler, estado_scheduler,
    ejecutar_predicciones_ahora, ejecutar_resultados_ahora,
)
from engine.team_info import obtener_info_equipo, obtener_clima
from engine.db_manager import obtener_forma_equipo
from engine.hermes_chat import responder_chat
from engine.content_agent import generar_resena_cacheada
from engine.match_data_agent import get_stadium_weather

_key = os.getenv("ODDS_API_KEY_PRIMARY")
if _key:
    print("API key activa: ODDS_API_KEY_PRIMARY")
else:
    print("ADVERTENCIA: ODDS_API_KEY_PRIMARY no configurada — modo demo")

_app_state = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    iniciar_scheduler(_app_state)
    yield
    detener_scheduler()


app = FastAPI(title="Hermes Betting Intelligence", lifespan=lifespan)


# ── Slug helpers ─────────────────────────────────────────────────────────────

def _slugify(text: str) -> str:
    """Normaliza texto a slug: minúsculas, sin tildes, guiones por espacios."""
    if not text:
        return ''
    text = text.lower().strip()
    text = unicodedata.normalize('NFD', text)
    text = text.encode('ascii', 'ignore').decode('utf-8')
    text = re.sub(r'[^a-z0-9]+', '-', text)
    return text.strip('-')


def _partido_slug(partido: dict) -> str:
    """Genera el slug esperado para un partido: local-vs-visitante."""
    local = _slugify(partido.get('home_team', ''))
    visita = _slugify(partido.get('away_team', ''))
    return f"{local}-vs-{visita}"


_static = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(_static):
    app.mount("/static", StaticFiles(directory=_static), name="static")


# ── Demo data ─────────────────────────────────────────────────────────────────

def _demo_data(equipos, deporte):
    demos = {
        "soccer": [
            {"id": "demo_1", "sport_key": "soccer_epl", "sport_title": "Premier League",
             "home_team": "Real Madrid", "away_team": "FC Barcelona",
             "commence_time": datetime.now().isoformat(),
             "bookmakers": [
                 {"title": "Pinnacle", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Real Madrid", "price": 2.45},
                         {"name": "Draw", "price": 3.50},
                         {"name": "FC Barcelona", "price": 2.90}]},
                     {"key": "totals", "outcomes": [
                         {"name": "Over", "price": 1.85, "point": 2.5},
                         {"name": "Under", "price": 1.95, "point": 2.5}]}]},
                 {"title": "Bet365", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Real Madrid", "price": 2.50},
                         {"name": "Draw", "price": 3.40},
                         {"name": "FC Barcelona", "price": 2.85}]},
                     {"key": "totals", "outcomes": [
                         {"name": "Over", "price": 1.88, "point": 2.5},
                         {"name": "Under", "price": 1.92, "point": 2.5}]}]},
             ]},
            {"id": "demo_2", "sport_key": "soccer_chile_campeonato", "sport_title": "Campeonato Chileno",
             "home_team": "Colo-Colo", "away_team": "Universidad de Chile",
             "commence_time": datetime.now().isoformat(),
             "bookmakers": [
                 {"title": "Pinnacle", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Colo-Colo", "price": 2.10},
                         {"name": "Draw", "price": 3.30},
                         {"name": "Universidad de Chile", "price": 3.60}]},
                     {"key": "totals", "outcomes": [
                         {"name": "Over", "price": 2.05, "point": 2.5},
                         {"name": "Under", "price": 1.75, "point": 2.5}]}]},
                 {"title": "Betway", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Colo-Colo", "price": 2.15},
                         {"name": "Draw", "price": 3.25},
                         {"name": "Universidad de Chile", "price": 3.55}]}]},
                 {"title": "Unibet", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Colo-Colo", "price": 2.12},
                         {"name": "Draw", "price": 3.35},
                         {"name": "Universidad de Chile", "price": 3.50}]}]},
             ]},
        ],
        "tennis": [
            {"id": "demo_t1", "sport_key": "tennis_atp", "sport_title": "ATP Tour",
             "home_team": "Carlos Alcaraz", "away_team": "Jannik Sinner",
             "commence_time": datetime.now().isoformat(),
             "bookmakers": [
                 {"title": "Pinnacle", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Carlos Alcaraz", "price": 1.85},
                         {"name": "Jannik Sinner", "price": 1.95}]}]}]},
        ],
        "basketball": [
            {"id": "demo_b1", "sport_key": "basketball_nba", "sport_title": "NBA",
             "home_team": "Los Angeles Lakers", "away_team": "Boston Celtics",
             "commence_time": datetime.now().isoformat(),
             "bookmakers": [
                 {"title": "Pinnacle", "markets": [
                     {"key": "h2h", "outcomes": [
                         {"name": "Los Angeles Lakers", "price": 2.20},
                         {"name": "Boston Celtics", "price": 1.70}]},
                     {"key": "totals", "outcomes": [
                         {"name": "Over", "price": 1.90, "point": 220.5},
                         {"name": "Under", "price": 1.90, "point": 220.5}]}]}]},
        ],
    }
    data = demos.get(deporte, demos["soccer"])
    if equipos:
        filtrado = [p for p in data
                    if any(e.lower() in (p["home_team"] + p["away_team"]).lower()
                           for e in equipos)]
        return filtrado if filtrado else data
    return data


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return FileResponse("templates/index.html")


# ── Partido individual: página completa con análisis ──────────────────────────

@app.get("/partido/{slug}", response_class=HTMLResponse)
async def partido_detalle(request: Request, slug: str):
    """Busca el partido por slug (local-vs-visitante), ejecuta todo el
    pipeline de análisis y renderiza templates/partido.html."""
    partidos, error = buscar_partidos([], "mundial")
    if error:
        raise HTTPException(503, f"API no disponible: {error}")

    # Buscar partido por slug
    encontrado = None
    for p in partidos:
        if _partido_slug(p) == slug:
            encontrado = p
            break

    if not encontrado:
        raise HTTPException(404, f"Partido no encontrado: {slug}")

    analizado = analizar_partido(encontrado)
    surebets = detectar_surebets(analizado)
    value_bets = calcular_valor_esperado(analizado)
    analizado["value_bets"] = value_bets
    resena = generar_resena_cacheada(analizado)

    # ── Armar datos para el template ──
    tz = ZoneInfo("America/Santiago")
    commence_str = analizado.get("comienza_en", "")
    try:
        commence_utc = datetime.fromisoformat(commence_str.replace("Z", "+00:00"))
        if commence_utc.tzinfo is None:
            commence_utc = commence_utc.replace(tzinfo=ZoneInfo("UTC"))
    except (ValueError, TypeError):
        commence_utc = None

    fecha_santiago = ""
    hora_santiago = ""
    if commence_utc:
        stgo = commence_utc.astimezone(tz)
        fecha_santiago = stgo.strftime("%A %d de %B").capitalize()
        hora_santiago = stgo.strftime("%H:%M")

    probs = analizado.get("probabilidades_no_vig", {})
    mejores = analizado.get("mejor_cuota", {})
    casas = analizado.get("casas", [])

    # Badge flags
    has_surebet = len(surebets) > 0
    has_ev = len(value_bets) > 0

    # Calcular best odds por casa
    over_under = analizado.get("over_under", [])

    # ── Construir HTML simple sin Jinja2 (mismo enfoque que index.html) ──
    return FileResponse("templates/partido.html")


# ── API: datos completos de un partido ────────────────────────────────────────

@app.get("/api/partido/{slug}")
async def api_partido_detalle(slug: str):
    """Retorna JSON con análisis completo de un partido por slug."""
    partidos, error = buscar_partidos([], "mundial")
    if error:
        return JSONResponse({"ok": False, "error": error}, status_code=503)

    encontrado = None
    for p in partidos:
        if _partido_slug(p) == slug:
            encontrado = p
            break

    if not encontrado:
        raise HTTPException(404, f"Partido no encontrado: {slug}")

    analizado = analizar_partido(encontrado)
    surebets = detectar_surebets(analizado)
    value_bets = calcular_valor_esperado(analizado)
    analizado["value_bets"] = value_bets
    resena = generar_resena_cacheada(analizado)

    # ── Estadio + clima ──
    estadio_clima = get_stadium_weather(
        analizado["equipo_local"], analizado["equipo_visitante"]
    )

    return JSONResponse({
        "ok": True,
        "partido": {
            "id": analizado.get("id"),
            "liga": analizado.get("liga"),
            "equipo_local": analizado["equipo_local"],
            "equipo_visitante": analizado["equipo_visitante"],
            "comienza_en": analizado["comienza_en"],
            "cuotas_promedio": analizado["cuotas_promedio"],
            "probabilidades_no_vig": analizado["probabilidades_no_vig"],
            "mejor_cuota": {
                "local": analizado["mejor_cuota"].get("local"),
                "empate": analizado["mejor_cuota"].get("empate"),
                "visitante": analizado["mejor_cuota"].get("visitante"),
            },
            "casas": analizado["casas"],
            "over_under": analizado.get("over_under", []),
            "surebet_margen": analizado.get("surebet_margen"),
            "surebets": surebets,
            "value_bets": value_bets,
            "resena_experta": resena,
            "estadio_clima": estadio_clima,
        },
        "actualizado": datetime.now().isoformat(),
    })


# ── Mundial 2026: partidos del día con análisis completo ─────────────────────

@app.get("/api/mundial/hoy")
async def mundial_hoy(dia: str = Query(default="hoy", description="Día a consultar: 'hoy' o 'manana'")):
    """Retorna los partidos del Mundial del día con análisis completo:
    cuotas promedio, probabilidades no-vig, mejor cuota por casa,
    surebets, value bets (EV+), y over/under.
    Parámetro 'dia': 'hoy' (default) o 'manana'."""
    partidos, error = buscar_partidos([], "mundial")
    if error:
        return JSONResponse({
            "ok": False,
            "error": error,
            "partidos": [],
            "actualizado": datetime.now().isoformat(),
        })

    # ── Determinar fecha target en zona Santiago ──
    tz = ZoneInfo("America/Santiago")
    ahora_santiago = datetime.now(tz).date()
    if dia == "manana":
        target_date = ahora_santiago + timedelta(days=1)
    else:
        target_date = ahora_santiago

    resultados = []
    for p in partidos:
        commence_str = p.get("commence_time", "")
        if not commence_str:
            continue

        # ── Convertir commence_time (UTC) a fecha Santiago ──
        try:
            commence_utc = datetime.fromisoformat(commence_str.replace("Z", "+00:00"))
            if commence_utc.tzinfo is None:
                commence_utc = commence_utc.replace(tzinfo=ZoneInfo("UTC"))
        except (ValueError, TypeError):
            continue
        commence_santiago = commence_utc.astimezone(tz).date()

        if commence_santiago < ahora_santiago:
            continue

        analizado = analizar_partido(p)
        surebets = detectar_surebets(analizado)
        value_bets = calcular_valor_esperado(analizado)
        analizado["value_bets"] = value_bets  # para que content_agent los vea

        resultados.append({
            "id": analizado.get("id"),
            "liga": analizado.get("liga"),
            "equipo_local": analizado["equipo_local"],
            "equipo_visitante": analizado["equipo_visitante"],
            "comienza_en": analizado["comienza_en"],
            "cuotas_promedio": analizado["cuotas_promedio"],
            "probabilidades_no_vig": analizado["probabilidades_no_vig"],
            "mejor_cuota": {
                "local": analizado["mejor_cuota"].get("local"),
                "empate": analizado["mejor_cuota"].get("empate"),
                "visitante": analizado["mejor_cuota"].get("visitante"),
            },
            "casas": analizado["casas"],
            "over_under": analizado.get("over_under", []),
            "surebet_margen": analizado.get("surebet_margen"),
            "surebets": surebets,
            "value_bets": value_bets,
            "resena_experta": generar_resena_cacheada(analizado),
        })

    return JSONResponse({
        "ok": True,
        "total": len(resultados),
        "partidos": resultados,
        "actualizado": datetime.now().isoformat(),
    })


@app.post("/api/consultar")
async def consultar(request: Request):
    body = await request.json()
    prompt = body.get("prompt", "").strip()
    if not prompt:
        raise HTTPException(400, "Prompt vacío")

    # ── Detección de intención: ¿pregunta conversacional o consulta de partido? ──
    chat_resp = responder_chat(prompt)
    if chat_resp:
        guardar_consulta(prompt, "chat", [], chat_resp)
        return JSONResponse(chat_resp)

    analisis = analizar_prompt(prompt)
    deporte = analisis["deporte"]
    equipos = analisis["equipos"]

    partidos, error = buscar_partidos(equipos, deporte)
    es_demo = False
    if error == "demo":
        es_demo = True
        partidos = _demo_data(equipos, deporte)
        error = None
    if error and not es_demo:
        return JSONResponse({"error": error, "analisis": analisis})

    es_soccer = deporte == "soccer"

    resultados = []
    _clima_cache: dict = {}  # coords → clima (una llamada por ubicación única)

    for p in partidos[:5]:
        analizado = analizar_partido(p)
        surebets = detectar_surebets(analizado)
        value_bets = calcular_valor_esperado(analizado)

        # Modelo de goles solo tiene sentido en fútbol
        if es_soccer:
            modelo = calcular_modelo_goles(analizado)
            dist = generar_distribucion_goles(modelo["lambda_local"], modelo["lambda_visitante"])
            modelo_completo = {**modelo, "distribucion": dist}
        else:
            modelo_completo = None

        analisis_pro = generar_analisis_profesional(analizado, modelo_completo or {}, value_bets, surebets)

        # ── Enriquecimiento contextual ──────────────────────────────────────
        home_raw = p.get("home_team", "")
        away_raw = p.get("away_team", "")

        info_local = obtener_info_equipo(home_raw)
        info_visit = obtener_info_equipo(away_raw)

        # Clima: usar coordenadas del equipo local (estadio local)
        clima = None
        if info_local and "lat" in info_local:
            ckey = f"{info_local['lat']},{info_local['lon']}"
            if ckey not in _clima_cache:
                _clima_cache[ckey] = obtener_clima(info_local["lat"], info_local["lon"])
            clima = _clima_cache[ckey]

        forma_local = obtener_forma_equipo(home_raw, limite=5)
        forma_visit = obtener_forma_equipo(away_raw, limite=5)

        enriquecimiento = {
            "info_local": info_local,
            "info_visitante": info_visit,
            "clima": clima,
            "forma_local": forma_local,
            "forma_visitante": forma_visit,
        }

        resultados.append({
            "partido": analizado,
            "surebets": surebets,
            "value_bets": value_bets,
            "modelo_goles": modelo_completo,
            "analisis_profesional": analisis_pro,
            "enriquecimiento": enriquecimiento,
        })

    respuesta = {
        "analisis": analisis,
        "total_partidos": len(partidos),
        "resultados": resultados,
        "fuente": "TheOddsAPI v4 [MODO DEMO]" if es_demo else "TheOddsAPI v4",
    }

    guardar_consulta(prompt, deporte, equipos, respuesta)
    return JSONResponse(respuesta)


@app.get("/api/historial")
async def historial():
    return JSONResponse(obtener_historial())


@app.get("/api/consulta/{consulta_id}")
async def consulta_detalle(consulta_id: int):
    data = obtener_consulta_por_id(consulta_id)
    if not data:
        raise HTTPException(404, "No encontrada")
    return JSONResponse(data)


@app.get("/api/stats")
async def stats():
    return JSONResponse(obtener_stats_globales())


@app.get("/api/predicciones")
async def predicciones(limite: int = 30):
    return JSONResponse(obtener_predicciones_recientes(limite))


@app.get("/api/scheduler/status")
async def scheduler_status():
    return JSONResponse(estado_scheduler())


@app.post("/api/scheduler/predicciones")
async def trigger_predicciones():
    result = ejecutar_predicciones_ahora(_app_state)
    return JSONResponse(result)


@app.post("/api/scheduler/resultados")
async def trigger_resultados():
    result = ejecutar_resultados_ahora(_app_state)
    return JSONResponse(result)


@app.get("/api/health")
async def health():
    return JSONResponse({
        "status": "ok",
        "api_key": bool(os.getenv("ODDS_API_KEY_PRIMARY")),
        "anthropic_key": bool(os.getenv("ANTHROPIC_API_KEY")),
        "scheduler": estado_scheduler().get("activo", False),
    })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8765)


# ═══════════════════════════════════════════════════════════════════════════════
# DASHBOARD TÁCTICO — HUD estilo videojuego militar/FIFA
# ═══════════════════════════════════════════════════════════════════════════════

# ── Datos estáticos del bracket (48 equipos, 16 grupos A-P) ───────────────────
# Placeholder hasta el sorteo oficial. Organizado por confederación/ranking.

BRACKET_GRUPOS = [
    {"grupo": "A", "equipos": ["Mexico", "Netherlands", "Senegal"]},
    {"grupo": "B", "equipos": ["Canada", "Denmark", "Iran"]},
    {"grupo": "C", "equipos": ["USA", "Germany", "Japan"]},
    {"grupo": "D", "equipos": ["Argentina", "Portugal", "Morocco"]},
    {"grupo": "E", "equipos": ["Brazil", "Croatia", "South Korea"]},
    {"grupo": "F", "equipos": ["England", "Uruguay", "Nigeria"]},
    {"grupo": "G", "equipos": ["France", "Colombia", "Saudi Arabia"]},
    {"grupo": "H", "equipos": ["Spain", "Ecuador", "Australia"]},
    {"grupo": "I", "equipos": ["Italy", "Chile", "Egypt"]},
    {"grupo": "J", "equipos": ["Belgium", "Switzerland", "Tunisia"]},
    {"grupo": "K", "equipos": ["Austria", "Serbia", "Cameroon"]},
    {"grupo": "L", "equipos": ["Scotland", "Poland", "Algeria"]},
    {"grupo": "M", "equipos": ["Sweden", "Peru", "Ivory Coast"]},
    {"grupo": "N", "equipos": ["Turkey", "Ukraine", "Costa Rica"]},
    {"grupo": "O", "equipos": ["Hungary", "Paraguay", "New Zealand"]},
    {"grupo": "P", "equipos": ["Norway", "Greece", "DR Congo"]},
]

# ── Equipos por continente para el panel de rendimiento ───────────────────────

CONTINENTE_MAP = {
    "Mexico": "north_america", "Canada": "north_america", "USA": "north_america",
    "Costa Rica": "north_america",
    "Argentina": "south_america", "Brazil": "south_america", "Uruguay": "south_america",
    "Colombia": "south_america", "Ecuador": "south_america", "Chile": "south_america",
    "Peru": "south_america", "Paraguay": "south_america",
    "Netherlands": "europe", "Denmark": "europe", "Germany": "europe",
    "Portugal": "europe", "Croatia": "europe", "England": "europe",
    "France": "europe", "Spain": "europe", "Italy": "europe",
    "Belgium": "europe", "Switzerland": "europe", "Austria": "europe",
    "Serbia": "europe", "Scotland": "europe", "Poland": "europe",
    "Sweden": "europe", "Turkey": "europe", "Ukraine": "europe",
    "Hungary": "europe", "Norway": "europe", "Greece": "europe",
    "Senegal": "africa", "Iran": "asia", "Japan": "asia",
    "Morocco": "africa", "South Korea": "asia", "Nigeria": "africa",
    "Saudi Arabia": "asia", "Australia": "asia", "Egypt": "africa",
    "Tunisia": "africa", "Cameroon": "africa", "Algeria": "africa",
    "Ivory Coast": "africa", "New Zealand": "oceania", "DR Congo": "africa",
}

CONTINENT_COLORS = {
    "north_america": "#00d4ff", "south_america": "#00ff88",
    "europe": "#ffc400", "africa": "#ff4444",
    "asia": "#ff8c00", "oceania": "#a855f7",
}

CONTINENT_NAMES_ES = {
    "north_america": "Norteamérica", "south_america": "Sudamérica",
    "europe": "Europa", "africa": "África",
    "asia": "Asia", "oceania": "Oceanía",
}


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    """Página del dashboard táctico HUD."""
    return FileResponse("templates/dashboard.html")


@app.get("/api/dashboard")
async def api_dashboard():
    """Retorna datos agregados para el dashboard táctico:
    bracket, estadios con clima en vivo, y equipos."""
    from engine.match_data_agent import ESTADIOS_WC2026, obtener_clima

    # ── Estadios con clima en vivo ──
    stadiums = []
    for nombre, info in ESTADIOS_WC2026.items():
        clima = obtener_clima(info["lat"], info["lon"])
        stadiums.append({
            "nombre": nombre,
            "ciudad": info["ciudad"],
            "pais": info["pais"],
            "capacidad": info["capacidad"],
            "altitud_m": info["altitud_m"],
            "clima": clima,
        })

    return JSONResponse({
        "ok": True,
        "bracket": BRACKET_GRUPOS,
        "stadiums": stadiums,
        "continente_map": CONTINENTE_MAP,
        "continente_colors": CONTINENT_COLORS,
        "continente_names": CONTINENT_NAMES_ES,
    })
