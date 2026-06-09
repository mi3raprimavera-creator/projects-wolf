"""
Content Agent — Reseñas expertas de partidos del Mundial 2026
=============================================================
Genera análisis en español neutro latinoamericano usando Groq API (llama-3.3-70b-versatile)
con caché SQLite para no gastar tokens por cada visita al sitio.

Jerarquía: este agente escribe solo la tabla `resenas`. Ningún otro agente
la toca. Comunicación vía SQLite compartido (constitution III).
"""

import os
import sqlite3
import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import requests

from engine.db_manager import DB_PATH


GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"
TZ_SANTIAGO = ZoneInfo("America/Santiago")


# ── DB helpers (tabla resenas) ────────────────────────────────────────────────

def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def _asegurar_tabla():
    with _conn() as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS resenas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                partido_id TEXT NOT NULL,
                fecha TEXT NOT NULL,
                resena TEXT NOT NULL,
                creada_en TEXT NOT NULL,
                UNIQUE(partido_id, fecha)
            );
        """)


# ── Prompt builder ────────────────────────────────────────────────────────────

def _construir_prompt(partido: dict) -> str:
    """Arma el prompt en español profesional con todos los datos relevantes."""

    local = partido.get("equipo_local", "Local")
    visita = partido.get("equipo_visitante", "Visitante")
    probs = partido.get("probabilidades_no_vig", {})
    mejores = partido.get("mejor_cuota", {})
    surebet_margen = partido.get("surebet_margen")
    casas = partido.get("casas", [])

    # Count houses and detect Pinnacle
    num_casas = len(casas)
    pinnacle_odds = None
    for c in casas:
        if c.get("nombre", "").lower() == "pinnacle":
            pinnacle_odds = c
            break

    lineas = [
        f"Equipos: {local} vs {visita}",
        f"Casas de apuestas consultadas: {num_casas}",
        "",
        "Probabilidades sin margen (no-vig):",
        f"  {local}: {probs.get('local', 'N/D')}%",
        f"  Empate: {probs.get('empate', 'N/D')}%",
        f"  {visita}: {probs.get('visitante', 'N/D')}%",
        "",
        "Mejores cuotas por resultado:",
    ]

    for clave, equipo in [("local", local), ("empate", "Empate"), ("visitante", visita)]:
        entrada = mejores.get(clave)
        if entrada and entrada.get("valor"):
            lineas.append(f"  {equipo}: {entrada['valor']} ({entrada.get('casa', '?')})")
        else:
            lineas.append(f"  {equipo}: sin dato")

    # Pinnacle sharp line
    if pinnacle_odds:
        lineas.append("")
        lineas.append("Línea sharp de Pinnacle (referencia del mercado):")
        lineas.append(f"  {local}: {pinnacle_odds.get('local', 'N/D')}")
        lineas.append(f"  Empate: {pinnacle_odds.get('empate', 'N/D')}")
        lineas.append(f"  {visita}: {pinnacle_odds.get('visitante', 'N/D')}")

    if surebet_margen is not None and surebet_margen < 1.0:
        retorno_garantizado = round((1 - surebet_margen) * 100, 2)
        lineas.append("")
        lineas.append(f"¡HAY SUREBET! Margen de arbitraje: {retorno_garantizado}% de ganancia garantizada.")

    # Value bets
    value_bets = partido.get("value_bets", [])
    if value_bets:
        lineas.append("")
        lineas.append("Value bets detectadas (EV+):")
        for vb in value_bets:
            lineas.append(f"  {vb.get('resultado', '?')} en {vb.get('casa', '?')} "
                          f"(cuota {vb.get('cuota', '?')}, EV: {vb.get('ev', '?')}%)")

    # Recent form if available
    forma = partido.get("forma", {})
    if forma:
        lineas.append("")
        lineas.append("Forma reciente:")
        if forma.get("local"):
            lineas.append(f"  {local}: {forma['local']}")
        if forma.get("visitante"):
            lineas.append(f"  {visita}: {forma['visitante']}")

    datos = "\n".join(lineas)

    prompt = f"""Eres un periodista deportivo profesional. Escribes para un sitio serio de análisis de fútbol, dirigido a apostadores informados.

Tu tono es periodismo deportivo de primer nivel (estilo ESPN o AS América). Escribes en español neutro latinoamericano, SIN coloquialismos regionales de ningún país. Prohibido usar 'la raja', 'che', 'bacán', 'weon', 'ostia', 'boludo', 'tío', 'guay' ni ningún modismo regional.

Datos del partido:

{datos}

Redacta un análisis de MÁXIMO 4 oraciones con estos criterios:

