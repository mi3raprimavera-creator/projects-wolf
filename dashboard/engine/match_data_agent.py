"""
match_data_agent.py — Estadios del Mundial 2026 + Clima en vivo

Combina datos estáticos de los 16 estadios del Mundial 2026 con clima en
tiempo real vía OpenWeather. Cachea todo en SQLite para no saturar APIs.

Etiqueta: estadio + clima + altura
"""

import os
import json
import sqlite3
import unicodedata
from datetime import datetime
import requests

# ── DB path (misma base de datos del dashboard) ───────────────────────────────
DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "data", "dashboard.db"
)

# ── Claves de API ────────────────────────────────────────────────────────────
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")

# ── TTL de caché ─────────────────────────────────────────────────────────────
MATCH_DATA_TTL = 24 * 3600   # 24 horas (no cambia durante el torneo)
CLIMA_TTL = 2 * 3600         # 2 horas

# ═══════════════════════════════════════════════════════════════════════════════
# PASO 1 — Diccionario estático de los 16 estadios del Mundial 2026
# ═══════════════════════════════════════════════════════════════════════════════

ESTADIOS_WC2026 = {
    "MetLife Stadium": {
        "ciudad": "East Rutherford, NJ",
        "pais": "USA",
        "lat": 40.8128,
        "lon": -74.0742,
        "capacidad": 82500,
        "altitud_m": 3,
    },
    "SoFi Stadium": {
        "ciudad": "Los Ángeles, CA",
        "pais": "USA",
        "lat": 33.9534,
        "lon": -118.3392,
        "capacidad": 70240,
        "altitud_m": 80,
    },
    "AT&T Stadium": {
        "ciudad": "Arlington, TX",
        "pais": "USA",
        "lat": 32.7480,
        "lon": -97.0930,
        "capacidad": 80000,
        "altitud_m": 180,
    },
    "Arrowhead Stadium": {
        "ciudad": "Kansas City, MO",
        "pais": "USA",
        "lat": 39.0489,
        "lon": -94.4839,
        "capacidad": 76000,
        "altitud_m": 265,
    },
    "Bank of America Stadium": {
        "ciudad": "Charlotte, NC",
        "pais": "USA",
        "lat": 35.2258,
        "lon": -80.8529,
        "capacidad": 75000,
        "altitud_m": 230,
    },
    "Levi's Stadium": {
        "ciudad": "Santa Clara, CA",
        "pais": "USA",
        "lat": 37.4033,
        "lon": -121.9694,
        "capacidad": 68500,
        "altitud_m": 17,
    },
    "Lincoln Financial Field": {
        "ciudad": "Filadelfia, PA",
        "pais": "USA",
        "lat": 39.9008,
        "lon": -75.1675,
        "capacidad": 69800,
        "altitud_m": 12,
    },
    "Gillette Stadium": {
        "ciudad": "Foxborough, MA",
        "pais": "USA",
        "lat": 42.0909,
        "lon": -71.2643,
        "capacidad": 65800,
        "altitud_m": 18,
    },
    "Hard Rock Stadium": {
        "ciudad": "Miami, FL",
        "pais": "USA",
        "lat": 25.9580,
        "lon": -80.2389,
        "capacidad": 65000,
        "altitud_m": 3,
    },
    "Empower Field at Mile High": {
        "ciudad": "Denver, CO",
        "pais": "USA",
        "lat": 39.7439,
        "lon": -105.0201,
        "capacidad": 76125,
        "altitud_m": 1609,
    },
    "Lumen Field": {
        "ciudad": "Seattle, WA",
        "pais": "USA",
        "lat": 47.5952,
        "lon": -122.3316,
        "capacidad": 68740,
        "altitud_m": 9,
    },
    "BC Place": {
        "ciudad": "Vancouver, BC",
        "pais": "Canadá",
        "lat": 49.2768,
        "lon": -123.1118,
        "capacidad": 54500,
        "altitud_m": 3,
    },
    "BMO Field": {
        "ciudad": "Toronto, ON",
        "pais": "Canadá",
        "lat": 43.6333,
        "lon": -79.4187,
        "capacidad": 45000,
        "altitud_m": 100,
    },
    "Estadio Azteca": {
        "ciudad": "Ciudad de México",
        "pais": "México",
        "lat": 19.3029,
        "lon": -99.1505,
        "capacidad": 87500,
        "altitud_m": 2240,
    },
    "Estadio BBVA": {
        "ciudad": "Monterrey",
        "pais": "México",
        "lat": 25.6693,
        "lon": -100.2466,
        "capacidad": 51000,
        "altitud_m": 538,
    },
    "Estadio Akron": {
        "ciudad": "Guadalajara",
        "pais": "México",
        "lat": 20.6869,
        "lon": -103.4667,
        "capacidad": 49850,
        "altitud_m": 1545,
    },
}


