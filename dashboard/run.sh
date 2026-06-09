#!/bin/bash
# Usa .env local del dashboard — key activa con 500 créditos
cd /root/flifli/dashboard
unset ODDS_API_KEY_SECONDARY ODDS_API_KEY_TERTIARY ODDS_API_KEY_QUATERNARY
export ODDS_API_KEY_PRIMARY="7855d68bf03dd0abbb32bc0c9a201839"
exec python3 -u main.py
