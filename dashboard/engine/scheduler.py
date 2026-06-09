import logging
from datetime import datetime

log = logging.getLogger("hermes.scheduler")
_scheduler = None
_last_run = {"predicciones": None, "resultados": None}


def iniciar_scheduler(app_state):
    global _scheduler
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        from apscheduler.triggers.cron import CronTrigger
    except ImportError:
        log.warning("APScheduler no disponible — scheduler desactivado")
        return None

    if _scheduler and _scheduler.running:
        return _scheduler

    _scheduler = BackgroundScheduler(timezone="America/Santiago")

    _scheduler.add_job(
        lambda: _job_predicciones(app_state),
        CronTrigger(hour=7, minute=0),
        id="predicciones_diarias",
        replace_existing=True,
        misfire_grace_time=3600,
    )
    _scheduler.add_job(
        lambda: _job_resultados(app_state),
        CronTrigger(hour=23, minute=0),
        id="actualizar_resultados",
        replace_existing=True,
        misfire_grace_time=3600,
    )

    _scheduler.start()
    log.info("Scheduler iniciado — predicciones 07:00 | resultados 23:00 (Santiago)")
    return _scheduler


def detener_scheduler():
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)


def ejecutar_predicciones_ahora(app_state):
    return _job_predicciones(app_state)


def ejecutar_resultados_ahora(app_state):
    return _job_resultados(app_state)


def estado_scheduler():
    global _scheduler
    jobs = []
    if _scheduler and _scheduler.running:
        for job in _scheduler.get_jobs():
            next_run = job.next_run_time
            jobs.append({
                "id": job.id,
                "next_run": next_run.isoformat() if next_run else None,
            })
    return {
        "activo": bool(_scheduler and _scheduler.running),
        "jobs": jobs,
        "ultima_prediccion": _last_run["predicciones"],
        "ultimo_resultado": _last_run["resultados"],
    }


def _job_predicciones(app_state):
    global _last_run
    log.info(f"[JOB] Predicciones diarias — {datetime.now().isoformat()}")
    try:
        from engine.odds_analyzer import buscar_partidos, analizar_partido, LIGAS_POR_DEPORTE
        from engine.surebet import detectar_surebets, calcular_valor_esperado
        from engine.goals_model import calcular_modelo_goles
        from engine.professional_analyst import generar_analisis_profesional
        from engine.db_manager import guardar_prediccion

        count = 0
        for deporte in LIGAS_POR_DEPORTE:
            partidos, err = buscar_partidos([], deporte)
            if err or not partidos:
                continue
            for p in partidos[:15]:
                try:
                    analizado = analizar_partido(p)
                    surebets = detectar_surebets(analizado)
                    value_bets = calcular_valor_esperado(analizado)
                    modelo = calcular_modelo_goles(analizado)
                    analisis = generar_analisis_profesional(analizado, modelo, value_bets, surebets)

                    probs = analizado.get("probabilidades_no_vig", {})
                    prediccion = max(["local", "empate", "visitante"],
                                     key=lambda k: probs.get(k) or 0)

                    guardar_prediccion(
                        partido_id=analizado["id"],
                        deporte=deporte,
                        liga=analizado.get("liga"),
                        equipo_local=analizado["equipo_local"],
                        equipo_visitante=analizado["equipo_visitante"],
                        fecha_partido=analizado.get("comienza_en"),
                        cuotas={"probs": probs, "mejor": analizado.get("mejor_cuota")},
                        prob_local=probs.get("local"),
                        prob_empate=probs.get("empate"),
                        prob_visitante=probs.get("visitante"),
                        prediccion=prediccion,
                        confianza=probs.get(prediccion),
                        goles_local=modelo.get("lambda_local"),
                        goles_visitante=modelo.get("lambda_visitante"),
                        analisis=analisis,
                    )
                    count += 1
                except Exception as e:
                    log.debug(f"Error en partido: {e}")

        _last_run["predicciones"] = datetime.now().isoformat()
        msg = f"{count} predicciones guardadas"
        log.info(f"[JOB] {msg}")
        return {"ok": True, "mensaje": msg, "count": count}
    except Exception as e:
        log.error(f"[JOB] Error predicciones: {e}")
        return {"ok": False, "error": str(e)}


def _job_resultados(app_state):
    global _last_run
    log.info(f"[JOB] Actualización de resultados — {datetime.now().isoformat()}")
    try:
        from engine.scores_fetcher import obtener_resultados_recientes
        from engine.db_manager import obtener_predicciones_pendientes, actualizar_resultado_prediccion

        pendientes = obtener_predicciones_pendientes()
        if not pendientes:
            _last_run["resultados"] = datetime.now().isoformat()
            return {"ok": True, "mensaje": "Sin predicciones pendientes", "actualizados": 0}

        resultados = obtener_resultados_recientes(dias=3)
        res_map = {r["id"]: r for r in resultados}

        actualizados = 0
        for pred in pendientes:
            pid = pred.get("partido_id")
            if pid in res_map:
                r = res_map[pid]
                acertada = 1 if r["resultado"] == pred.get("prediccion") else 0
                actualizar_resultado_prediccion(
                    pred_id=pred["id"],
                    resultado_real=r["resultado"],
                    goles_local=r["score_local"],
                    goles_visitante=r["score_visitante"],
                    acertada=acertada,
                )
                actualizados += 1

        _last_run["resultados"] = datetime.now().isoformat()
        msg = f"{actualizados}/{len(pendientes)} resultados actualizados"
        log.info(f"[JOB] {msg}")
        return {"ok": True, "mensaje": msg, "actualizados": actualizados}
    except Exception as e:
        log.error(f"[JOB] Error resultados: {e}")
        return {"ok": False, "error": str(e)}
