import requests
import time

_weather_cache: dict = {}
_WEATHER_TTL = 3600

WEATHER_DESC = {
    0: "☀️ Despejado", 1: "🌤 Mayorm. despejado", 2: "⛅ Parcialmente nublado",
    3: "☁️ Nublado", 45: "🌫 Niebla", 48: "🌫 Niebla con escarcha",
    51: "🌦 Llovizna leve", 53: "🌧 Llovizna", 55: "🌧 Llovizna intensa",
    61: "🌧 Lluvia leve", 63: "🌧 Lluvia moderada", 65: "⛈ Lluvia intensa",
    71: "🌨 Nevada leve", 73: "❄️ Nevada", 75: "❄️ Nevada intensa",
    80: "🌦 Chubascos", 81: "🌧 Chubascos moderados", 82: "⛈ Chubascos fuertes",
    95: "⛈ Tormenta", 96: "⛈ Tormenta con granizo", 99: "⛈ Tormenta severa",
}

EQUIPOS_INFO: dict = {
    # ── Chile ─────────────────────────────────────────────────────────────────
    "colo-colo": {
        "nombre_oficial": "Club Social y Deportivo Colo-Colo",
        "estadio": "Estadio Monumental David Arellano", "capacidad": 47347,
        "ciudad": "Santiago", "pais": "Chile",
        "altitud_m": 540, "lat": -33.4614, "lon": -70.6093,
        "ventaja_local_pct": 62,
        "colores": "Blanco y Negro",
        "hinchada": "El Cacique — mayor fanbase de Chile",
    },
    "universidad de chile": {
        "nombre_oficial": "Club Universidad de Chile",
        "estadio": "Estadio Nacional Julio Martínez Prádanos", "capacidad": 48665,
        "ciudad": "Santiago", "pais": "Chile",
        "altitud_m": 520, "lat": -33.4640, "lon": -70.6093,
        "ventaja_local_pct": 58,
        "colores": "Azul y Rojo",
        "hinchada": "La U — segundo más popular de Chile",
    },
    "universidad católica": {
        "nombre_oficial": "Club Deportivo Universidad Católica",
        "estadio": "Estadio San Carlos de Apoquindo", "capacidad": 14000,
        "ciudad": "Santiago", "pais": "Chile",
        "altitud_m": 800, "lat": -33.3845, "lon": -70.5545,
        "ventaja_local_pct": 60,
        "colores": "Azul y Blanco",
        "hinchada": "Los Cruzados",
    },
    "cobresal": {
        "nombre_oficial": "Club de Deportes Cobresal",
        "estadio": "Estadio El Cobre", "capacidad": 5000,
        "ciudad": "El Salvador", "pais": "Chile",
        "altitud_m": 2600, "lat": -26.2606, "lon": -69.6461,
        "ventaja_local_pct": 72,
        "colores": "Naranja y Negro",
        "hinchada": "Ventaja altitudinal extrema (2.600 msnm) — rivales siempre afectados",
    },
    "o'higgins": {
        "nombre_oficial": "Club Deportivo O'Higgins",
        "estadio": "Estadio El Teniente", "capacidad": 21000,
        "ciudad": "Rancagua", "pais": "Chile",
        "altitud_m": 520, "lat": -34.1640, "lon": -70.7420,
        "ventaja_local_pct": 58,
        "colores": "Rojo y Blanco",
        "hinchada": "Los Rancagüinos",
    },
    "palestino": {
        "nombre_oficial": "Club Deportivo Palestino",
        "estadio": "Estadio Municipal La Cisterna", "capacidad": 8000,
        "ciudad": "Santiago", "pais": "Chile",
        "altitud_m": 530, "lat": -33.5276, "lon": -70.6550,
        "ventaja_local_pct": 57,
        "colores": "Rojo, Blanco y Verde",
        "hinchada": "La Árabe",
    },
    "audax italiano": {
        "nombre_oficial": "Audax Italiano La Florida",
        "estadio": "Estadio Bicentenario La Florida", "capacidad": 12500,
        "ciudad": "Santiago", "pais": "Chile",
        "altitud_m": 560, "lat": -33.5148, "lon": -70.5671,
        "ventaja_local_pct": 56,
        "colores": "Verde y Blanco",
        "hinchada": "Los Itálicos",
    },
    "huachipato": {
        "nombre_oficial": "Club Deportivo Huachipato",
        "estadio": "Estadio CAP", "capacidad": 20000,
        "ciudad": "Talcahuano", "pais": "Chile",
        "altitud_m": 10, "lat": -36.6153, "lon": -73.0983,
        "ventaja_local_pct": 58,
        "colores": "Azul y Rojo",
        "hinchada": "Los Siderúrgicos",
    },
    "deportes iquique": {
        "nombre_oficial": "Deportes Iquique",
        "estadio": "Estadio Cavancha", "capacidad": 9000,
        "ciudad": "Iquique", "pais": "Chile",
        "altitud_m": 12, "lat": -20.2182, "lon": -70.1553,
        "ventaja_local_pct": 57,
        "colores": "Azul y Blanco",
        "hinchada": "Los Dragones Celestiales",
    },
    # ── España ────────────────────────────────────────────────────────────────
    "real madrid": {
        "nombre_oficial": "Real Madrid Club de Fútbol",
        "estadio": "Estadio Santiago Bernabéu", "capacidad": 81044,
        "ciudad": "Madrid", "pais": "España",
        "altitud_m": 667, "lat": 40.4531, "lon": -3.6883,
        "ventaja_local_pct": 68,
        "colores": "Blanco",
        "hinchada": "Madridismo — más de 95M seguidores globales",
    },
    "fc barcelona": {
        "nombre_oficial": "Futbol Club Barcelona",
        "estadio": "Estadio Olímpico Lluís Companys", "capacidad": 55926,
        "ciudad": "Barcelona", "pais": "España",
        "altitud_m": 5, "lat": 41.3650, "lon": 2.1532,
        "ventaja_local_pct": 65,
        "colores": "Azulgrana",
        "hinchada": "Culés — más de 90M seguidores globales",
    },
    "atletico de madrid": {
        "nombre_oficial": "Club Atlético de Madrid",
        "estadio": "Estadio Metropolitano Civitas", "capacidad": 68456,
        "ciudad": "Madrid", "pais": "España",
        "altitud_m": 625, "lat": 40.4361, "lon": -3.5995,
        "ventaja_local_pct": 63,
        "colores": "Rojo y Blanco",
        "hinchada": "Los Colchoneros",
    },
    "sevilla": {
        "nombre_oficial": "Sevilla FC",
        "estadio": "Estadio Ramón Sánchez-Pizjuán", "capacidad": 42714,
        "ciudad": "Sevilla", "pais": "España",
        "altitud_m": 9, "lat": 37.3840, "lon": -5.9706,
        "ventaja_local_pct": 62,
        "colores": "Blanco y Rojo",
        "hinchada": "Los Nervionenses",
    },
    "villarreal": {
        "nombre_oficial": "Villarreal CF",
        "estadio": "Estadio de La Cerámica", "capacidad": 23500,
        "ciudad": "Villarreal", "pais": "España",
        "altitud_m": 40, "lat": 39.9447, "lon": -0.1022,
        "ventaja_local_pct": 60,
        "colores": "Amarillo",
        "hinchada": "El Submarino Amarillo",
    },
    # ── Inglaterra ────────────────────────────────────────────────────────────
    "manchester city": {
        "nombre_oficial": "Manchester City FC",
        "estadio": "Etihad Stadium", "capacidad": 53400,
        "ciudad": "Manchester", "pais": "Inglaterra",
        "altitud_m": 38, "lat": 53.4831, "lon": -2.2004,
        "ventaja_local_pct": 70,
        "colores": "Azul Cielo",
        "hinchada": "Citizens",
    },
    "arsenal": {
        "nombre_oficial": "Arsenal FC",
        "estadio": "Emirates Stadium", "capacidad": 60704,
        "ciudad": "Londres", "pais": "Inglaterra",
        "altitud_m": 20, "lat": 51.5549, "lon": -0.1084,
        "ventaja_local_pct": 65,
        "colores": "Rojo y Blanco",
        "hinchada": "Gunners",
    },
    "liverpool": {
        "nombre_oficial": "Liverpool FC",
        "estadio": "Anfield", "capacidad": 61276,
        "ciudad": "Liverpool", "pais": "Inglaterra",
        "altitud_m": 17, "lat": 53.4308, "lon": -2.9608,
        "ventaja_local_pct": 68,
        "colores": "Rojo",
        "hinchada": "Reds — You'll Never Walk Alone",
    },
    "chelsea": {
        "nombre_oficial": "Chelsea FC",
        "estadio": "Stamford Bridge", "capacidad": 40173,
        "ciudad": "Londres", "pais": "Inglaterra",
        "altitud_m": 8, "lat": 51.4816, "lon": -0.1909,
        "ventaja_local_pct": 62,
        "colores": "Azul",
        "hinchada": "Blues",
    },
    "manchester united": {
        "nombre_oficial": "Manchester United FC",
        "estadio": "Old Trafford", "capacidad": 74310,
        "ciudad": "Manchester", "pais": "Inglaterra",
        "altitud_m": 41, "lat": 53.4631, "lon": -2.2913,
        "ventaja_local_pct": 63,
        "colores": "Rojo",
        "hinchada": "Red Devils",
    },
    "tottenham hotspur": {
        "nombre_oficial": "Tottenham Hotspur FC",
        "estadio": "Tottenham Hotspur Stadium", "capacidad": 62850,
        "ciudad": "Londres", "pais": "Inglaterra",
        "altitud_m": 14, "lat": 51.6042, "lon": -0.0664,
        "ventaja_local_pct": 60,
        "colores": "Blanco",
        "hinchada": "Spurs",
    },
    "newcastle united": {
        "nombre_oficial": "Newcastle United FC",
        "estadio": "St. James' Park", "capacidad": 52305,
        "ciudad": "Newcastle", "pais": "Inglaterra",
        "altitud_m": 54, "lat": 54.9756, "lon": -1.6217,
        "ventaja_local_pct": 63,
        "colores": "Blanco y Negro",
        "hinchada": "Toon Army",
    },
    # ── Italia ────────────────────────────────────────────────────────────────
    "juventus": {
        "nombre_oficial": "Juventus FC",
        "estadio": "Allianz Stadium", "capacidad": 41507,
        "ciudad": "Turín", "pais": "Italia",
        "altitud_m": 239, "lat": 45.1096, "lon": 7.6412,
        "ventaja_local_pct": 66,
        "colores": "Blanco y Negro",
        "hinchada": "Bianconeri",
    },
    "inter milan": {
        "nombre_oficial": "FC Internazionale Milano",
        "estadio": "Stadio Giuseppe Meazza (San Siro)", "capacidad": 75923,
        "ciudad": "Milán", "pais": "Italia",
        "altitud_m": 122, "lat": 45.4781, "lon": 9.1240,
        "ventaja_local_pct": 63,
        "colores": "Azul y Negro",
        "hinchada": "Nerazzurri",
    },
    "ac milan": {
        "nombre_oficial": "AC Milan",
        "estadio": "Stadio Giuseppe Meazza (San Siro)", "capacidad": 75923,
        "ciudad": "Milán", "pais": "Italia",
        "altitud_m": 122, "lat": 45.4781, "lon": 9.1240,
        "ventaja_local_pct": 62,
        "colores": "Rojo y Negro",
        "hinchada": "Rossoneri",
    },
    "napoli": {
        "nombre_oficial": "SSC Napoli",
        "estadio": "Stadio Diego Armando Maradona", "capacidad": 54726,
        "ciudad": "Nápoles", "pais": "Italia",
        "altitud_m": 17, "lat": 40.8279, "lon": 14.1931,
        "ventaja_local_pct": 65,
        "colores": "Azul",
        "hinchada": "Azzurri Partenopei",
    },
    "roma": {
        "nombre_oficial": "AS Roma",
        "estadio": "Stadio Olimpico", "capacidad": 70634,
        "ciudad": "Roma", "pais": "Italia",
        "altitud_m": 20, "lat": 41.9341, "lon": 12.4547,
        "ventaja_local_pct": 62,
        "colores": "Rojo y Amarillo",
        "hinchada": "Giallorossi",
    },
    # ── Alemania ──────────────────────────────────────────────────────────────
    "bayern munich": {
        "nombre_oficial": "FC Bayern München",
        "estadio": "Allianz Arena", "capacidad": 75024,
        "ciudad": "Múnich", "pais": "Alemania",
        "altitud_m": 521, "lat": 48.2188, "lon": 11.6248,
        "ventaja_local_pct": 73,
        "colores": "Rojo y Blanco",
        "hinchada": "Die Roten",
    },
    "borussia dortmund": {
        "nombre_oficial": "Borussia Dortmund",
        "estadio": "Signal Iduna Park", "capacidad": 81365,
        "ciudad": "Dortmund", "pais": "Alemania",
        "altitud_m": 86, "lat": 51.4926, "lon": 7.4518,
        "ventaja_local_pct": 67,
        "colores": "Amarillo y Negro",
        "hinchada": "Die Schwarzgelben — Yellow Wall",
    },
    "bayer leverkusen": {
        "nombre_oficial": "Bayer 04 Leverkusen",
        "estadio": "BayArena", "capacidad": 30210,
        "ciudad": "Leverkusen", "pais": "Alemania",
        "altitud_m": 51, "lat": 51.0386, "lon": 6.9858,
        "ventaja_local_pct": 62,
        "colores": "Rojo y Negro",
        "hinchada": "Die Werkself",
    },
    # ── Francia ───────────────────────────────────────────────────────────────
    "paris saint-germain": {
        "nombre_oficial": "Paris Saint-Germain FC",
        "estadio": "Parc des Princes", "capacidad": 47929,
        "ciudad": "París", "pais": "Francia",
        "altitud_m": 35, "lat": 48.8414, "lon": 2.2530,
        "ventaja_local_pct": 70,
        "colores": "Azul, Rojo y Blanco",
        "hinchada": "Les Parisiens",
    },
    "olympique marseille": {
        "nombre_oficial": "Olympique de Marseille",
        "estadio": "Stade Vélodrome", "capacidad": 67394,
        "ciudad": "Marsella", "pais": "Francia",
        "altitud_m": 0, "lat": 43.2699, "lon": 5.3956,
        "ventaja_local_pct": 65,
        "colores": "Blanco y Azul",
        "hinchada": "Les Phocéens",
    },
    # ── Portugal ──────────────────────────────────────────────────────────────
    "benfica": {
        "nombre_oficial": "Sport Lisboa e Benfica",
        "estadio": "Estádio da Luz", "capacidad": 64642,
        "ciudad": "Lisboa", "pais": "Portugal",
        "altitud_m": 86, "lat": 38.7526, "lon": -9.1846,
        "ventaja_local_pct": 66,
        "colores": "Rojo y Blanco",
        "hinchada": "As Águias",
    },
    "porto": {
        "nombre_oficial": "FC Porto",
        "estadio": "Estádio do Dragão", "capacidad": 50033,
        "ciudad": "Porto", "pais": "Portugal",
        "altitud_m": 70, "lat": 41.1617, "lon": -8.5836,
        "ventaja_local_pct": 65,
        "colores": "Azul y Blanco",
        "hinchada": "Os Dragões",
    },
    # ── Argentina ─────────────────────────────────────────────────────────────
    "boca juniors": {
        "nombre_oficial": "Club Atlético Boca Juniors",
        "estadio": "Estadio Alberto J. Armando (La Bombonera)", "capacidad": 54000,
        "ciudad": "Buenos Aires", "pais": "Argentina",
        "altitud_m": 25, "lat": -34.6346, "lon": -58.3648,
        "ventaja_local_pct": 72,
        "colores": "Azul y Amarillo",
        "hinchada": "La 12 — La Bombonera no tiembla, late",
    },
    "river plate": {
        "nombre_oficial": "Club Atlético River Plate",
        "estadio": "Estadio Monumental Antonio Vespucio Liberti", "capacidad": 84567,
        "ciudad": "Buenos Aires", "pais": "Argentina",
        "altitud_m": 25, "lat": -34.5452, "lon": -58.4492,
        "ventaja_local_pct": 68,
        "colores": "Blanco y Rojo",
        "hinchada": "Los Millonarios",
    },
    # ── NBA ───────────────────────────────────────────────────────────────────
    "los angeles lakers": {
        "nombre_oficial": "Los Angeles Lakers",
        "estadio": "Crypto.com Arena", "capacidad": 19379,
        "ciudad": "Los Ángeles", "pais": "EE.UU.",
        "altitud_m": 71, "lat": 34.0430, "lon": -118.2673,
        "ventaja_local_pct": 60,
        "colores": "Púrpura y Dorado",
        "hinchada": "Laker Nation",
    },
    "boston celtics": {
        "nombre_oficial": "Boston Celtics",
        "estadio": "TD Garden", "capacidad": 19156,
        "ciudad": "Boston", "pais": "EE.UU.",
        "altitud_m": 9, "lat": 42.3662, "lon": -71.0621,
        "ventaja_local_pct": 62,
        "colores": "Verde y Blanco",
        "hinchada": "Celtic Pride",
    },
    "golden state warriors": {
        "nombre_oficial": "Golden State Warriors",
        "estadio": "Chase Center", "capacidad": 18064,
        "ciudad": "San Francisco", "pais": "EE.UU.",
        "altitud_m": 4, "lat": 37.7680, "lon": -122.3877,
        "ventaja_local_pct": 63,
        "colores": "Azul y Dorado",
        "hinchada": "Dub Nation",
    },
    "miami heat": {
        "nombre_oficial": "Miami Heat",
        "estadio": "Kaseya Center", "capacidad": 19600,
        "ciudad": "Miami", "pais": "EE.UU.",
        "altitud_m": 3, "lat": 25.7814, "lon": -80.1870,
        "ventaja_local_pct": 60,
        "colores": "Rojo, Negro y Blanco",
        "hinchada": "Heat Nation",
    },
}