# ── Helpers ──────────────────────────────────────────────────────────────────

def _conn():
    """Conexión SQLite con row_factory."""
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def _init_tables():
    """Crea las tablas de caché si no existen."""
    with _conn() as c:
        c.executescript("""
            CREATE TABLE IF NOT EXISTS match_data (
                partido_id TEXT NOT NULL,
                estadio_json TEXT NOT NULL,
                fecha_consulta TEXT NOT NULL,
                PRIMARY KEY (partido_id)
            );

            CREATE TABLE IF NOT EXISTS clima_cache (
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                clima_json TEXT NOT NULL,
                fecha_consulta TEXT NOT NULL,
                PRIMARY KEY (lat, lon)
            );
        """)


def _normalizar(texto: str) -> str:
    """Normaliza texto para comparación fuzzy: sin tildes, minúsculas."""
    if not texto:
        return ""
    t = texto.lower().strip()
    t = unicodedata.normalize("NFD", t)
    t = t.encode("ascii", "ignore").decode("utf-8")
    return t


# ═══════════════════════════════════════════════════════════════════════════════
# PASO 2 — obtener_datos_partido (heurística equipo→estadio + caché SQLite)
# ═══════════════════════════════════════════════════════════════════════════════

# ── Clasificación de selecciones por confederación ────────────────────────────
# Nombres normalizados (múltiples variantes en español e inglés).

EQUIPOS_CONCACAF_HOSTS = {
    "mexico", "méxico",
    "usa", "united states", "estados unidos", "eeuu", "ee.uu.",
    "canada", "canadá",
}

EQUIPOS_EUROPA = {
    "alemania", "germany", "francia", "france", "españa", "spain",
    "inglaterra", "england", "italia", "italy", "portugal",
    "paises bajos", "netherlands", "holanda", "belgica", "belgium",
    "croacia", "croatia", "suiza", "switzerland", "dinamarca", "denmark",
    "serbia", "polonia", "poland", "ucrania", "ukraine", "austria",
    "hungria", "hungary", "escocia", "scotland", "noruega", "norway",
    "suecia", "sweden", "grecia", "greece", "republica checa",
    "czech republic", "chequia", "turquia", "turkey", "rumania", "romania",
    "eslovaquia", "slovakia", "eslovenia", "slovenia", "gales", "wales",
    # variantes normalizadas (sin tilde, para _normalizar)
    "espana",
}

EQUIPOS_SUDAMERICA = {
    "argentina", "brasil", "brazil", "uruguay", "colombia",
    "chile", "peru", "perú", "ecuador", "paraguay", "bolivia",
    "venezuela",
}

EQUIPOS_AFRICA = {
    "marruecos", "morocco", "senegal", "senegal", "nigeria",
    "egipto", "egypt", "ghana", "camerun", "cameroon", "camerún",
    "costa de marfil", "ivory coast", "cote d'ivoire", "tunez", "tunisia",
    "túnez", "argelia", "algeria", "sudafrica", "south africa",
    "mali", "burkina faso", "congo", "rdc", "rd congo",
}

EQUIPOS_ASIA = {
    "japon", "japan", "japón", "corea del sur", "south korea",
    "arabia saudita", "saudi arabia", "iran", "irán",
    "australia", "qatar", "emiratos arabes unidos", "uae",
    "uzbekistan", "uzbekistán", "china", "irak", "iraq",
    "jordania", "jordan", "oman", "omán", "bahrein", "bahrain",
    "tailandia", "thailand", "vietnam", "indonesia",
}

