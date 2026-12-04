"""Compara dos reportes guardados: ¿la nueva versión es mejor o peor?

Uso:
    python 03_comparar.py reports/basic_bueno.json reports/basic_malo.json
"""

import sys

from strands_evals import EvaluationReport

if len(sys.argv) != 3:
    sys.exit("Uso: python 03_comparar.py <reporte_antes.json> <reporte_despues.json>")

antes = EvaluationReport.from_file(sys.argv[1])
despues = EvaluationReport.from_file(sys.argv[2])

print(f"{'caso':<20}{'antes':>8}{'después':>10}")
for caso_a, caso_d, s_a, s_d in zip(antes.cases, despues.cases, antes.scores, despues.scores):
    nombre = caso_a.get("name") or "?"
    marca = "  ✗ regresión" if s_d < s_a else ""
    print(f"{nombre:<20}{s_a:>8.2f}{s_d:>10.2f}{marca}")

print(f"\n{'general':<20}{antes.overall_score:>8.2f}{despues.overall_score:>10.2f}")
if despues.overall_score < antes.overall_score:
    print("La nueva versión es peor: en un pipeline, este deploy se bloquearía.")
    sys.exit(1)
print("Sin regresiones.")
