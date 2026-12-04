"""Regenera os assets estaticos (hero, model card, arena, arsenal, titulos, matematica) e o README).
Uso: python scripts/build_all.py   (precisa de fonttools, numpy e scikit-learn)
Os cards dinamicos e a cobrinha sao gerados pelo workflow e publicados na branch output.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for s in ("gen_static.py", "gen_math.py", "gen_weather.py", "gen_readme.py"):
    subprocess.run([sys.executable, str(HERE / s)], check=True)
