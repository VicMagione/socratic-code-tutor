""" MVP mínimo de conexão funcionial com a API de IA"""

#!/usr/bin/env python3
"""
Spike: Conexão e teste inicial com a API da LLM
-------------------------------------------------
Objetivo: comprovar viabilidade técnica mínima — carregar uma chave de API
via variável de ambiente, enviar um prompt de teste e imprimir a resposta.

Uso:
    export LLM_PROVIDER=openai        # ou: gemini | groq
    export OPENAI_API_KEY=sk-...      # (ou GEMINI_API_KEY / GROQ_API_KEY)
    python test_api.py "Explique o que é um MVP em uma frase."

Se nenhum prompt for passado como argumento, um prompt padrão é usado.
"""

import os
import sys


DEFAULT_PROMPT = "Diga 'olá, conexão funcionando!' e explique em uma frase o que é um spike técnico."


def get_prompt() -> str:
    if len(sys.argv) > 1:
        return " ".join(sys.argv[1:])
    return DEFAULT_PROMPT

"""
def call_openai(prompt: str) -> str:
    from openai import OpenAI

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise EnvironmentError("Variável de ambiente OPENAI_API_KEY não definida.")

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content
"""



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

"""
def call_groq(prompt: str) -> str:
    from groq import Groq

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError("Variável de ambiente GROQ_API_KEY não definida.")

    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=os.environ.get("GROQ_MODEL", "llama-3.1-8b-instant"),
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content

"""


PROVIDERS = {
    #"openai": call_openai,
    "gemini": call_gemini,
    #"groq": call_groq,
}


def main() -> int:
    provider = os.environ.get("LLM_PROVIDER", "").lower().strip()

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
            f"Rode 'pip install -r requirements.txt'. Detalhe: {e}",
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
