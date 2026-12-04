"""Deixa a cobrinha mais lenta: multiplica todas as duracoes (em ms) do SVG gerado pelo Platane/snk.
Uso: python scripts/slow_snake.py arquivo.svg [fator]   (fator padrao 2.5)
"""
import re
import sys

path = sys.argv[1]
factor = float(sys.argv[2]) if len(sys.argv) > 2 else 2.5
svg = open(path, encoding="utf-8").read()
svg = re.sub(r"(\d+(?:\.\d+)?)ms", lambda m: f"{round(float(m.group(1)) * factor)}ms", svg)
open(path, "w", encoding="utf-8").write(svg)
print(f"{path}: duracoes x{factor}")