# ── Heurística de equipo → estadio ────────────────────────────────────────────

def _determinar_estadio(equipo_local: str, equipo_visitante: str) -> str:
    """
    Determina el estadio del Mundial 2026 según los equipos enfrentados.

    Reglas (en orden de prioridad):
      1. México presente        → Estadio Azteca
      2. USA / Estados Unidos   → AT&T Stadium
      3. Canadá                 → BC Place
      4. Default (resto)        → MetLife Stadium
         (Europa, Asia, África, Oceanía, Sudamérica no anfitriona)

    El estadio retornado es una clave de ESTADIOS_WC2026.
    """
    norm_local = _normalizar(equipo_local)
    norm_visita = _normalizar(equipo_visitante)
    ambos = {norm_local, norm_visita}

    # 1. México → Azteca
    if ambos & {"mexico", "méxico"}:
        return "Estadio Azteca"

    # 2. USA → AT&T Stadium
    if ambos & {"usa", "united states", "estados unidos", "eeuu", "ee.uu."}:
        return "AT&T Stadium"

    # 3. Canadá → BC Place
    if ambos & {"canada", "canadá"}:
        return "BC Place"

    # 4. Default (Europa, Asia, África, Oceanía, Sudamérica no anfitriona)
    return "MetLife Stadium"


# ── Caché SQLite ──────────────────────────────────────────────────────────────

def _cache_match_data_get(partido_id: str) -> dict | None:
    """Lee datos de estadio desde caché SQLite si no expiraron."""
    with _conn() as c:
        row = c.execute(
            "SELECT estadio_json, fecha_consulta FROM match_data WHERE partido_id=?",
            (partido_id,),
        ).fetchone()
    if not row:
        return None
    ts = datetime.fromisoformat(row["fecha_consulta"])
    if (datetime.now() - ts).total_seconds() > MATCH_DATA_TTL:
        return None
    return json.loads(row["estadio_json"])


def _cache_match_data_set(partido_id: str, data: dict):
    """Guarda datos de estadio en caché SQLite."""
    now = datetime.now().isoformat()
    with _conn() as c:
        c.execute(
            "INSERT OR REPLACE INTO match_data (partido_id, estadio_json, fecha_consulta) VALUES (?,?,?)",
            (partido_id, json.dumps(data, ensure_ascii=False), now),
        )


def obtener_datos_partido(equipo_local: str, equipo_visitante: str) -> dict | None:
    """
    Obtiene datos del estadio para un partido del Mundial 2026.

    Usa una heurística equipo→estadio basada en el calendario publicado
    del Mundial 2026 (no depende de APIs externas). Cachea en SQLite 24h.

    Retorna dict con keys: nombre, ciudad, pais, lat, lon, capacidad, altitud_m
    o None si el estadio no está en ESTADIOS_WC2026.
    """
    _init_tables()
    partido_id = f"{_normalizar(equipo_local)}_vs_{_normalizar(equipo_visitante)}"

    # ── 1. Caché ──
    cached = _cache_match_data_get(partido_id)
    if cached:
        return cached

    # ── 2. Determinar estadio por heurística ──
    nombre_estadio = _determinar_estadio(equipo_local, equipo_visitante)

    if nombre_estadio not in ESTADIOS_WC2026:
        return None

    data = ESTADIOS_WC2026[nombre_estadio]
    estadio_encontrado = {"nombre": nombre_estadio, **data}

    # ── 3. Cachear y retornar ──
    _cache_match_data_set(partido_id, estadio_encontrado)
    return estadio_encontrado


# ═══════════════════════════════════════════════════════════════════════════════
# PASO 3 — obtener_clima (OpenWeather + caché SQLite 2h)
# ═══════════════════════════════════════════════════════════════════════════════

