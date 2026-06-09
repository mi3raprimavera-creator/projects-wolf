#!/bin/bash
cd /root/dashboard
source /root/.hermes/skills 2>/dev/null || true
exec python3 main.py
