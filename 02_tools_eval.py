"""Demo 2 (bonus): evaluar el CAMINO del agente, no solo la respuesta.

Un agente con dos herramientas. TracedHandler recoge las trazas (spans) de cada
ejecución y los evaluadores revisan qué herramientas usó.

Uso:
    python -u 02_tools_eval.py
"""

from pathlib import Path

from strands import Agent, tool
from strands_evals import Case, Experiment, TracedHandler, eval_task
from strands_evals.evaluators import ToolCalled, ToolSelectionAccuracyEvaluator

from modelos import crear_modelo

# Datos de demo (en un caso real vendrían de una API o base de datos).
FACTURAS_USD = {"acme": 1250.0, "beta": 480.0}
TIPO_DE_CAMBIO = 505.0  # valor fijo para la demo


@tool
def consultar_factura(cliente: str) -> dict:
    """Devuelve el monto en dólares de la factura de nube de este mes de un cliente."""
    monto = FACTURAS_USD.get(cliente.strip().lower())
    if monto is None:
        return {"error": f"No encontré al cliente {cliente}"}
    return {"cliente": cliente, "monto_usd": monto}


@tool
def convertir_a_colones(monto_usd: float) -> dict:
    """Convierte un monto en dólares a colones costarricenses."""
    return {"monto_crc": round(monto_usd * TIPO_DE_CAMBIO, 2), "tipo_de_cambio": TIPO_DE_CAMBIO}


@eval_task(TracedHandler())
def get_response(case):
    return Agent(
        model=crear_modelo("agente"),
        system_prompt="Sos el asistente de facturación de una empresa de nube. Usá las herramientas.",
        tools=[consultar_factura, convertir_a_colones],
        callback_handler=None,
    )


CASES = [
    Case[str, str](
        name="colones",
        input="¿Cuánto paga Acme este mes, en colones?",
        expected_output="Acme paga ₡631.250 este mes ($1.250).",
        expected_trajectory=["consultar_factura", "convertir_a_colones"],
    ),
    Case[str, str](
        name="dolares",
        input="¿Cuánto paga Beta este mes, en dólares?",
        expected_output="Beta paga $480 este mes.",
        # Aquí convertir a colones sería una herramienta de más.
        expected_trajectory=["consultar_factura"],
    ),
]

evaluators = [
    # Determinista, sin LLM: ¿llamó a la herramienta de facturas?
    ToolCalled("consultar_factura"),
    # LLM juez: ¿cada llamada a herramienta estaba justificada?
    ToolSelectionAccuracyEvaluator(model=crear_modelo("juez")),
]

experiment = Experiment[str, str](cases=CASES, evaluators=evaluators)
report = experiment.run_evaluations(get_response)

Path("reports").mkdir(exist_ok=True)
report.to_file("reports/tools.json")
report.display(include_actual_output=True, include_actual_trajectory=True)
print("\nReporte guardado en reports/tools.json")