def _cache_clima_get(lat: float, lon: float) -> dict | None:
    """Lee clima desde caché SQLite si no expiró."""
    with _conn() as c:
        row = c.execute(
            "SELECT clima_json, fecha_consulta FROM clima_cache WHERE lat=? AND lon=?",
            (round(lat, 4), round(lon, 4)),
        ).fetchone()
    if not row:
        return None
    ts = datetime.fromisoformat(row["fecha_consulta"])
    if (datetime.now() - ts).total_seconds() > CLIMA_TTL:
        return None
    return json.loads(row["clima_json"])


def _cache_clima_set(lat: float, lon: float, data: dict):
    """Guarda clima en caché SQLite."""
    now = datetime.now().isoformat()
    rlat = round(lat, 4)
    rlon = round(lon, 4)
    with _conn() as c:
        c.execute(
            "INSERT OR REPLACE INTO clima_cache (lat, lon, clima_json, fecha_consulta) VALUES (?,?,?,?)",
            (rlat, rlon, json.dumps(data, ensure_ascii=False), now),
        )


def obtener_clima(lat: float, lon: float) -> dict | None:
    """
    Obtiene clima actual vía OpenWeather.

    GET https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={KEY}&units=metric&lang=es

    Retorna dict con: temp (°C), sensacion_termica, descripcion, humedad_pct, viento_kmh,
    o None en caso de error o sin API key.
    """
    if not OPENWEATHER_API_KEY:
        return None

    _init_tables()

    # ── Caché ──
    cached = _cache_clima_get(lat, lon)
    if cached:
        return cached

    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "lat": lat,
            "lon": lon,
            "appid": OPENWEATHER_API_KEY,
            "units": "metric",
            "lang": "es",
        }
        resp = requests.get(url, params=params, timeout=8)
        if resp.status_code != 200:
            return None

        raw = resp.json()
        main = raw.get("main", {})
        wind = raw.get("wind", {})
        weather_list = raw.get("weather", [])

        descripcion = weather_list[0].get("description", "Desconocido") if weather_list else "Desconocido"
        # Capitalizar primera letra
        descripcion = descripcion[0].upper() + descripcion[1:] if descripcion else "Desconocido"

        # Convertir viento de m/s a km/h
        viento_ms = wind.get("speed", 0)
        viento_kmh = round(viento_ms * 3.6, 1)

        result = {
            "temp": main.get("temp"),
            "sensacion_termica": main.get("feels_like"),
            "descripcion": descripcion,
            "humedad_pct": main.get("humidity"),
            "viento_kmh": viento_kmh,
        }

        _cache_clima_set(lat, lon, result)
        return result

    except Exception:
        return None


# ═══════════════════════════════════════════════════════════════════════════════
# PASO 4 — get_stadium_weather (combinación)
# ═══════════════════════════════════════════════════════════════════════════════

def get_stadium_weather(equipo_local: str, equipo_visitante: str) -> dict | None:
    """
    Combina datos del estadio con clima en vivo.

    Args:
        equipo_local: nombre del equipo local
        equipo_visitante: nombre del equipo visitante

    Returns:
        dict: {
            estadio, ciudad, pais, capacidad, altitud_m,
            temp, sensacion, descripcion, humedad, viento
        }
        o None si no se encuentra el estadio.
    """
    estadio_data = obtener_datos_partido(equipo_local, equipo_visitante)
    if not estadio_data:
        return None

    lat = estadio_data.get("lat")
    lon = estadio_data.get("lon")

    clima_data = obtener_clima(lat, lon) if lat is not None and lon is not None else None

    result = {
        "estadio": estadio_data.get("nombre", ""),
        "ciudad": estadio_data.get("ciudad", ""),
        "pais": estadio_data.get("pais", ""),
        "capacidad": estadio_data.get("capacidad"),
        "altitud_m": estadio_data.get("altitud_m"),
        "temp": clima_data.get("temp") if clima_data else None,
        "sensacion": clima_data.get("sensacion_termica") if clima_data else None,
        "descripcion": clima_data.get("descripcion") if clima_data else None,
        "humedad": clima_data.get("humedad_pct") if clima_data else None,
        "viento": clima_data.get("viento_kmh") if clima_data else None,
    }

    return result
