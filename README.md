# Demo: Strands Evals

Código de la charla **“Strands Evals: ¿cómo sabés si tu agente realmente funciona?”** — Cloud Station · @gelopfalcon

| Script | Qué muestra | Lámina |
|---|---|---|
| `01_basic_eval.py` | Un agente, 3 casos y un LLM juez con rúbrica | Demo, pasos 1 a 3 |
| `01_basic_eval.py --prompt malo` | El mismo agente con un prompt roto: aparece la regresión | Demo, paso 4 |
| `03_comparar.py` | Compara dos reportes y falla si la nueva versión es peor (gate de CI/CD) | Evals como gate |
| `02_tools_eval.py` | Bonus: evalúa qué herramientas usó el agente, con trazas | No solo qué respondió, sino cómo llegó |

## Requisitos

- Python 3.10 o superior
- Un proveedor de modelos, a elegir con la variable `PROVIDER` (ver `modelos.py`):

| `PROVIDER` | Qué necesitás | Variables |
|---|---|---|
| `bedrock` (por defecto) | Cuenta de AWS con el formulario de uso de Anthropic enviado en Bedrock | `AWS_REGION`, opcional `MODEL_ID` y `JUDGE_MODEL_ID` |
| `gemini` | API key de Google AI Studio | `GEMINI_API_KEY`, opcional `GEMINI_MODEL` y `JUDGE_MODEL` |
| `gateway` | Un LLM gateway compatible con la API de OpenAI (LiteLLM, OpenRouter, Portkey…) | `GATEWAY_BASE_URL`, `GATEWAY_API_KEY`, `GATEWAY_MODEL`, opcional `JUDGE_MODEL` |

Ejemplos:

```bash
# Gemini (AI Studio)
pip install "strands-agents[gemini]"
export PROVIDER=gemini GEMINI_API_KEY=tu-key

# LLM gateway
pip install "strands-agents[openai]"
export PROVIDER=gateway GATEWAY_BASE_URL=https://tu-gateway/v1 GATEWAY_API_KEY=tu-key GATEWAY_MODEL=nombre-del-modelo
```

Con Bedrock: credenciales de AWS configuradas (`aws configure`, variables de entorno o un rol IAM) y el formulario de uso de Anthropic enviado una vez por cuenta (Bedrock → Model catalog → un modelo de Anthropic). Verificalo con `aws bedrock get-use-case-for-model-access --region us-west-2`.

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate          # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Con Bedrock, Strands usa por defecto la región `us-west-2`. Para usar otra:

```bash
export AWS_REGION=us-east-1
```


## Guion de la demo (8–10 min)

```bash
# 1 y 2. Correr la evaluación con el prompt bueno
python -u 01_basic_eval.py

# 3. Leer el razonamiento del juez caso por caso
python -u 01_basic_eval.py --interactivo

# 4. Romperlo a propósito y volver a correr
python -u 01_basic_eval.py --prompt malo

# Cierre: comparar las dos versiones (sale con código 1 si hay regresión)
python 03_comparar.py reports/basic_bueno.json reports/basic_malo.json

# Bonus, si sobra tiempo
python -u 02_tools_eval.py
```

Qué esperar: con `--prompt malo` el agente responde con una sola palabra, así que en los casos de cálculo y razonamiento el juez baja el puntaje por no explicar (la rúbrica pide mostrar el procedimiento). Como el juez es un LLM, los puntajes exactos pueden variar un poco entre corridas.

## Plan B

Corré los tres comandos principales antes de la charla. Los reportes quedan en `reports/` y `03_comparar.py` funciona sin conexión con esos archivos. Sacá también capturas de la terminal por si falla la red o Bedrock.

## En un pipeline de CI/CD

`03_comparar.py` termina con código de salida 1 cuando la nueva versión es peor, así que se puede usar tal cual como paso de un pipeline para bloquear el deploy.

## Más

- Documentación: https://strandsagents.com/docs/user-guide/evals-sdk/quickstart/
- Cloud Station: cloudstation.sh · WhatsApp +506 8339 3375 · @cloudstation.sh
