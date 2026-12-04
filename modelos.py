"""Elige el proveedor de modelos con variables de entorno.

PROVIDER=bedrock (por defecto)
    Usa tus credenciales de AWS. Opcional: AWS_REGION, MODEL_ID, JUDGE_MODEL_ID.

PROVIDER=gemini   (Google AI Studio)
    GEMINI_API_KEY   tu API key de https://aistudio.google.com
    GEMINI_MODEL     modelo del agente (por defecto gemini-2.5-flash)
    JUDGE_MODEL      modelo del juez (por defecto, el mismo del agente)

PROVIDER=gateway  (LLM gateway compatible con la API de OpenAI: LiteLLM, OpenRouter, Portkey...)
    GATEWAY_BASE_URL  por ejemplo https://mi-gateway.ejemplo.com/v1
    GATEWAY_API_KEY   la key del gateway
    GATEWAY_MODEL     el nombre del modelo tal como lo expone el gateway
    JUDGE_MODEL       modelo del juez (por defecto, el mismo del agente)
"""

import os

PROVIDER = os.environ.get("PROVIDER", "bedrock").lower()


def _requerida(nombre: str) -> str:
    valor = os.environ.get(nombre)
    if not valor:
        raise SystemExit(f"Falta la variable de entorno {nombre} (PROVIDER={PROVIDER}).")
    return valor


def crear_modelo(rol: str = "agente"):
    """Devuelve el modelo para el agente o para el juez.

    Con Bedrock devuelve un id de modelo (o None para usar el de por defecto),
    porque Strands acepta ambos en el parámetro `model`.
    """
    es_juez = rol == "juez"

    if PROVIDER == "bedrock":
        return os.environ.get("JUDGE_MODEL_ID" if es_juez else "MODEL_ID")

    if PROVIDER == "gemini":
        from strands.models.gemini import GeminiModel

        modelo = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
        if es_juez:
            modelo = os.environ.get("JUDGE_MODEL", modelo)
        api_key = os.environ.get("GEMINI_API_KEY") or _requerida("GOOGLE_API_KEY")
        return GeminiModel(client_args={"api_key": api_key}, model_id=modelo)

    if PROVIDER == "gateway":
        from strands.models.openai import OpenAIModel

        modelo = _requerida("GATEWAY_MODEL")
        if es_juez:
            modelo = os.environ.get("JUDGE_MODEL", modelo)
        return OpenAIModel(
            client_args={
                "api_key": _requerida("GATEWAY_API_KEY"),
                "base_url": _requerida("GATEWAY_BASE_URL"),
            },
            model_id=modelo,
        )

    raise SystemExit(f"PROVIDER desconocido: {PROVIDER}. Usá bedrock, gemini o gateway.")
