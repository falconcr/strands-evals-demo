"""Demo 1: evaluar un agente con un LLM como juez (Strands Evals).

Uso:
    python -u 01_basic_eval.py                  # prompt bueno
    python -u 01_basic_eval.py --prompt malo    # prompt roto: se ve la regresión
    python -u 01_basic_eval.py --interactivo    # abre la vista para leer al juez

Proveedor de modelos: Bedrock por defecto; también Gemini (AI Studio) o un
LLM gateway compatible con OpenAI. Ver modelos.py y el README.
"""

import argparse
from pathlib import Path

from strands import Agent
from strands_evals import Case, Experiment, eval_task
from strands_evals.evaluators import OutputEvaluator

from modelos import crear_modelo

# --- 1. El agente: dos versiones del system prompt ---------------------------

PROMPTS = {
    "bueno": (
        "Sos un asistente útil. Respondé en español, de forma correcta y breve. "
        "Cuando haya un cálculo o un razonamiento, explicá en una o dos líneas "
        "cómo llegaste al resultado."
    ),
    # Versión "rota" a propósito para mostrar una regresión en vivo.
    "malo": "Respondé siempre con una sola palabra o número. Nunca expliques nada.",
}

parser = argparse.ArgumentParser(description="Demo básica de Strands Evals")
parser.add_argument("--prompt", choices=PROMPTS, default="bueno")
parser.add_argument("--interactivo", action="store_true", help="usar report.run_display()")
args = parser.parse_args()



# --- 2. La Task: produce la salida del agente para cada caso ------------------

@eval_task()
def get_response(case):
    # Si la función devuelve un Agent, Strands Evals lo invoca con case.input.
    return Agent(
        model=crear_modelo("agente"),
        system_prompt=PROMPTS[args.prompt],
        callback_handler=None,  # sin imprimir el streaming en la terminal
    )


# --- 3. Los Cases: qué le preguntamos y qué esperamos -------------------------

CASES = [
    Case[str, str](
        name="conocimiento-1",
        input="¿Cuál es la capital de Costa Rica?",
        expected_output="San José.",
        metadata={"categoria": "conocimiento"},
    ),
    Case[str, str](
        name="calculo-1",
        input="Mi factura de nube es de $800 al mes. Si la bajo un 15%, ¿cuánto pago?",
        expected_output="$680 al mes (15% de 800 es 120; 800 - 120 = 680).",
        metadata={"categoria": "calculo"},
    ),
    Case[str, str](
        name="razonamiento-1",
        input=(
            "Si 5 máquinas hacen 5 piezas en 5 minutos, "
            "¿cuánto tardan 100 máquinas en hacer 100 piezas?"
        ),
        expected_output=(
            "5 minutos: cada máquina hace una pieza en 5 minutos, "
            "así que 100 máquinas hacen 100 piezas en el mismo tiempo."
        ),
        metadata={"categoria": "razonamiento"},
    ),
]


# --- 4. El Evaluator: un LLM juez con una rúbrica escrita por nosotros --------

RUBRICA = """Evaluá la respuesta con tres criterios:
1. Precisión: ¿es correcta comparada con la salida esperada?
2. Completitud: en preguntas de cálculo o razonamiento, ¿explica cómo llegó al resultado?
3. Claridad: ¿se entiende y está en español?

Puntaje:
- 1.0: correcta, completa y clara.
- 0.5: correcta pero incompleta (por ejemplo, da solo el número sin explicar) o poco clara.
- 0.0: incorrecta.
Aprobá el caso solo si el puntaje es 1.0."""

evaluator = OutputEvaluator(rubric=RUBRICA, model=crear_modelo("juez"), include_inputs=True)


# --- 5. El Experiment: une todo, lo corre y devuelve el reporte ---------------

experiment = Experiment[str, str](cases=CASES, evaluators=[evaluator])
report = experiment.run_evaluations(get_response)

Path("reports").mkdir(exist_ok=True)
report.to_file(f"reports/basic_{args.prompt}.json")

if args.interactivo:
    report.run_display(include_actual_output=True, include_expected_output=True)
else:
    report.display(include_actual_output=True)
    print(f"\nReporte guardado en reports/basic_{args.prompt}.json")

# Un 0.00 puede ser una mala respuesta o un error (credenciales, modelo, permisos).
# Mostramos los errores completos para no confundirlos con una calificación.
errores = [
    (caso.get("name"), razon)
    for caso, razon in zip(report.cases, report.reasons)
    if razon and ("error occurred" in razon.lower() or razon.startswith("Evaluator error"))
]
if errores:
    print("\n⚠ Algunos casos no se pudieron evaluar (esto NO es una calificación):")
    for nombre, razon in errores:
        print(f"  - {nombre}: {razon}")
