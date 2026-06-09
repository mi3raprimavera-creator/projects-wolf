import math


def _poisson(lam, k):
    if lam <= 0 or k < 0:
        return 0.0
    return (lam ** k) * math.exp(-lam) / math.factorial(k)


def _prob_over(lam, threshold=2.5):
    cutoff = int(threshold)
    return 1.0 - sum(_poisson(lam, k) for k in range(cutoff + 1))


def _solve_lambda(over_prob, threshold=2.5):
    over_prob = min(0.92, max(0.08, over_prob))
    lo, hi = 0.01, 20.0
    for _ in range(60):
        mid = (lo + hi) / 2.0
        if _prob_over(mid, threshold) < over_prob:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def calcular_modelo_goles(partido_analizado):
    best_over, best_under = None, None
    for ou_entry in partido_analizado.get("over_under", []):
        for m in ou_entry.get("mercados", []):
            if m.get("punto") == 2.5:
                cuota = m.get("cuota", 0)
                if cuota > 1:
                    if m.get("nombre") == "Over":
                        if best_over is None or cuota > best_over:
                            best_over = cuota
                    elif m.get("nombre") == "Under":
                        if best_under is None or cuota > best_under:
                            best_under = cuota

    if best_over and best_under:
        inv_o, inv_u = 1.0 / best_over, 1.0 / best_under
        prob_over = inv_o / (inv_o + inv_u)
    elif best_over:
        prob_over = 1.0 / best_over
    else:
        prob_over = 0.52

    prob_over = min(0.92, max(0.08, prob_over))
    lambda_total = _solve_lambda(prob_over)

    probs = partido_analizado.get("probabilidades_no_vig", {})
    prob_local = probs.get("local") or 37.0
    prob_visit = probs.get("visitante") or 30.0
    total_p = prob_local + prob_visit if (prob_local + prob_visit) > 0 else 67.0

    share_raw = prob_local / total_p
    share_local = 0.7 * share_raw + 0.3 * 0.55
    share_local = min(0.72, max(0.38, share_local))

    lambda_local = round(lambda_total * share_local, 2)
    lambda_visit = round(lambda_total * (1 - share_local), 2)

    return {
        "lambda_total": round(lambda_total, 2),
        "lambda_local": lambda_local,
        "lambda_visitante": lambda_visit,
        "prob_over_2_5": round(prob_over * 100, 1),
        "prob_under_2_5": round((1 - prob_over) * 100, 1),
    }


def generar_distribucion_goles(lambda_local, lambda_visitante, max_g=5):
    local_dist = {k: round(_poisson(lambda_local, k) * 100, 2) for k in range(max_g + 1)}
    visit_dist = {k: round(_poisson(lambda_visitante, k) * 100, 2) for k in range(max_g + 1)}

    matrix = {}
    for i in range(max_g + 1):
        for j in range(max_g + 1):
            matrix[f"{i}-{j}"] = round(_poisson(lambda_local, i) * _poisson(lambda_visitante, j) * 100, 2)

    top_scores = sorted(matrix.items(), key=lambda x: x[1], reverse=True)[:6]

    prob_local_gana = round(sum(v for k, v in matrix.items()
                                if int(k.split("-")[0]) > int(k.split("-")[1])), 1)
    prob_empate_gol = round(sum(v for k, v in matrix.items()
                                if k.split("-")[0] == k.split("-")[1]), 1)
    prob_visit_gana = round(sum(v for k, v in matrix.items()
                                if int(k.split("-")[0]) < int(k.split("-")[1])), 1)

    return {
        "local_dist": local_dist,
        "visitante_dist": visit_dist,
        "matrix": matrix,
        "top_resultados": [{"marcador": k, "prob": v} for k, v in top_scores],
        "prob_local_gana_gol": prob_local_gana,
        "prob_empate_gol": prob_empate_gol,
        "prob_visita_gana_gol": prob_visit_gana,
        "resultado_mas_probable": top_scores[0][0] if top_scores else "1-1",
    }
