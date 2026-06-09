# CLAUDE.md — Contexto del Proyecto FLIFLI

## Qué es este proyecto
Sistema multi-agente de inversión deportiva. Detecta surebets (arbitraje), value bets (EV+) y oportunidades de matched betting usando cuotas en vivo de TheOddsAPI. Interfaz tipo ChatGPT para consultar partidos.

## Estructura del proyecto
```
/root/flifli/
├── CLAUDE.md                       ← Este archivo
├── README.md                       ← Documentación del proyecto
├── hermes-pipeline.sh              ← Pipeline automático de 2h (bash)
├── dashboard/
│   ├── main.py                     ← FastAPI backend (puerto 8765)
│   ├── run.sh                      ← Script de inicio (exporta ODDS_API_KEY_PRIMARY)
│   ├── start.sh                    ← Script alternativo de inicio
│   ├── requirements.txt            ← fastapi, uvicorn, requests, python-dotenv, jinja2
│   ├── templates/index.html        ← Frontend ChatGPT-like
│   ├── data/dashboard.db           ← SQLite: historial de consultas
│   └── engine/
│       ├── nlp_parser.py           ← Extrae equipos y deporte del texto libre
│       ├── odds_analyzer.py        ← Consulta TheOddsAPI, cálculo no-vig
│       ├── surebet.py              ← Detección de arbitraje + cálculo EV+
│       └── db_manager.py           ← CRUD sobre dashboard.db
└── .hermes/
    ├── SOUL.md                     ← Personalidad del orquestador Hermes
    ├── logs/                       ← agent.log, errors.log
    └── skills/                     ← 8 skills .md para Hermes Agent
        ├── orchestrator.skill.md
        ├── data-feed.skill.md
        ├── value-bet.skill.md
        ├── surebet.skill.md
        ├── matched-bet.skill.md
        ├── risk-manager.skill.md
        ├── scout-ia.skill.md
        └── report-engine.skill.md

/root/legacy_bots/
├── Surebet/                        ← Bot de arbitraje (scripts Python)
│   ├── ingesta_api_rotativo.py     ← Ingesta TheOddsAPI con 4 keys
│   ├── cerebro_avanzado.py         ← Value betting con Pinnacle como brújula
│   ├── trader_virtual.py           ← Ejecución virtual de apuestas
│   ├── resolver_realidad.py        ← Resolución de apuestas pendientes
│   ├── surebet_pro.db              ← DB principal de los bots
│   └── .env                        ← API keys (ver sección API KEYS)
├── Value_Bet/                      ← Bot con Gemini + Playwright scraping
│   ├── analista_ia.py              ← Análisis con Google Gemini + Telegram
│   ├── scout_completo.py           ← Scraping Flashscore con Playwright
│   └── data/                       ← Datos scrapeados
├── Matched_Betting/                ← Bot de lavado de bonos
└── bott-net/                       ← Bot de arbitraje (arquitectura Kimi)
```

## API Keys — estado actual

### TheOddsAPI (key activa — 500 créditos)
- Archivo: `/root/flifli/dashboard/.env`
- `ODDS_API_KEY_PRIMARY=7855d68bf03dd0abbb32bc0c9a201839`
- El dashboard usa SOLO esta key. Caché de 30 min para conservar créditos.
- Las otras 3 keys en `/root/legacy_bots/Surebet/.env` NO se usan en el dashboard.

### Groq (análisis IA de apuestas)
- Archivo: `/root/legacy_bots/.env`
- `GROQ_API_KEY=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`
- Usado en: `analista_ia.py` (llama-3.3-70b), `auditor_ia.py` (llama-3.1-8b-instant), Matched_Betting

### Hermes Orquestador (DeepSeek)
- Archivo: `/root/.hermes/.env`
- `DEEPSEEK_API_KEY=sk-24d1396ee7644f70a8983479ffe22b0d`
- Config: `/root/.hermes/config.yaml` → `model: deepseek-chat`
- Verificar: `hermes config show | grep Model`

### APIs eliminadas del proyecto
- ~~Google AI (Gemini)~~ → reemplazado por Groq llama-3.3-70b
- ~~Discord webhooks~~ → reemplazado por log estructurado en consola
- ~~Telegram~~ → eliminado completamente