ALIASES: dict = {
    # Barcelona
    "barça": "fc barcelona", "barca": "fc barcelona", "barcelona": "fc barcelona",
    # Madrid
    "madrid": "real madrid",
    "atletico": "atletico de madrid", "atleti": "atletico de madrid",
    # England
    "man city": "manchester city", "city": "manchester city",
    "man united": "manchester united", "united": "manchester united", "man utd": "manchester united",
    "spurs": "tottenham hotspur", "tottenham": "tottenham hotspur",
    "newcastle": "newcastle united",
    # Italy
    "milan": "ac milan", "inter": "inter milan",
    # Germany
    "bayern": "bayern munich", "dortmund": "borussia dortmund", "bvb": "borussia dortmund",
    "leverkusen": "bayer leverkusen",
    # France
    "psg": "paris saint-germain", "marseille": "olympique marseille",
    # Chile
    "u de chile": "universidad de chile", "la u": "universidad de chile",
    "u católica": "universidad católica", "la católica": "universidad católica", "católica": "universidad católica",
    "la u": "universidad de chile",
    # Argentina
    "boca": "boca juniors", "river": "river plate",
    # NBA
    "lakers": "los angeles lakers", "celtics": "boston celtics",
    "warriors": "golden state warriors", "heat": "miami heat",
}


