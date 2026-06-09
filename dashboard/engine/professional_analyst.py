import os


def _signal(ev_pct, prob_fav):
    if ev_pct >= 5 and prob_fav >= 55:
        return "APOSTAR", "🟢"
    if ev_pct >= 2 or prob_fav >= 62:
        return "CONSIDERAR", "🟡"
    return "EVITAR", "🔴"


def _es_soccer(partido: dict) -> bool:
    dep = partido.get("deporte", "")
    return "soccer" in dep or "football" in dep


def generar_analisis_profesional(partido, modelo_goles, value_bets, surebets):
    ai = _try_claude(partido, modelo_goles, value_bets, surebets)
    if ai:
        return ai
    return _analisis_reglas(partido, modelo_goles, value_bets, surebets)


def _try_claude(partido, modelo_goles, value_bets, surebets):
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        local = partido["equipo_local"]
        visitante = partido["equipo_visitante"]
        probs = partido["probabilidades_no_vig"]
        mg = modelo_goles
        vb_str = (", ".join(f"{v['resultado'].upper()} EV+{v['ev_porcentaje']}%@{v['cuota']}"
                            for v in value_bets) if value_bets else "Ninguno")
        sb_str = f"Sí — retorno {surebets[0]['retorno_porcentaje']}%" if surebets else "No"
        prompt = (
            f"Eres Hermes, analista experto en apuestas deportivas. Analiza con máximo 200 palabras.\n\n"
            f"Partido: {local} vs {visitante} | Liga: {partido.get('liga','?')}\n"
            f"Probs reales (No-Vig): {local} {probs.get('local')}% | Empate {probs.get('empate')}% | {visitante} {probs.get('visitante')}%\n"
            f"Goles esperados (Poisson): {local} {mg.get('lambda_local')} | {visitante} {mg.get('lambda_visitante')} | Total {mg.get('lambda_total')}\n"
            f"Over 2.5: {mg.get('prob_over_2_5')}% | Under 2.5: {mg.get('prob_under_2_5')}%\n"
            f"Value Bets: {vb_str} | Surebet: {sb_str}\n"
            f"Casas consultadas: {len(partido.get('casas', []))}\n\n"
            f"Responde con 4 párrafos cortos: "
            f"1) Favorito y consenso de mercado, "
            f"2) Expectativa de goles y marcador más probable, "
            f"3) Oportunidades de valor detectadas, "
            f"4) RECOMENDACIÓN FINAL con señal explícita APOSTAR/CONSIDERAR/EVITAR y por qué."
        )
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=450,
            messages=[{"role": "user", "content": prompt}]
        )
        texto = response.content[0].text
        probs_dict = partido.get("probabilidades_no_vig", {})
        prob_fav = max((probs_dict.get("local") or 0), (probs_dict.get("visitante") or 0))
        best_ev = max((v.get("ev_porcentaje", 0) for v in value_bets), default=0)
        signal, signal_icon = _signal(best_ev, prob_fav)
        if "APOSTAR" in texto.upper():
            signal, signal_icon = "APOSTAR", "🟢"
        elif "EVITAR" in texto.upper():
            signal, signal_icon = "EVITAR", "🔴"
        elif "CONSIDERAR" in texto.upper():
            signal, signal_icon = "CONSIDERAR", "🟡"
        return {
            "texto": texto, "fuente": "claude-ai",
            "signal": signal, "signal_icon": signal_icon,
            "mejor_apuesta": max(value_bets, key=lambda x: x.get("ev_porcentaje", 0)) if value_bets else None,
            "tiene_surebet": bool(surebets),
        }
    except Exception:
        return None


