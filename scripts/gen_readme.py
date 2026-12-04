"""Monta README.md a partir de scripts/README.template.md e preenche a tabela do placar com a arena real."""
from pathlib import Path

import arena

ROOT = Path(__file__).resolve().parent.parent
rows = arena.run()[2]
lines = ["| Posição | Modelo | RMSE | MAPE |", "|---:|---|---:|---:|"]
for i, r in enumerate(rows, 1):
    lines.append(f"| {i} | {r["name"]} | {r["rmse"]:.2f} | {r["mape"]:.1f}% |".replace(".", ","))
tpl = (ROOT / "scripts" / "README.template.md").read_text(encoding="utf-8")
(ROOT / "README.md").write_text(tpl.replace("ARENA_TABLE", "\n".join(lines)), encoding="utf-8")
print("README.md ok")
