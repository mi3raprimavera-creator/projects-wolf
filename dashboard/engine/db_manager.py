import sqlite3
import json
from datetime import datetime

DB_PATH = "/home/administrator/projects/flifli/dashboard/data/dashboard.db"


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with _conn() as c:
        c.executescript("""
            CREATE TABLE IF NOT EXISTS consultas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                prompt TEXT NOT NULL,
                deporte TEXT,
                equipos TEXT,
                respuesta_json TEXT,
                fuente_datos TEXT
            );

            CREATE TABLE IF NOT EXISTS partidos_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_api TEXT UNIQUE,
                deporte TEXT,
                equipo_local TEXT,
                equipo_visitante TEXT,
                cuotas_json TEXT,
                timestamp_consulta TEXT
            );

            CREATE TABLE IF NOT EXISTS predicciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                partido_id TEXT UNIQUE,
                deporte TEXT,
                liga TEXT,
                equipo_local TEXT NOT NULL,
                equipo_visitante TEXT NOT NULL,
                fecha_partido TEXT,
                cuotas_json TEXT,
                prob_local REAL,
                prob_empate REAL,
                prob_visitante REAL,
                prediccion TEXT,
                confianza REAL,
                goles_esperados_local REAL,
                goles_esperados_visitante REAL,
                analisis_json TEXT,
                resultado_real TEXT,
                goles_real_local INTEGER,
                goles_real_visitante INTEGER,
                acertada INTEGER,
                timestamp_prediccion TEXT NOT NULL,
                timestamp_resultado TEXT
            );

            CREATE TABLE IF NOT EXISTS accuracy_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TEXT NOT NULL,
                deporte TEXT NOT NULL,
                total INTEGER DEFAULT 0,
                aciertos INTEGER DEFAULT 0,
                fallidos INTEGER DEFAULT 0,
                UNIQUE(fecha, deporte)
            );

            CREATE TABLE IF NOT EXISTS team_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                equipo TEXT NOT NULL,
                deporte TEXT,
                rival TEXT,
                fecha TEXT,
                goles_favor INTEGER,
                goles_contra INTEGER,
                resultado TEXT,
                partido_id TEXT
            );
        """)


# ── Consultas (historial de chat) ────────────────────────────────────────────

def guardar_consulta(prompt, deporte, equipos, respuesta, fuente="API TheOdds"):
    with _conn() as c:
        c.execute(
            "INSERT INTO consultas (timestamp, prompt, deporte, equipos, respuesta_json, fuente_datos) VALUES (?,?,?,?,?,?)",
            (datetime.now().isoformat(), prompt, deporte, json.dumps(equipos),
             json.dumps(respuesta), fuente),
        )


def obtener_historial(limite=30):
    with _conn() as c:
        rows = c.execute(
            "SELECT id, timestamp, prompt, deporte, equipos FROM consultas ORDER BY id DESC LIMIT ?",
            (limite,)
        ).fetchall()
    return [{"id": r["id"], "timestamp": r["timestamp"], "prompt": r["prompt"],
             "deporte": r["deporte"],
             "equipos": json.loads(r["equipos"]) if r["equipos"] else []} for r in rows]


def obtener_consulta_por_id(consulta_id):
    with _conn() as c:
        row = c.execute("SELECT * FROM consultas WHERE id=?", (consulta_id,)).fetchone()
    if not row:
        return None
    return {
        "id": row["id"], "timestamp": row["timestamp"], "prompt": row["prompt"],
        "deporte": row["deporte"],
        "equipos": json.loads(row["equipos"]) if row["equipos"] else [],
        "respuesta": json.loads(row["respuesta_json"]) if row["respuesta_json"] else {},
        "fuente": row["fuente_datos"],
    }


# ── Predicciones del sistema ──────────────────────────────────────────────────

