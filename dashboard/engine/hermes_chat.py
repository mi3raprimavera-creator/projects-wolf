"""
Hermes Chat — Motor conversacional con base de conocimiento del sistema.
Responde preguntas sobre conceptos, métricas y funcionamiento de la app.
"""
import os
import re

# ── Base de conocimiento ───────────────────────────────────────────────────────

KB: dict[str, str] = {

"evitar": """🔴 **EVITAR** — La señal más conservadora de Hermes.

Aparece cuando el análisis estadístico detecta que **no hay ventaja real** en apostar a ese partido. Las cuotas del mercado reflejan correctamente las probabilidades reales y las casas no cometen errores explotables.

**¿Cuándo se activa?**
- EV (Valor Esperado) menor al 2%
- Probabilidad del favorito menor al 55%
- Sin discrepancias entre lo que estima el modelo y lo que ofrecen las casas

**¿Significa que el favorito va a perder?** No. Significa que apostar aquí no tiene ventaja estadística a largo plazo. Un apostador profesional solo entra cuando las probabilidades están a su favor — si no hay ventaja, no hay apuesta.

🧠 Regla de oro: EVITAR = el mercado ya lo sabe. No regales dinero.""",

"apostar": """🟢 **APOSTAR** — La señal más fuerte de Hermes.

Se activa cuando el sistema detecta una **oportunidad real de valor** — es decir, que las cuotas del mercado subestiman la probabilidad real de un resultado.

**¿Cuándo aparece?**
- EV positivo mayor al 5% (las casas están pagando más de lo que deberían)
- Probabilidad real del favorito mayor al 55%
- Consenso entre múltiples casas de apuestas

**¿Es garantía de ganar?** No existe tal cosa. APOSTAR significa que a largo plazo, si apuestas sistemáticamente en situaciones así, tendrás ganancia. Una apuesta individual puede perderse — el valor se demuestra en volumen.

📊 Stake sugerido: entre 1-5% del bankroll según el EV detectado.""",

"considerar": """🟡 **CONSIDERAR** — Señal intermedia de Hermes.

Hay indicios de ventaja pero no son lo suficientemente sólidos como para apostar con convicción. El mercado tiene una leve ineficiencia o el favorito tiene buena probabilidad pero la cuota no paga suficiente.

**¿Cuándo aparece?**
- EV entre 2-5%
- Favorito con probabilidad mayor al 62% aunque el EV sea bajo
- Situaciones donde monitorear el movimiento de cuotas puede revelar más

**Recomendación:** Si decides entrar, usa stake mínimo (1-2% bankroll) y revisa cómo se mueven las cuotas en las horas previas al partido. Un movimiento hacia tu selección confirma la ventaja.""",

"ev": """📊 **EV (Expected Value / Valor Esperado)**

El EV es el corazón del análisis profesional de apuestas. Mide cuánto ganarías (o perderías) en promedio por cada peso apostado a largo plazo.

**Fórmula:**
```
EV = (Probabilidad_real × Cuota) - 1
```

**Ejemplo:**
- Cuota ofrecida: 2.10 (implica 47.6% de probabilidad)
- Probabilidad real calculada: 55%
- EV = (0.55 × 2.10) - 1 = +15.5%

Eso significa que por cada $1.000 apostado, esperas ganar $155 a largo plazo.

**EV positivo = Value Bet = oportunidad.**
**EV negativo = las casas tienen ventaja = pierde a largo plazo.**

Hermes calcula el EV usando las probabilidades No-Vig vs las cuotas disponibles.""",

"surebet": """💎 **Surebet (Arbitraje deportivo)**

Un surebet es una situación donde las cuotas de diferentes casas permiten apostar en TODOS los resultados posibles y garantizar ganancia sin importar quién gane.

**¿Cómo es posible?**
Las casas de apuestas compiten entre sí y a veces sus márgenes generan una brecha explotable.

**Ejemplo:**
- Casa A paga 2.10 al Local
- Casa B paga 2.15 al Visitante
- Si la suma de (1/2.10 + 1/2.15) < 1.0, hay surebet

**En Hermes:**
Cuando detectas 💎 SUREBET, el sistema te muestra el % de retorno garantizado y cómo distribuir el capital entre las casas. Sin riesgo de perder.

⚠️ Atención: los surebets requieren actuar rápido — las cuotas cambian. También pueden llevar a limitación de cuenta si las casas detectan el patrón.""",

"poisson": """🔢 **Modelo de Goles Poisson**

Hermes usa la distribución de Poisson para modelar cuántos goles marcará cada equipo. Es el modelo estadístico más usado por analistas profesionales y quants de apuestas.

**¿Qué es lambda (λ)?**
Lambda es el promedio de goles esperados por equipo. Se calcula invirtiendo las cuotas Over/Under del mercado:
- λ_total: goles esperados del partido completo
- λ_local: porción de goles para el equipo local
- λ_visitante: porción para el visitante

**¿Para qué sirve?**
- Calcular la probabilidad exacta de cada marcador (1-0, 2-1, etc.)
- Estimar Over/Under 2.5 con mayor precisión que las cuotas brutas
- Detectar si el mercado Over/Under está mal priceado

**Ejemplo:**
Si λ_local = 1.5 y λ_visitante = 1.0, el marcador más probable es 1-0 (12%) seguido de 1-1 (12%).""",

"kelly": """📐 **Criterio de Kelly**

El Criterio de Kelly es una fórmula matemática para calcular el tamaño óptimo de apuesta que maximiza el crecimiento del bankroll a largo plazo.

**Fórmula Kelly completa:**
```
f* = (b × p - q) / b
```
- b = cuota decimal - 1
- p = probabilidad real de ganar
- q = probabilidad de perder (1 - p)

**En Hermes** se usa Kelly al 25% (fracción de Kelly) para ser más conservador y reducir la varianza:
```
Stake = (Kelly_completo × 0.25) × Bankroll
```

**¿Por qué 25%?** El Kelly completo puede ser agresivo y sufrir rachas malas dolorosas. El Kelly fraccionado protege el bankroll con menor varianza a cambio de crecimiento más lento pero más estable.""",

"no_vig": """⚖️ **Probabilidades No-Vig (Sin margen)**

Las casas de apuestas incluyen un margen (vig o juice) en sus cuotas para garantizar su ganancia. Las probabilidades brutas suman más del 100%.

**Ejemplo:**
- Cuota local 2.00 → implica 50%
- Cuota empate 3.50 → implica 28.6%
- Cuota visitante 3.80 → implica 26.3%
- **Total: 104.9%** — ese 4.9% es el margen de la casa

**No-Vig** elimina ese margen para ver las probabilidades REALES que el mercado asigna a cada resultado:
```
Prob_no_vig = (1/cuota) / suma_de_inversas
```

Hermes siempre muestra probabilidades No-Vig para que compares con tu propio modelo sin el sesgo de la casa.""",

"cuotas": """💹 **Cuotas (Odds) — Cómo leerlas**

Hermes usa cuotas en formato **decimal europeo** (el más intuitivo).

**¿Qué significa una cuota?**
La cuota es el multiplicador de tu apuesta si ganas.
- Cuota 2.50 → por $1.000 apostados ganas $2.500 (beneficio neto: $1.500)
- Cuota 1.20 → muy favorito, ganas $1.200 (beneficio: $200)
- Cuota 5.00 → gran outsider, ganas $5.000 (beneficio: $4.000)

**Mejor cuota:**
Hermes muestra en 🟢 verde la mejor cuota disponible entre todas las casas consultadas. Siempre apuesta en la casa que mejor paga.

**Cuota promedio:**
Promedio entre todas las casas — útil para calcular probabilidades de mercado.""",

"scheduler": """⏰ **Scheduler Automático**

Hermes tiene dos jobs automáticos que corren todos los días sin que hagas nada:

**📅 07:00 (hora Santiago)**
Descarga todos los partidos del día para las ligas configuradas → calcula predicciones automáticas → las guarda en la base de datos para tracking.

**📊 23:00 (hora Santiago)**
Busca los resultados reales de los partidos del día → los compara con las predicciones guardadas → actualiza la tabla de aciertos/fallos → aprende.

**¿Cómo ver el historial?**
Tab "Predicciones" → muestra todas las predicciones con su resultado real y si acertó o no.

**Ejecutar manualmente:**
En el tab "Sistema" puedes forzar ambos jobs cuando quieras. Útil si quieres actualizar datos sin esperar.""",

"forma": """📊 **Forma reciente del equipo**

La sección "Forma Reciente" muestra los últimos 5 resultados de cada equipo con chips de color:
- 🟢 **W** = Victoria
- 🟡 **D** = Empate
- 🔴 **L** = Derrota

**¿De dónde vienen estos datos?**
El sistema aprende con el tiempo. Cada noche a las 23:00 el scheduler verifica los resultados reales y los guarda. Al principio estará vacío — se va llenando solo con el uso.

**¿Por qué importa la forma?**
Un equipo en racha ganadora tiene factores psicológicos y físicos a favor. El modelo Poisson base no captura esto — la forma es información adicional cualitativa.""",

"estadio_clima": """🏟️ **Estadio, Clima y Altitud**

Hermes muestra información contextual clave que las casas de apuestas a menudo ignoran:

**Altitud:**
La altitud afecta el rendimiento físico de equipos no adaptados. El caso extremo es Cobresal en El Salvador (2.600 msnm) — los rivales visitantes siempre sufren en los primeros 45 minutos. Hermes marca ⚠️ cuando la altitud supera 1.500m.

**Clima:**
Temperatura, viento y humedad afectan el estilo de juego. Un partido con viento >40 km/h reduce los centros y el juego aéreo — impacta directamente el marcador.

**Ventaja local:**
% histórico de victorias del equipo en su estadio. Hermes lo cruza con las probabilidades del mercado para detectar si el mercado está subestimando la ventaja de jugar en casa.""",

"como_funciona": """⚡ **Cómo funciona Hermes Betting Intelligence**

Soy Hermes — tu analista profesional de apuestas deportivas. Así es mi flujo:

**1. Consultas en lenguaje natural**
Escribe lo que necesitas: "Colo-Colo hoy", "partidos NBA", "quien gana Real Madrid", "primera chilena de hoy".

**2. Datos en tiempo real**
Consulto TheOddsAPI v4 con cuotas de múltiples casas (Pinnacle, Bet365, Betway, Unibet y más). Caché de 30 minutos para no gastar créditos.

**3. Análisis automático**
Para cada partido calculo:
- Probabilidades No-Vig (reales sin margen)
- Modelo Poisson de goles (solo fútbol)
- Value Bets con EV positivo
- Surebets entre casas
- Señal: APOSTAR / CONSIDERAR / EVITAR

**4. Contexto enriquecido**
Estadio, ciudad, altitud, clima en tiempo real, forma reciente del equipo.

**5. Aprendizaje automático**
A las 07:00 genero predicciones diarias. A las 23:00 verifico resultados y aprendo. El tab "Predicciones" muestra el historial de aciertos.

💬 **Puedes preguntarme cualquier cosa aquí mismo** sobre lo que te muestro.""",

"ayuda": """💡 **¿En qué te puedo ayudar?**

Puedo hacer dos tipos de cosas:

**🔍 Análisis de partidos:**
- "Colo-Colo partidos de hoy"
- "Real Madrid vs Barcelona análisis"
- "Partidos de la Premier League"
- "Lakers NBA pronostico"
- "Primera chilena de hoy"

**💬 Explicarte cualquier concepto:**
- "¿Qué significa EVITAR?"
- "¿Cómo funciona el modelo Poisson?"
- "¿Qué es un surebet?"
- "¿Cómo se calcula el EV?"
- "¿Para qué sirve Kelly?"
- "¿Qué es No-Vig?"
- "¿Cómo funciona el scheduler?"

También puedes preguntarme sobre cualquier métrica o cuadro que veas en pantalla. ¡Dispara!""",
}