def _analisis_reglas(partido, modelo_goles, value_bets, surebets):
    soccer = _es_soccer(partido)
    local = partido["equipo_local"]
    visitante = partido["equipo_visitante"]
    probs = partido["probabilidades_no_vig"]
    mejores = partido["mejor_cuota"]
    num_casas = len(partido.get("casas", []))

    prob_local = probs.get("local") or 0
    prob_empate = probs.get("empate") or 0
    prob_visit = probs.get("visitante") or 0

    if prob_local > prob_visit + 5:
        favorito, prob_fav = local, prob_local
        cuota_fav = ((mejores.get("local") or {}).get("valor") 
                      if isinstance(mejores.get("local"), dict) 
                      else mejores.get("local"))
    elif prob_visit > prob_local + 5:
        favorito, prob_fav = visitante, prob_visit
        cuota_fav = ((mejores.get("visitante") or {}).get("valor")
                      if isinstance(mejores.get("visitante"), dict)
                      else mejores.get("visitante"))
    else:
        favorito, prob_fav, cuota_fav = None, max(prob_local, prob_visit), None

    best_vb = (max(value_bets, key=lambda x: x.get("ev_porcentaje", 0))
               if value_bets else None)
    best_ev = best_vb.get("ev_porcentaje", 0) if best_vb else 0
    signal, signal_icon = _signal(best_ev, prob_fav)

    parts = []

    if favorito:
        fuerza = "dominante" if prob_fav > 60 else "moderado"
        empate_txt = (f" Empate cotiza {prob_empate:.1f}% — el mercado lo descarta parcialmente."
                      if soccer and prob_empate else "")
        parts.append(
            f"**Favorito de mercado: {favorito}** con {prob_fav:.1f}% de probabilidad real (sin margen). "
            f"Consenso {fuerza} en {num_casas} casas de apuestas. "
            f"Cuota óptima disponible: {cuota_fav}.{empate_txt}"
        )
    else:
        if soccer:
            parts.append(
                f"**Partido equilibrado**: {local} {prob_local:.1f}% vs {visitante} {prob_visit:.1f}%. "
                f"El mercado ({num_casas} casas) no favorece claramente a ningún equipo. "
                f"Empate con peso importante ({prob_empate:.1f}%) — típico de rivales emparejados."
            )
        else:
            parts.append(
                f"**Duelo parejo**: {local} {prob_local:.1f}% vs {visitante} {prob_visit:.1f}%. "
                f"Mercado ({num_casas} casas) sin favorito claro — diferencia mínima entre rivales."
            )

    # Modelo de goles solo para fútbol
    if soccer and modelo_goles:
        lam_t = modelo_goles.get("lambda_total", 2.2)
        lam_l = modelo_goles.get("lambda_local", 1.2)
        lam_v = modelo_goles.get("lambda_visitante", 1.0)
        prob_over = modelo_goles.get("prob_over_2_5", 52)
        if lam_t > 2.8:
            tipo = "alto voltaje ofensivo — Over recomendable"
        elif lam_t < 1.8:
            tipo = "duelo cerrado y defensivo — Under favorecido"
        else:
            tipo = "producción de goles equilibrada"
        parts.append(
            f"**Modelo Poisson:** {lam_t:.1f} goles esperados totales ({tipo}). "
            f"{local} proyecta {lam_l:.1f} goles, {visitante} {lam_v:.1f} goles. "
            f"Over 2.5 al {prob_over:.1f}% de probabilidad. "
            f"Mercados de totales {'favorecen Over' if prob_over > 55 else 'favorecen Under' if prob_over < 45 else 'neutros'}."
        )

    if surebets:
        sb = surebets[0]
        parts.append(
            f"**💎 SUREBET DETECTADO:** Retorno garantizado {sb['retorno_porcentaje']}% "
            f"distribuido entre {', '.join(sb['casas_usadas'])}. "
            f"$10.000 invertidos → ${sb['retorno_estimado']:,.0f} garantizados sin riesgo."
        )
    elif best_vb:
        parts.append(
            f"**Value Bet:** {best_vb['resultado'].upper()} @ {best_vb['cuota']} con EV +{best_vb['ev_porcentaje']}%. "
            f"La prob. real ({best_vb['probabilidad_real']}%) supera la implícita en cuota. "
            f"Stake Kelly 25%: ${best_vb.get('stake_kelly', 0):,.0f} sobre bankroll de $100k."
        )
    else:
        parts.append(
            "**Análisis de valor:** Sin value bet evidente en mercados 1X2. "
            "El mercado está eficientemente priceado. "
            "Explorar hándicap asiático o mercados de goles puede revelar oportunidades."
        )

    if signal == "APOSTAR" and best_vb:
        parts.append(
            f"**{signal_icon} RECOMENDACIÓN: APOSTAR** — Valor estadístico real en "
            f"{best_vb['resultado'].upper()} @ {best_vb['cuota']} con EV +{best_vb['ev_porcentaje']}%. "
            f"Stake máximo sugerido: {min(5.0, best_ev / 2):.1f}% del bankroll."
        )
    elif signal == "CONSIDERAR":
        ref = f"{favorito}" if favorito else "mercados alternativos"
        parts.append(
            f"**{signal_icon} RECOMENDACIÓN: CONSIDERAR** — Hay indicios de ventaja pero no son decisivos. "
            f"Si apostas, hazlo en {ref} con stake conservador (1-2% bankroll). "
            f"Monitorea movimiento de cuotas antes del partido."
        )
    else:
        parts.append(
            f"**🔴 RECOMENDACIÓN: EVITAR** — Sin ventaja estadística clara en los mercados disponibles. "
            "Las cuotas reflejan correctamente las probabilidades. Riesgo supera beneficio. "
            "Busca un partido con mejor relación valor/riesgo."
        )

    return {
        "texto": "\n\n".join(parts),
        "fuente": "reglas",
        "signal": signal,
        "signal_icon": signal_icon,
        "mejor_apuesta": best_vb,
        "tiene_surebet": bool(surebets),
    }