1. Indica qué equipo parte como favorito según las probabilidades reales (sin margen), mencionando el porcentaje exacto y que proviene del consenso de {num_casas} casas de apuestas.
2. Si hay datos de Pinnacle (línea sharp), compara sus cuotas con el promedio del mercado general. Si no hay, omite esta comparación.
3. Si se detectó value bet: explica por qué el valor esperado (EV) es positivo usando los números exactos de cuota, probabilidad real y EV%.
4. Si se detectó surebet: menciona las casas específicas involucradas y el retorno garantizado exacto.
5. Si hay datos de forma reciente, intégralos en el análisis. Si no hay, omite ese aspecto por completo.

Reglas estrictas:
- Idioma: español neutro latinoamericano. Cero modismos regionales. Cero coloquialismos.
- Tono: periodismo deportivo profesional, sobrio y técnico. Sin relleno conversacional.
- Cada oración debe contener al menos un dato numérico concreto (porcentaje, cuota, EV).
- NO uses markdown, bullets, formato ni emojis. Solo texto corrido.
- NO inventes datos que no aparecen arriba. Si un dato no está disponible, omite esa oración.
- NO incluyas frases genéricas como "recuerde apostar con responsabilidad", introducciones ni despedidas.
- Responde ÚNICAMENTE con las oraciones del análisis, separadas por punto y seguido."""

    return prompt


# ── Public API ────────────────────────────────────────────────────────────────

def generar_resena(partido_analizado: dict) -> str:
    """
    Llama a Groq API con modelo llama-3.3-70b-versatile para generar
    una reseña experta en español neutro latinoamericano.

    Retorna 2-3 párrafos de análisis, o string vacío si Groq falla.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return ""

    prompt = _construir_prompt(partido_analizado)

    try:
        resp = requests.post(
            GROQ_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": GROQ_MODEL,
                "messages": [
                    {"role": "system", "content": "Eres un periodista deportivo profesional. Escribes en español neutro latinoamericano, con tono de periodismo deportivo serio (estilo ESPN o AS América). Reglas inquebrantables: (1) Sin coloquialismos regionales de ningún país — nada de 'la raja', 'che', 'bacán', 'weon', 'ostia', 'boludo', 'tío', 'guay', ni ningún otro modismo. (2) Solo datos numéricos concretos. (3) Sin relleno conversacional ni frases de relleno. (4) Sin markdown, sin emojis, solo texto corrido."},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.8,
                "max_completion_tokens": 500,
            },
            timeout=25,
        )

        if resp.status_code == 200:
            body = resp.json()
            choices = body.get("choices", [])
            if choices:
                resena = choices[0].get("message", {}).get("content", "").strip()
                return resena
        return ""

    except (requests.Timeout, requests.ConnectionError, Exception):
        return ""


def generar_resena_cacheada(partido_analizado: dict) -> str:
    """
    Busca la reseña en SQLite (tabla resenas, clave = partido_id + fecha).
    Si no existe o es de ayer, la genera con generar_resena() y la guarda.
    Así no se gastan tokens de Groq en cada visita al sitio.

    La clave de caché es: partido_id + fecha del partido en zona Santiago.
    """
    _asegurar_tabla()

    partido_id = partido_analizado.get("id", "")
    if not partido_id:
        return ""

    # Determinar fecha del partido en Santiago
    commence_str = partido_analizado.get("comienza_en", "")
    try:
        commence_utc = datetime.fromisoformat(commence_str.replace("Z", "+00:00"))
        if commence_utc.tzinfo is None:
            from zoneinfo import ZoneInfo as _ZI
            commence_utc = commence_utc.replace(tzinfo=_ZI("UTC"))
    except (ValueError, TypeError):
        return ""

    fecha_santiago = commence_utc.astimezone(TZ_SANTIAGO).date()
    fecha_str = fecha_santiago.isoformat()

    hoy_santiago = datetime.now(TZ_SANTIAGO).date()

    # Buscar en caché
    with _conn() as c:
        row = c.execute(
            "SELECT resena, creada_en, fecha FROM resenas WHERE partido_id=? AND fecha=?",
            (partido_id, fecha_str),
        ).fetchone()

    if row:
        try:
            creada_fecha = datetime.fromisoformat(row["creada_en"]).date()
        except (ValueError, TypeError):
            creada_fecha = None

        # Regenerar solo si la reseña se creó antes de hoy
        if creada_fecha and creada_fecha >= hoy_santiago:
            return row["resena"]

    # Generar nueva reseña
    resena = generar_resena(partido_analizado)
    if not resena:
        return ""

    # Guardar en caché (insert or replace)
    ahora = datetime.now(TZ_SANTIAGO).isoformat()
    with _conn() as c:
        c.execute(
            "INSERT OR REPLACE INTO resenas (partido_id, fecha, resena, creada_en) VALUES (?,?,?,?)",
            (partido_id, fecha_str, resena, ahora),
        )

    return resena
