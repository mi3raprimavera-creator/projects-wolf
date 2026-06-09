def detectar_surebets(partido_analizado):
    if not partido_analizado:
        return []

    casas = partido_analizado.get("casas", [])
    if not casas:
        return []

    # Global best odds per outcome across ALL bookmakers (O(n) instead of O(n²))
    mejor = {
        "local": {"valor": 0.0, "casa": ""},
        "empate": {"valor": 0.0, "casa": ""},
        "visitante": {"valor": 0.0, "casa": ""},
    }
    for casa in casas:
        for key in ("local", "empate", "visitante"):
            val = casa.get(key) or 0.0
            if val > mejor[key]["valor"]:
                mejor[key] = {"valor": val, "casa": casa["nombre"]}

    activas = [(k, v) for k, v in mejor.items() if v["valor"] > 0]
    if len(activas) < 2:
        return []

    margen = sum(1.0 / v["valor"] for _, v in activas)
    if margen >= 1.0:
        return []

    retorno = round((1.0 / margen - 1) * 100, 2)
    inversion = 10000
    casas_usadas = list(dict.fromkeys(v["casa"] for _, v in activas))
    stakes = [round(inversion / v["valor"] / margen, 2) for _, v in activas]

    return [{
        "tipo": "Surebet" if margen < 0.99 else "Margen Bajo",
        "margen": round(margen, 4),
        "retorno_porcentaje": retorno,
        "retorno_estimado": round(inversion * retorno / 100, 2),
        "casas_usadas": casas_usadas,
        "cuotas": {k: v["valor"] for k, v in mejor.items() if v["valor"] > 0},
        "stakes_sugeridos": stakes,
        "inversion_total": inversion,
    }]


def calcular_valor_esperado(partido_analizado, bankroll=100000):
    if not partido_analizado:
        return []

    ops = []
    probs = partido_analizado.get("probabilidades_no_vig", {})
    mejores = partido_analizado.get("mejor_cuota", {})

    for resultado in ("local", "empate", "visitante"):
        prob = probs.get(resultado)
        mejor = mejores.get(resultado)
        cuota = mejor.get("valor") if isinstance(mejor, dict) else mejor
        if not prob or not cuota or cuota <= 1:
            continue
        ev = round((cuota * prob / 100 - 1) * 100, 2)
        if ev > 2:
            stake_kelly = round((cuota * prob / 100 - 1) / (cuota - 1) * bankroll * 0.25, 2)
            ops.append({
                "resultado": resultado,
                "cuota": cuota,
                "probabilidad_real": prob,
                "ev_porcentaje": ev,
                "stake_kelly": max(0, stake_kelly),
                "ganancia_esperada": round(stake_kelly * ev / 100, 2),
            })

    return ops
