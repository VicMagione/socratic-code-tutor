"""
Spike: Conexão e teste inicial com a API da LLM
-------------------------------------------------
Objetivo: comprovar viabilidade técnica mínima — enviar um prompt de teste
para o provider de LLM e imprimir a resposta.

Uso:
    uv run api-spark "Explique o que é um MVP em uma frase."

    # Provider padrão é o Ollama (stack do projeto). Para testar o Gemini:
    uv sync --extra gemini
    export LLM_PROVIDER=gemini
    export GEMINI_API_KEY=...
    uv run api-spark

Se nenhum prompt for passado como argumento, um prompt padrão é usado.
"""

import os
import sys


DEFAULT_PROMPT = "Diga 'olá, conexão funcionando!' e explique em uma frase o que é um spike técnico."


def get_prompt() -> str:
    if len(sys.argv) > 1:
        return " ".join(sys.argv[1:])
    return DEFAULT_PROMPT


def call_ollama(prompt: str) -> str:
    from ollama import ChatResponse, chat

    response: ChatResponse = chat(
        model=os.environ.get("OLLAMA_MODEL", "gemma3:270m"),
        messages=[{"role": "user", "content": prompt}],
    )
    return response.message.content


def call_gemini(prompt: str) -> str:
    from google import genai

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError("Variável de ambiente GEMINI_API_KEY não definida.")

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=prompt,
    )
    return response.text


PROVIDERS = {
    "ollama": call_ollama,
    "gemini": call_gemini,
}


def main() -> int:
    provider = os.environ.get("LLM_PROVIDER", "ollama").lower().strip()

    if provider not in PROVIDERS:
        print(
            "Erro: defina a variável de ambiente LLM_PROVIDER com um dos valores: "
            f"{', '.join(PROVIDERS.keys())}",
            file=sys.stderr,
        )
        return 1

    prompt = get_prompt()
    print(f"[Spike] Provider selecionado: {provider}")
    print(f"[Spike] Prompt enviado: {prompt}\n")

    try:
        resposta = PROVIDERS[provider](prompt)
    except EnvironmentError as e:
        print(f"Erro de configuração: {e}", file=sys.stderr)
        return 1
    except ImportError as e:
        print(
            f"Erro: dependência não instalada para o provider '{provider}'. "
            f"Rode 'uv sync --extra {provider}'. Detalhe: {e}",
            file=sys.stderr,
        )
        return 1
    except Exception as e:
        print(f"Erro ao chamar a API do provider '{provider}': {e}", file=sys.stderr)
        return 1

    print("=" * 50)
    print("RESPOSTA DA LLM:")
    print("=" * 50)
    print(resposta)
    print("=" * 50)
    print("[Spike] Conexão validada com sucesso.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
