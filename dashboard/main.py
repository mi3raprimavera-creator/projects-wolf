import os
import sys
import json
from contextlib import asynccontextmanager
from datetime import datetime
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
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

_key = os.getenv("ODDS_API_KEY_PRIMARY")
if _key:
    print(f"API key activa: {_key[:8]}...")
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
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))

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
    return templates.TemplateResponse("index.html", {"request": request})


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
