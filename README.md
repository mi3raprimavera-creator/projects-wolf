# ⚡ FLIFLI — Sistema Multi-Agente de Inversión Deportiva

> Orquestado por Hermes Agent (NousResearch) + OpenCode

---

## 📋 Plan Inicial

### Objetivo
Construir un sistema profesional multi-agente que integre 4 bots de apuestas deportivas pre-existentes (Surebet, Value_Bet, Matched_Betting, bott-net) bajo un solo orquestador inteligente.

### Arquitectura Propuesta

```
┌─────────────────────────────────────────────────┐
│               HERMES (Orquestador)               │
│  Recibe requests, delega a agentes, consolida   │
├─────────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌────────────────┐   │
│  │ data-feed│ │ value-bet│ │   surebet      │   │
│  │ (ingesta)│ │  (EV+ )  │ │  (arbitraje)   │   │
│  ├──────────┤ ├──────────┤ ├────────────────┤   │
│  │matched-bet││risk-mgr  │ │   scout-ia     │   │
│  │(bonos)   │ │(bankroll)│ │ (scraping+Gemini)│  │
│  ├──────────┤ └──────────┘ └────────────────┤   │
│  │report-eng│                                 │   │
│  │(alertas) │                                 │   │
│  └──────────┘                                 │   │
└─────────────────────────────────────────────────┘
```

### Componentes Clave
- **Hermes Agent** v0.14.0 — Orquestador principal (NousResearch)
- **OpenCode** v1.14.31 — CLI para interacción con agentes
- **8 Skills personalizadas** — Una por cada agente especializado
- **Pipeline automático** — Ciclo de 2 horas vía cron
- **Dashboard web** — Interfaz tipo ChatGPT para consultas

---

## ✅ Lo que se hizo

### 1. Instalación y Configuración Base
- Instalado Hermes Agent v0.14.0 desde PyPI
- Configurado SOUL.md con personalidad del sistema
- Creado estructura de datos en `/root/flifli/.hermes/`

### 2. Skills de Agentes (8 creadas)
| # | Skill | Archivo | Propósito |
|---|-------|---------|-----------|
| 1 | `orchestrator` | `orchestrator.skill.md` | Coordina el pipeline completo |
| 2 | `data-feed` | `data-feed.skill.md` | Ingesta de cuotas (TheOddsAPI) |
| 3 | `value-bet` | `value-bet.skill.md` | Cálculo de EV+ (no-vig) |
| 4 | `surebet` | `surebet.skill.md` | Detección de arbitraje |
| 5 | `matched-bet` | `matched-bet.skill.md` | Lavado de bonos |
| 6 | `risk-manager` | `risk-manager.skill.md` | Gestión de bankroll (Kelly) |
| 7 | `scout-ia` | `scout-ia.skill.md` | Scraping + análisis Gemini |
| 8 | `report-engine` | `report-engine.skill.md` | Alertas Discord/Telegram |

### 3. Dashboard Web (FastAPI + HTML/CSS/JS)
- Interfaz tipo ChatGPT para consultar partidos
- NLP parser que extrae equipos y deporte del prompt
- Consulta en vivo a TheOddsAPI
- Cálculo de probabilidades reales (sin margen)
- Detección de surebets entre casas
- Value bets con stake Kelly sugerido
- Over/Under de goles/puntos
- Historial de consultas en SQLite
- Modo demo con datos simulados

### 4. Pipeline Automatizado
- Script `hermes-pipeline.sh` con ciclo completo de 2h
- 3 fases: Ingesta → Análisis → Resolución/Reporte
- Manejo de errores con continuidad parcial

### 5. Reorganización del Proyecto
- Todo el proyecto nuevo → `/root/flifli/`
- Bots originales → `/root/legacy_bots/`
- Solo 2 carpetas visibles en `/root/`

---

## 🐛 Bugs corregidos (Sesión 2026-05-22)

| # | Archivo | Bug | Severidad |
|---|---------|-----|-----------|
| 1 | `engine/odds_analyzer.py` | `get_api_key()` llamada pero no definida → NameError en cada query | 🔴 Crítico |
| 2 | `engine/db_manager.py` | Ruta DB apuntaba a `/root/dashboard/` (inexistente) | 🔴 Crítico |
| 3 | `engine/surebet.py` | Detección surebet pairwise O(n²) → reemplazada por global O(n) | 🟡 Lógica |
| 4 | `templates/index.html` | Variable JS `r` hacía shadow en loop interno de probabilidades | 🟡 JS |
| 5 | `engine/odds_analyzer.py` | Imports no usados: `sqlite3`, `random`, `timedelta` | 🟢 Menor |
| 6 | `templates/index.html` | Ícono ⚽ fijo para todos los deportes | 🟢 UX |

---

## ❌ Lo que falta por hacer

### Configuración de Producción
- [ ] **Configurar proveedor LLM** — Ejecutar `hermes model` para elegir modelo (OpenRouter recomendado)
- [x] **API keys configuradas** — TheOddsAPI (4 keys), Discord webhooks, Google AI (Gemini) están en `/root/legacy_bots/Surebet/.env`
- [ ] **Configurar cron** — `crontab -e` y agregar `0 */2 * * * /root/flifli/hermes-pipeline.sh`

### Mejoras del Sistema
- [ ] **Integración real con bots legacy** — Los scripts en `/root/legacy_bots/` están listos pero requieren las API keys configuradas
- [ ] **Scout-IA con Playwright** — Requiere Google AI API key y Chromium instalado
- [ ] **Alertas a Telegram** — Configurar bot token en Value_Bet/.env
- [ ] **Autenticación en Dashboard** — Agregar login básico si se expone a internet

### Features Futuros
- [ ] **Gráficos de rendimiento** — Sharpe Ratio, drawdown, ROI histórico
- [ ] **Notificaciones push** — Alertas en tiempo real cuando se detecte surebet
- [ ] **Soporte multi-idioma** — Actualmente solo español
- [ ] **Exportar reportes PDF** — Reportes descargables
- [ ] **Modo paper trading vs real** — Alternar entre simulación y ejecución real

---

## 🚀 Cómo usar

```bash
# Iniciar dashboard web
cd /root/flifli/dashboard && bash run.sh

# Ejecutar pipeline manualmente
bash /root/flifli/hermes-pipeline.sh

# Usar Hermes como orquestador
hermes  # requiere proveedor LLM configurado
```

## 📁 Estructura Final

```
/root/
├── flifli/                          ← Proyecto nuevo (TODO)
│   ├── .hermes/                     ← Datos de Hermes Agent
│   │   ├── skills/                  ← 8 skills de agentes
│   │   ├── SOUL.md                  ← Personalidad del orquestador
│   │   ├── logs/                    ← Logs del pipeline
│   │   └── config.yaml             ← Configuración
│   ├── dashboard/                   ← App web
│   │   ├── main.py                  ← FastAPI backend
│   │   ├── templates/index.html     ← Frontend ChatGPT-like
│   │   ├── engine/                  ← Motores de análisis
│   │   └── data/                    ← SQLite DB
│   ├── hermes-pipeline.sh           ← Pipeline automático
│   └── README.md                    ← Este archivo
│
└── legacy_bots/                     ← Bots originales
    ├── Surebet/                     ← Bot de value betting
    ├── Value_Bet/                   ← Bot de lavado de bonos
    ├── Matched_Betting/             ← Bot de matched betting
    ├── bott-net/                    ← Bot de arbitraje
    ├── .env                         ← API keys originales
    └── ...                          ← Scripts y configs legacy
```
