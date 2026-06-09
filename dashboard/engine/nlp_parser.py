import re

EQUIPOS_FUTBOL = {
    "colo colo": "Colo-Colo", "colocolo": "Colo-Colo",
    "universidad de chile": "Universidad de Chile", "la u": "Universidad de Chile", "udechile": "Universidad de Chile",
    "universidad catolica": "Universidad Católica", "la catolica": "Universidad Católica", "uc": "Universidad Católica",
    "cobresal": "Cobresal", "palestino": "Palestino",
    "real madrid": "Real Madrid", "madrid": "Real Madrid",
    "barcelona": "FC Barcelona", "barça": "FC Barcelona", "fc barcelona": "FC Barcelona",
    "manchester city": "Manchester City", "man city": "Manchester City", "mancity": "Manchester City",
    "manchester united": "Manchester United", "man united": "Manchester United", "manu": "Manchester United",
    "liverpool": "Liverpool", "arsenal": "Arsenal",
    "chelsea": "Chelsea", "tottenham": "Tottenham",
    "bayern munich": "Bayern Munich", "bayern": "Bayern Munich",
    "borussia dortmund": "Borussia Dortmund", "dortmund": "Borussia Dortmund",
    "psg": "Paris Saint-Germain", "paris saint germain": "Paris Saint-Germain",
    "juventus": "Juventus", "inter de milan": "Inter Milan", "inter": "Inter Milan",
    "ac milan": "AC Milan", "milan": "AC Milan",
    "atletico madrid": "Atlético Madrid", "atletico": "Atlético Madrid",
    "sevilla": "Sevilla", "valencia": "Valencia",
    "ajax": "Ajax", "porto": "Porto", "benfica": "Benfica",
    "celtic": "Celtic", "rangers": "Rangers",
    "flamengo": "Flamengo", "palmeiras": "Palmeiras", "river plate": "River Plate", "boca juniors": "Boca Juniors",
}

EQUIPOS_TENIS = {
    "carlos alcaraz": "Alcaraz", "alcaraz": "Alcaraz",
    "jannik sinner": "Sinner", "sinner": "Sinner",
    "novak djokovic": "Djokovic", "djokovic": "Djokovic",
    "rafael nadal": "Nadal", "nadal": "Nadal",
    "daniil medvedev": "Medvedev", "medvedev": "Medvedev",
    "alexander zverev": "Zverev", "zverev": "Zverev",
    "holger rune": "Rune", "rune": "Rune",
}

EQUIPOS_BASKET = {
    "lakers": "Los Angeles Lakers", "la lakers": "Los Angeles Lakers",
    "warriors": "Golden State Warriors", "golden state": "Golden State Warriors",
    "celtics": "Boston Celtics", "boston celtics": "Boston Celtics",
    "bulls": "Chicago Bulls", "chicago bulls": "Chicago Bulls",
    "heat": "Miami Heat", "miami heat": "Miami Heat",
    "bucks": "Milwaukee Bucks", "milwaukee bucks": "Milwaukee Bucks",
    "nuggets": "Denver Nuggets", "denver nuggets": "Denver Nuggets",
    "76ers": "Philadelphia 76ers", "philadelphia": "Philadelphia 76ers",
    "spurs": "San Antonio Spurs", "san antonio": "San Antonio Spurs",
    "mavericks": "Dallas Mavericks", "dallas mavericks": "Dallas Mavericks",
    "suns": "Phoenix Suns", "phoenix suns": "Phoenix Suns",
    "cavaliers": "Cleveland Cavaliers", "cleveland": "Cleveland Cavaliers",
    "knicks": "New York Knicks", "ny knicks": "New York Knicks",
    "clippers": "LA Clippers", "la clippers": "LA Clippers",
}

SPORT_KEYWORDS = {
    "futbol": "soccer", "fútbol": "soccer", "football": "soccer", "soccer": "soccer",
    "chile": "soccer", "liga": "soccer", "premier": "soccer", "la liga": "soccer",
    "tenis": "tennis", "tennis": "tennis",
    "basquet": "basketball", "basquetbol": "basketball", "basketball": "basketball", "nba": "basketball",
}


def extraer_deporte(texto):
    texto_lower = texto.lower()
    for keyword, sport in SPORT_KEYWORDS.items():
        if keyword in texto_lower:
            return sport
    return "soccer"


def extraer_equipos(texto):
    texto_lower = texto.lower()
    equipos_encontrados = []

    todos_equipos = {**EQUIPOS_FUTBOL, **EQUIPOS_TENIS, **EQUIPOS_BASKET}
    sorted_keys = sorted(todos_equipos.keys(), key=len, reverse=True)

    for key in sorted_keys:
        if key in texto_lower:
            equipos_encontrados.append(todos_equipos[key])

    return equipos_encontrados


def analizar_prompt(texto):
    deporte = extraer_deporte(texto)
    equipos = extraer_equipos(texto)

    es_pregunta_general = any(p in texto.lower() for p in [
        "que juega", "cuando juega", "partidos de hoy",
        "informacion", "dame info", "probabilidad",
        "quien gana", "va a ganar", "pronostico",
    ])

    return {
        "texto_original": texto,
        "deporte": deporte,
        "equipos": equipos,
        "es_pregunta_general": es_pregunta_general,
    }