# ── Patrones de intención ─────────────────────────────────────────────────────

_QUESTION_PATTERNS = [
    r"qu[eé]\s+(significa|quiere\s+decir|es|son|fue|hace|muestra|indica)",
    r"c[oó]mo\s+(funciona|se\s+calcula|se\s+usa|lo\s+uso|interpreto|leer?)",
    r"para\s+qu[eé]\s+sirve",
    r"explic[a-z]*",
    r"no\s+entiendo",
    r"ayuda[m]?[e]?",
    r"qu[eé]\s+puedo\s+(preguntar|hacer|pedir|consultar)",
    r"qu[eé]\s+puedes\s+(hacer|decirme|mostrarme)",
    r"por\s+qu[eé]\s+(dice|marca|muestra|aparece|sale|apareci[oó])",
    r"cu[aá]ndo\s+(aparece|se\s+activa|marca)",
    r"qu[eé]\s+significa\s+(el\s+)?(rojo|verde|amarillo|cuadro|badge|señal)",
    r"\?$",   # cualquier cosa que termine en ?
]

_CONCEPT_MAP: dict[str, list[str]] = {
    "evitar":        ["evitar", "rojo", "señal roja", "cuadro rojo", "no apostar", "por qué evitar"],
    "apostar":       ["apostar", "verde", "señal verde", "cuadro verde"],
    "considerar":    ["considerar", "amarillo", "señal amarilla"],
    "ev":            ["ev", "valor esperado", "value bet", "ev positivo", "ev+", "expected value"],
    "surebet":       ["surebet", "sure bet", "arbitraje", "arb", "apuesta segura", "garantizado", "garantizada"],
    "poisson":       ["poisson", "distribución", "goles esperados", "lambda", "modelo goles", "modelo de goles"],
    "kelly":         ["kelly", "criterio kelly", "stake kelly", "fracción kelly"],
    "no_vig":        ["no vig", "novig", "sin margen", "probabilidad real", "prob real", "sin vig"],
    "cuotas":        ["cuota", "cuotas", "odds", "decimal", "cómo leer cuota"],
    "scheduler":     ["scheduler", "predicciones automáticas", "job", "automático", "07:00", "23:00", "horario"],
    "forma":         ["forma", "últimos partidos", "ultimos partidos", "historial", "racha", "w d l"],
    "estadio_clima": ["estadio", "clima", "altitud", "temperatura", "ventaja local", "viento", "altura"],
    "como_funciona": ["cómo funciona", "como funciona", "cómo usar", "como usar", "cómo te uso",
                      "como te uso", "qué puedo", "que puedo", "cómo usas", "como usas"],
    "ayuda":         ["ayuda", "help", "que haces", "qué haces", "menu", "opciones", "comandos"],
}


