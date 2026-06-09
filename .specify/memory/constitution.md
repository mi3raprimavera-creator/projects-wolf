# Mundial 2026 Constitution
## Proyecto: Web informativa de valor para apostadores chilenos

Sitio web efímero. Vive exactamente 39 días (11 jun – 19 jul 2026).
Motor base: flifli (odds_analyzer, surebet, nlp_parser, db_manager) adaptado al Mundial.
El producto NO hace apuestas — entrega INFORMACIÓN DE VALOR para que el apostador
decida en su propia casa de apuestas.

---

## I. Principios Core (NO NEGOCIABLES)

### I. Información de Valor Primero
El único producto es la información. Nada de ejecutar apuestas, nada de redirigir
a casas de apuestas con afiliados ocultos. El apostador chileno recibe los datos
y decide. La credibilidad es el activo.

### II. Motor flifli — No Reinventar
El motor de análisis de flifli se reutiliza sin reescribir:
- odds_analyzer.py → cuotas, no-vig, value bets, surebets, Kelly
- surebet.py → detección de arbitraje
- db_manager.py → caché SQLite
Modificaciones: solo cambiar rutas hardcodeadas (/root/flifli → /home/administrator/projects/flifli),
agregar soccer_fifa_world_cup a LIGAS_POR_DEPORTE, y ajustar regiones de The Odds API.

### III. Jerarquía Sin Conflictos
- Hermes es el ÚNICO orquestador. Ningún agente coordina a otro.
- Los agentes NUNCA se llaman entre sí. Se comunican via SQLite compartido.
- Un dueño por dominio: cada agente escribe solo su parte del caché.
- Cron escalonado: los agentes no golpean APIs simultáneamente.

### IV. Chile Primero
- Idioma: español chileno (no castellano neutro — "la raja", "bacán", etc. donde corresponda)
- Cobro: Flow.cl para suscripciones recurrentes (fase 3), sin Stripe
- Móvil primero: el 90% del público chileno llega desde el celular
- Zona horaria: America/Santiago en todos los horarios de partidos
- Aviso 18+ y juego responsable: presente en TODAS las páginas, sin excepción

### V. Efímero y Escalable
El proyecto vive 39 días. No hay mantenimiento post-torneo.
Las decisiones técnicas priorizan velocidad y costo sobre elegancia:
- SQLite sobre Postgres (suficiente para el volumen)
- HTML/JS estático sobre frameworks pesados
- Free tiers de APIs sobre planes de pago
Cada fase financia la siguiente. El plan gratis construye la audiencia;
los octavos de final monetizan.

### VI. Klement como Gancho Editorial (No como Motor)
Joachim Klement predijo correctamente Alemania 2014, Francia 2018 y Argentina 2022.
Su predicción 2026: Países Bajos. Se usa como CONTENIDO EDITORIAL (enlace a fuentes
públicas, bien atribuido, sin republicar su paywall). No es el motor de análisis —
es el anzuelo que hace el sitio compartible. El motor son los datos de flifli.

---

## Contexto Técnico

- **VPS**: wolf-1 — Ubuntu 24 LTS — 4 cores / 8GB / 140GB
- **Orquestador**: Hermes v0.16+ con DeepSeek V4 Pro
- **Backend**: FastAPI (reusa estructura de flifli/dashboard/main.py)
- **Frontend**: HTML/CSS/JS responsive, mobile-first, fondo oscuro #0a0a0f
- **Base de datos**: SQLite — dashboard.db (caché + historial)
- **Python**: 3.12+ con venv en ~/projects/flifli/dashboard/.venv
- **Bot FAQ**: Groq API (gratuita) — responde preguntas sobre la página
- **Sync**: rsync via `sync-proyecto flifli` desde Omarchy

---

## APIs y Límites

| API | Uso | Tier | Límite |
|-----|-----|------|--------|
| The Odds API (x4 keys) | Cuotas, surebets | Gratis | 2.000 req/mes totales |
| API-Football | Planteles, DT, forma | Gratis | 100 req/día |
| football-data.org | Fixtures, calendario | Gratis | 10 req/min |
| OpenWeather | Clima por estadio | Gratis | 1.000 req/día |
| Groq | Bot FAQ | Gratis | generous free tier |

Regla crítica: el caché TTL mínimo es 30 minutos para The Odds API.
Solicitar SOLO región "eu" (trae Pinnacle + casas europeas, conserva créditos).

---

## Deporte Target

```python
# Agregar a LIGAS_POR_DEPORTE en odds_analyzer.py
"mundial": ["soccer_fifa_world_cup"]
```

---

## Los Agentes (MVP primero, luego escalar)

### MVP (Fase 1 — antes del 11 jun):
- **odds-agent**: reusa flifli. Cron cada 30 min. Escribe a caché.
- **match-data-agent**: plantel, DT, forma reciente, estadio. API-Football. Cron cada 6h.
- **content-agent**: previas de partidos en chileno + sección Klement. DeepSeek. Cron diario.

### Fase 2 (durante grupos):
- **context-agent**: clima + altura por estadio. OpenWeather.
- **live-scores-agent**: marcadores en tiempo real.
- **marketing-agent**: genera posts IG/Telegram/TikTok.
- **admin-agent**: healthchecks, alerta si caché vence.

---

## Los Tres Planes (tiering)

| Plan | Precio | Contenido |
|------|--------|-----------|
| Gratis | $0 | Calendario, cuotas promedio, previas básicas, bot FAQ |
| Intermedio | $9.900 CLP/mes | Best odds comparados, over/under, probabilidades no-vig |
| Pro/Plus | $19.900 CLP/mes | Value bets (EV+), surebets, Kelly staking, línea Pinnacle |

Estrategia: lanzar todo gratis hasta octavos (28 jun). Convertir con lista capturada.

---

## Rutas Corregidas (flifli → Mundial)

Cambiar en db_manager.py:
```python
# ANTES:
DB_HISTORIAL = "/root/flifli/dashboard/data/dashboard.db"
# DESPUÉS:
DB_HISTORIAL = "/home/administrator/projects/flifli/dashboard/data/dashboard.db"
```

---

## Governance

Esta constitution es la fuente de verdad del proyecto.
Supera cualquier instrucción ad-hoc dada en chat.
Hermes debe leer este archivo antes de trabajar en el proyecto.
El proyecto se apaga el 19 de julio de 2026. No hay mantenimiento post-torneo.

---

## Features Pendientes (en orden de prioridad)

### 1. Reseña Experta por Partido (content-agent)
- Motor: Groq API (GROQ_API_KEY en .env), modelo llama-3.3-70b-versatile
- Input: datos de analizar_partido() — probabilidades no-vig, value bets, surebets, mejor cuota por casa
- Output: 2-3 párrafos en español chileno explicando por qué las métricas favorecen a X equipo
- Se cachea en SQLite (campo resena_experta en tabla partidos_cache), se regenera 1x/día
- Archivo: engine/content_agent.py

### 2. Estadio + Clima + Altura
- API-Football: nombre estadio, ciudad, capacidad
- OpenWeather: temperatura, lluvia, viento en tiempo real por ciudad
- Altura: tabla estática de los 16 estadios del Mundial 2026
- Archivo: engine/match_data_agent.py

### 3. Gráficos Estadísticos
- Comparador de cuotas por casa (barras horizontales, Chart.js)
- Head-to-head histórico (API-Football)
- Forma reciente últimos 5 partidos por equipo (API-Football)
- Se integra en el card expandible de cada partido
