#!/bin/bash
# ==============================================================================
# HERMES PIPELINE — Sistema Multi-Agente de Inversión Deportiva
# Ejecuta el ciclo completo de 2 horas orquestando todos los agentes.
# ==============================================================================
set -euo pipefail

HERMES="/usr/local/bin/hermes"
LOG_DIR="/root/flifli/.hermes/logs/pipeline"
TIMESTAMP=$(date '+%Y-%m-%d_%H-%M-%S')
LOG_FILE="${LOG_DIR}/pipeline_${TIMESTAMP}.log"
SUMMARY_FILE="${LOG_DIR}/summary_${TIMESTAMP}.json"

mkdir -p "$LOG_DIR"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG_FILE"
}

notify() {
    local level="$1"
    local message="$2"
    log "[${level}] ${message}"
}

# ==============================================================================
# FASE 0: VERIFICACIÓN INICIAL
# ==============================================================================
log "=== HERMES PIPELINE INICIADO ==="
log "Verificando conectividad..."

if [ ! -f "$HERMES" ]; then
    notify "ERROR" "Hermes no encontrado en $HERMES"
    exit 1
fi

# Verificar API keys necesarias
MISSING_KEYS=0
for key in "ODDS_API_KEY_PRIMARY" "GROQ_API_KEY"; do
    if [ -z "${!key:-}" ]; then
        # Intentar cargar desde .env files
        if [ -f "/root/legacy_bots/Surebet/.env" ]; then
            source "/root/legacy_bots/Surebet/.env"
        elif [ -f "/root/legacy_bots/Value_Bet/.env" ]; then
            source "/root/legacy_bots/Value_Bet/.env"
        fi
        if [ -z "${!key:-}" ]; then
            notify "WARN" "$key no configurada"
            MISSING_KEYS=$((MISSING_KEYS + 1))
        fi
    fi
done

notify "OK" "Verificación inicial completada"
echo "{}" > "$SUMMARY_FILE"

# ==============================================================================
# FASE 1: INGESTA DE DATOS
# ==============================================================================
log ""
log "=== FASE 1: INGESTA DE DATOS ==="

if python3 /root/legacy_bots/Surebet/ingesta_api_rotativo.py 2>&1 | tee -a "$LOG_FILE"; then
    notify "OK" "Data-feed: ingesta completada"
else
    notify "ERROR" "Data-feed: falló la ingesta"
    notify "WARN" "Continuando con datos existentes en DB..."
fi

# ==============================================================================
# FASE 2: ANÁLISIS
# ==============================================================================
log ""
log "=== FASE 2: ANÁLISIS ==="

# 2a: Value Betting
if python3 /root/legacy_bots/Surebet/cerebro_avanzado.py 2>&1 | tee -a "$LOG_FILE"; then
    notify "OK" "Value-bet: análisis completado"
else
    notify "WARN" "Value-bet: análisis con errores"
fi

# 2b: Trader virtual (ejecuta apuestas)
if python3 /root/legacy_bots/Surebet/trader_virtual.py 2>&1 | tee -a "$LOG_FILE"; then
    notify "OK" "Risk-manager: ejecución completada"
else
    notify "WARN" "Risk-manager: errores en ejecución"
fi

# ==============================================================================
# FASE 3: RESOLUCIÓN Y REPORTE
# ==============================================================================
log ""
log "=== FASE 3: RESOLUCIÓN Y REPORTE ==="

# Resolver apuestas pendientes
if python3 /root/legacy_bots/Surebet/resolver_realidad.py 2>&1 | tee -a "$LOG_FILE"; then
    notify "OK" "Report-engine: resolución completada"
else
    notify "WARN" "Report-engine: errores en resolución"
fi

# ==============================================================================
# RESUMEN FINAL
# ==============================================================================
log ""
log "=== PIPELINE COMPLETADO ==="
log "Log: $LOG_FILE"
log "Tiempo: $(date '+%Y-%m-%d %H:%M:%S')"

exit 0