def _is_conversational(texto: str) -> bool:
    t = texto.lower().strip()
    for pat in _QUESTION_PATTERNS:
        if re.search(pat, t):
            return True
    for concept_keywords in _CONCEPT_MAP.values():
        for kw in concept_keywords:
            if kw in t and len(t) < 80:  # frase corta + concepto = pregunta
                return True
    return False


def _find_topic(texto: str) -> str | None:
    t = texto.lower()
    for topic, keywords in _CONCEPT_MAP.items():
        for kw in keywords:
            if kw in t:
                return topic
    return None


def _try_claude_chat(texto: str, contexto_extra: str = "") -> str | None:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        system = (
            "Eres Hermes, el asistente experto de Hermes Betting Intelligence. "
            "Responde en español. Sé claro, directo y útil. Máximo 200 palabras. "
            "Usa formato markdown con **negritas** para términos clave. "
            "El usuario está en la app de análisis de apuestas deportivas.\n\n"
            "CONCEPTOS DEL SISTEMA:\n"
            "- Señales: APOSTAR (🟢 EV>5%, prob>55%), CONSIDERAR (🟡 EV 2-5%), EVITAR (🔴 sin ventaja)\n"
            "- EV = (prob_real × cuota) - 1 — mide ventaja esperada\n"
            "- No-Vig = probabilidades sin margen de casa\n"
            "- Surebet = apostar todos los resultados y ganar sin importar el marcador\n"
            "- Poisson = modelo estadístico de goles esperados (solo fútbol)\n"
            "- Kelly 25% = fórmula de tamaño óptimo de apuesta\n"
            "- Scheduler: predicciones 07:00, resultados 23:00 (hora Santiago)\n"
            f"{contexto_extra}"
        )
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=350,
            system=system,
            messages=[{"role": "user", "content": texto}],
        )
        return response.content[0].text
    except Exception:
        return None


def responder_chat(texto: str) -> dict:
    """
    Devuelve {"tipo": "chat", "respuesta": "..."} si es pregunta conversacional,
    o None si debe procesarse como consulta de partido.
    """
    if not _is_conversational(texto):
        return None

    topic = _find_topic(texto)

    # Intentar con Claude si está disponible
    claude_resp = _try_claude_chat(texto)
    if claude_resp:
        return {"tipo": "chat", "respuesta": claude_resp, "fuente": "claude-ai"}

    # Fallback: base de conocimiento
    if topic and topic in KB:
        return {"tipo": "chat", "respuesta": KB[topic], "fuente": "knowledge-base"}

    # Respuesta genérica de ayuda
    return {"tipo": "chat", "respuesta": KB["ayuda"], "fuente": "knowledge-base"}