def obtener_info_equipo(nombre: str) -> dict | None:
    if not nombre:
        return None
    key = nombre.lower().strip()
    if key in EQUIPOS_INFO:
        return EQUIPOS_INFO[key]
    if key in ALIASES:
        return EQUIPOS_INFO.get(ALIASES[key])
    # Partial match
    for k in EQUIPOS_INFO:
        if k in key or key in k:
            return EQUIPOS_INFO[k]
    return None


def obtener_clima(lat: float, lon: float) -> dict | None:
    cache_key = f"{round(lat,2)},{round(lon,2)}"
    cached = _weather_cache.get(cache_key)
    if cached and (time.time() - cached["ts"]) < _WEATHER_TTL:
        return cached["data"]

    try:
        url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            "&current=temperature_2m,weather_code,wind_speed_10m,relative_humidity_2m"
            "&wind_speed_unit=kmh&timezone=auto"
        )
        resp = requests.get(url, timeout=5)
        if resp.status_code != 200:
            return None
        raw = resp.json().get("current", {})
        code = raw.get("weather_code", 0)
        result = {
            "descripcion": WEATHER_DESC.get(code, "Desconocido"),
            "temperatura_c": raw.get("temperature_2m"),
            "viento_kmh": raw.get("wind_speed_10m"),
            "humedad_pct": raw.get("relative_humidity_2m"),
        }
        _weather_cache[cache_key] = {"ts": time.time(), "data": result}
        return result
    except Exception:
        return None