## Cómo iniciar el dashboard
```bash
cd /root/flifli/dashboard && bash run.sh
# Dashboard accesible en http://localhost:8765
```

## Cómo ejecutar el pipeline manual
```bash
bash /root/flifli/hermes-pipeline.sh
```

## Lógica central del dashboard

### Flujo de una consulta:
1. Usuario escribe prompt en ChatGPT-like UI
2. `POST /api/consultar` → `nlp_parser.analizar_prompt()` extrae deporte + equipos
3. `odds_analyzer.buscar_partidos()` consulta TheOddsAPI por liga
4. Si API falla/sin datos → modo DEMO con datos simulados
5. `odds_analyzer.analizar_partido()` calcula no-vig probabilities
6. `surebet.detectar_surebets()` detecta arbitraje (margen < 1.0)
7. `surebet.calcular_valor_esperado()` detecta EV+ > 2%
8. Resultado guardado en SQLite, devuelto como JSON

### Fórmulas matemáticas:
- **No-Vig**: `prob_real_i = (1/cuota_i) / sum(1/cuota_j)` → quita el margen de la casa
- **EV%**: `ev = (cuota * prob_real / 100 - 1) * 100`
- **Kelly Fraccional**: `stake = (ev/100) / (cuota - 1) * bankroll * 0.25`
- **Margen de arbitraje**: `margen = sum(1 / mejor_cuota_por_resultado)` → surebet si < 1.0

## Bugs corregidos en Sesión 2026-05-22
1. `odds_analyzer.py`: `get_api_key()` no estaba definida → NameError crítico
2. `db_manager.py`: Ruta DB era `/root/dashboard/...` (no existía) → `/root/flifli/dashboard/...`
3. `surebet.py`: Detección pairwise O(n²) → reemplazada por mejor global O(n)
4. `index.html`: Variable `r` en JS se hacía shadow en loop interno → renombrada a `item`/`probItems`
5. `odds_analyzer.py`: Imports no usados eliminados (`sqlite3`, `random`, `timedelta`)
6. `index.html`: Ícono ⚽ fijo para todos los deportes → dinámico por deporte

## Lo que falta para 100% operativo
- [ ] Cron job: `crontab -e` → `0 */2 * * * /root/flifli/hermes-pipeline.sh`
- [ ] Playwright + Chromium para scout-ia (requiere instalación)
- [ ] Login/auth básico si el dashboard se expone a internet
- [ ] Integración completa legacy_bots con el pipeline (ya funciona parcialmente)
- [x] ~~Hermes LLM~~ — configurado con DeepSeek Chat
- [x] ~~Discord/Telegram~~ — eliminados, se usa log estructurado
- [x] ~~Google AI (Gemini)~~ — reemplazado por Groq llama-3.3-70b

## Dependencias Python del dashboard
```
fastapi==0.115.0
uvicorn[standard]==0.30.0
requests==2.32.0
python-dotenv==1.0.1
jinja2==3.1.4
```
Instalar: `pip install -r /root/flifli/dashboard/requirements.txt`

## Notas técnicas importantes
- El dashboard corre en modo DEMO automáticamente si TheOddsAPI no devuelve datos (ligas sin partidos activos, quota de API agotada, etc.)
- La DB SQLite es `/root/flifli/dashboard/data/dashboard.db` — NO en `/root/dashboard/`
- `get_api_key()` en `odds_analyzer.py` rota entre las 4 keys en round-robin
- El Kelly stake usa factor 0.25 (Kelly Fraccional al 25%) como protección de bankroll
- Surebet detection: el margen < 1.0 = ganancia garantizada; < 0.99 = label "Surebet"; 0.99-1.0 = "Margen Bajo"

## Instrucciones para sesiones futuras
1. Leer este archivo primero
2. Leer `/root/flifli/.hermes/session_log/` para ver qué se hizo en sesiones anteriores
3. El README.md tiene el estado actualizado de qué falta
4. Antes de tocar el pipeline, verificar que los scripts en `/root/legacy_bots/Surebet/` funcionan
5. Para probar el dashboard: `cd /root/flifli/dashboard && bash run.sh` y usar `curl http://localhost:8765/api/health`

<!-- SPECKIT START -->
For additional context about technologies to be used, project structure,
shell commands, and other important information, read the current plan
<!-- SPECKIT END -->