def guardar_prediccion(partido_id, deporte, liga, equipo_local, equipo_visitante,
                       fecha_partido, cuotas, prob_local, prob_empate, prob_visitante,
                       prediccion, confianza, goles_local, goles_visitante, analisis):
    with _conn() as c:
        c.execute("""
            INSERT OR IGNORE INTO predicciones
            (partido_id, deporte, liga, equipo_local, equipo_visitante, fecha_partido,
             cuotas_json, prob_local, prob_empate, prob_visitante, prediccion, confianza,
             goles_esperados_local, goles_esperados_visitante, analisis_json,
             timestamp_prediccion)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            partido_id, deporte, liga, equipo_local, equipo_visitante, fecha_partido,
            json.dumps(cuotas), prob_local, prob_empate, prob_visitante,
            prediccion, confianza, goles_local, goles_visitante,
            json.dumps(analisis) if isinstance(analisis, dict) else str(analisis),
            datetime.now().isoformat(),
        ))


def obtener_predicciones_pendientes():
    with _conn() as c:
        rows = c.execute("""
            SELECT id, partido_id, prediccion, equipo_local, equipo_visitante,
                   fecha_partido, deporte
            FROM predicciones WHERE acertada IS NULL
            ORDER BY timestamp_prediccion DESC LIMIT 200
        """).fetchall()
    return [dict(r) for r in rows]


def actualizar_resultado_prediccion(pred_id, resultado_real, goles_local, goles_visitante, acertada):
    now = datetime.now().isoformat()
    with _conn() as c:
        c.execute("""
            UPDATE predicciones
            SET resultado_real=?, goles_real_local=?, goles_real_visitante=?,
                acertada=?, timestamp_resultado=?
            WHERE id=?
        """, (resultado_real, goles_local, goles_visitante, acertada, now, pred_id))

        row = c.execute("SELECT deporte FROM predicciones WHERE id=?", (pred_id,)).fetchone()
        if row:
            dep = row["deporte"] or "soccer"
            fecha = now[:10]
            c.execute("""
                INSERT INTO accuracy_stats (fecha, deporte, total, aciertos, fallidos)
                VALUES (?,?,1,?,?)
                ON CONFLICT(fecha, deporte) DO UPDATE SET
                    total=total+1, aciertos=aciertos+?, fallidos=fallidos+?
            """, (fecha, dep, acertada, 1 - acertada, acertada, 1 - acertada))

        # Store team results for form tracking
        pred = c.execute(
            "SELECT equipo_local, equipo_visitante FROM predicciones WHERE id=?", (pred_id,)
        ).fetchone()
        if pred and goles_local is not None:
            local, visit = pred["equipo_local"], pred["equipo_visitante"]
            r_local = "W" if goles_local > goles_visitante else "L" if goles_local < goles_visitante else "D"
            r_visit = "W" if goles_visitante > goles_local else "L" if goles_visitante < goles_local else "D"
            c.execute("""
                INSERT INTO team_results (equipo, rival, fecha, goles_favor, goles_contra, resultado, partido_id)
                VALUES (?,?,?,?,?,?,?),(?,?,?,?,?,?,?)
            """, (local, visit, now[:10], goles_local, goles_visitante, r_local, pred_id,
                  visit, local, now[:10], goles_visitante, goles_local, r_visit, pred_id))


def obtener_forma_equipo(equipo, limite=5):
    with _conn() as c:
        rows = c.execute("""
            SELECT fecha, rival, goles_favor, goles_contra, resultado
            FROM team_results WHERE equipo=?
            ORDER BY fecha DESC LIMIT ?
        """, (equipo, limite)).fetchall()
    return [dict(r) for r in rows]


def obtener_stats_globales():
    with _conn() as c:
        g = c.execute("""
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN acertada=1 THEN 1 ELSE 0 END) as aciertos,
                SUM(CASE WHEN acertada=0 THEN 1 ELSE 0 END) as fallidos,
                SUM(CASE WHEN acertada IS NULL THEN 1 ELSE 0 END) as pendientes
            FROM predicciones
        """).fetchone()

        por_dep = c.execute("""
            SELECT deporte,
                COUNT(*) as total,
                SUM(CASE WHEN acertada=1 THEN 1 ELSE 0 END) as aciertos
            FROM predicciones WHERE acertada IS NOT NULL
            GROUP BY deporte
        """).fetchall()

        tendencia = c.execute("""
            SELECT fecha, SUM(total) as t, SUM(aciertos) as a
            FROM accuracy_stats GROUP BY fecha ORDER BY fecha DESC LIMIT 30
        """).fetchall()

    total = g["total"] or 0
    aciertos = g["aciertos"] or 0
    fallidos = g["fallidos"] or 0
    pendientes = g["pendientes"] or 0
    pct = round(aciertos / (aciertos + fallidos) * 100, 1) if (aciertos + fallidos) > 0 else 0

    return {
        "total": total,
        "aciertos": aciertos,
        "fallidos": fallidos,
        "pendientes": pendientes,
        "porcentaje_global": pct,
        "por_deporte": [
            {"deporte": r["deporte"], "total": r["total"], "aciertos": r["aciertos"],
             "porcentaje": round(r["aciertos"] / r["total"] * 100, 1) if r["total"] else 0}
            for r in por_dep
        ],
        "tendencia": [
            {"fecha": r["fecha"], "total": r["t"], "aciertos": r["a"],
             "pct": round(r["a"] / r["t"] * 100, 1) if r["t"] else 0}
            for r in tendencia
        ],
    }


def obtener_predicciones_recientes(limite=30):
    with _conn() as c:
        rows = c.execute("""
            SELECT id, equipo_local, equipo_visitante, deporte, liga, fecha_partido,
                   prediccion, confianza, resultado_real, acertada, timestamp_prediccion,
                   prob_local, prob_empate, prob_visitante,
                   goles_esperados_local, goles_esperados_visitante,
                   goles_real_local, goles_real_visitante
            FROM predicciones ORDER BY timestamp_prediccion DESC LIMIT ?
        """, (limite,)).fetchall()
    return [dict(r) for r in rows]
