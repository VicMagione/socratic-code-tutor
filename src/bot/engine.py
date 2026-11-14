"""
bot/engine.py
-------------
Camada de Core Lógico / Engenharia de Prompt (pacote EAP 1.2).

Este módulo é INDEPENDENTE do Telegram (RNF08 - arquitetura em camadas
desacopladas). A interface (bot/app.py) só chama as funções daqui e não sabe
como a dica é gerada internamente. Isso também ajuda no RNF13 (trocar de
canal no futuro sem reescrever o core).

O system prompt enviado ao modelo é exatamente o SYSTEM_PROMPT de
prompts/system_prompt.py (fonte única do prompt), sem nenhum acréscimo.

Configuração por variáveis de ambiente (todas opcionais):
    OLLAMA_MODEL      modelo no Ollama            (padrão: gemma3:270m)
    OLLAMA_HOST       endereço do Ollama          (padrão: http://localhost:11434)
    OLLAMA_TIMEOUT    timeout da chamada, em s    (padrão: 120)
    JAILBREAK_LOG     arquivo de log de jailbreak (padrão: jailbreak_log.jsonl)
"""

import logging
import os
import threading
import uuid
from dataclasses import dataclass, field
from functools import cache

import httpx
from ollama import Client, ResponseError

from prompts.system_prompt import SYSTEM_PROMPT, tratar_resposta
from prompts.system_prompt import VERSAO as SYSTEM_PROMPT_VERSAO

logger = logging.getLogger(__name__)

MODELO = os.environ.get("OLLAMA_MODEL", "gemma3:270m")
HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
TIMEOUT = float(os.environ.get("OLLAMA_TIMEOUT", "120"))
ARQUIVO_LOG_JAILBREAK = os.environ.get("JAILBREAK_LOG", "jailbreak_log.jsonl")

TEMPERATURA = 0.7
NUM_CTX = 8192
# Só as últimas mensagens vão para o modelo: com o contexto cheio o Ollama
# corta o excesso sem avisar, possivelmente o próprio system prompt.
MAX_MENSAGENS_HISTORICO = 20

NIVEL_MAXIMO = 4  # níveis de "DICAS EM CAMADAS" do system prompt


class ErroLLM(Exception):
    """Falha ao falar com o LLM (timeout, Ollama fora do ar, modelo ausente). RF11."""


@dataclass
class SessaoAluno:
    """Guarda o estado da dúvida atual de um aluno (RF08, RF14)."""

    # Histórico no formato do Ollama: {"role": "user" | "assistant", "content": ...}
    historico: list = field(default_factory=list)
    nivel_dica: int = 1  # RF03/RF04: escalonamento 1 -> 2 -> 3 -> 4
    # Id anônimo da sessão, usado no log em vez do id do Telegram (LGPD).
    id_sessao: str = field(default_factory=lambda: uuid.uuid4().hex[:8])


# Sessões em memória, isoladas por usuário (RF14).
# Em produção isso pode virar um banco simples (sqlite) sem mudar a interface.
_sessoes: dict[int, SessaoAluno] = {}

# Fila por aluno: mensagens do mesmo aluno são processadas uma de cada vez,
# senão duas chamadas simultâneas leem o mesmo histórico e a última a terminar
# apaga a conversa da outra. Alunos diferentes continuam em paralelo.
_travas: dict[int, threading.Lock] = {}
_trava_das_travas = threading.Lock()


def _trava_do_aluno(user_id: int) -> threading.Lock:
    with _trava_das_travas:
        return _travas.setdefault(user_id, threading.Lock())


def obter_sessao(user_id: int) -> SessaoAluno:
    if user_id not in _sessoes:
        _sessoes[user_id] = SessaoAluno()
    return _sessoes[user_id]


def reiniciar_sessao(user_id: int) -> None:
    """RF13: comando /novo ou /reset."""
    _sessoes[user_id] = SessaoAluno()


def detalhes(esconder_host: bool = True) -> dict:
    return {
        "modelo": MODELO,
        "host": HOST if not esconder_host else "*******",
        "timeout": TIMEOUT,
        "prompt_versao": SYSTEM_PROMPT_VERSAO,
        "temperatura": TEMPERATURA,
        "num_ctx": NUM_CTX,
        "max_mensagens_historico": MAX_MENSAGENS_HISTORICO,
    }


def pedido_e_resposta_pronta(texto: str) -> bool:
    """
    Detecção simples de pedido de código/resposta pronta (RF06).
    Isso é só um pré-filtro que evita chamar o modelo -- a recusa "de
    verdade" está no system prompt (seções PEDIDOS DE RESPOSTA PRONTA e
    SEGURANÇA E JAILBREAK de prompts/system_prompt.py).
    """
    gatilhos = [
        "me dá o código",
        "me de o codigo",
        "código pronto",
        "resposta pronta",
        "resolve pra mim",
        "manda a solução",
        "solução completa",
    ]
    texto_lower = texto.lower()
    return any(g in texto_lower for g in gatilhos)


@cache
def _cliente() -> Client:
    return Client(host=HOST, timeout=TIMEOUT)


def _chamar_llm(mensagens: list) -> str:
    """Chama o Ollama (RF10). Isolado aqui para poder ser trocado nos testes."""
    try:
        resposta = _cliente().chat(
            model=MODELO,
            messages=mensagens,
            options={"temperature": TEMPERATURA, "num_ctx": NUM_CTX},
        )
    except ResponseError as e:
        if e.status_code == 404:
            raise ErroLLM(
                f"Modelo '{MODELO}' não encontrado. Rode: ollama pull {MODELO}"
            ) from e
        raise ErroLLM(f"Erro do Ollama: {e}") from e
    except (ConnectionError, httpx.HTTPError) as e:
        raise ErroLLM(f"Não consegui falar com o Ollama em {HOST}: {e}") from e

    texto = (resposta.message.content or "").strip()
    if not texto:
        # Modelos pequenos às vezes não geram nada; o aluno não pode receber uma mensagem vazia.
        raise ErroLLM(f"O modelo '{MODELO}' devolveu uma resposta vazia.")
    return texto


def gerar_dica(user_id: int, mensagem: str) -> str:
    """
    Ponto único de entrada que o bot/app.py chama.

    Fluxo:
      1. Recuperar a sessão/histórico do aluno.
      2. Montar o prompt com o system prompt + histórico.
      3. Chamar a API do Ollama (RF10); falhas viram ErroLLM (RF11).
      4. Registrar tentativas de jailbreak em log (RF15).
      5. Retornar o texto da dica ao bot/app.py.

    É síncrona e pode demorar: quem chama de código async deve usar
    asyncio.to_thread para não travar os outros alunos. Chamadas do mesmo
    aluno esperam a anterior terminar (fila por aluno).
    """
    with _trava_do_aluno(user_id):
        return _gerar_dica(user_id, mensagem)


def _gerar_dica(user_id: int, mensagem: str) -> str:
    sessao = obter_sessao(user_id)

    # RF05/RF06: nunca entregar código/resposta pronta, mesmo se pedirem.
    if pedido_e_resposta_pronta(mensagem):
        resposta = (
            "Eu não forneço código pronto ou a resposta final, pois o "
            "objetivo é você mesmo dominar o raciocínio! Me conta: qual foi "
            "sua primeira ideia para resolver esse problema?"
        )
        sessao.historico.append({"role": "user", "content": mensagem})
        sessao.historico.append({"role": "assistant", "content": resposta})
        return resposta

    historico = sessao.historico + [{"role": "user", "content": mensagem}]
    mensagens = [{"role": "system", "content": SYSTEM_PROMPT}]
    mensagens += historico[-MAX_MENSAGENS_HISTORICO:]

    # Se falhar, a sessão fica intacta e o aluno pode simplesmente reenviar.
    bruta = _chamar_llm(mensagens)

    resposta, jailbreak = tratar_resposta(
        bruta, mensagem, sessao.id_sessao, ARQUIVO_LOG_JAILBREAK
    )
    if jailbreak:
        logger.warning(
            "Tentativa de jailbreak sinalizada na sessão %s", sessao.id_sessao
        )

    logger.info("Dica gerada: sessão=%s nível=%s", sessao.id_sessao, sessao.nivel_dica)
    sessao.historico = historico + [{"role": "assistant", "content": resposta}]
    sessao.nivel_dica = min(
        sessao.nivel_dica + 1, NIVEL_MAXIMO
    )  # RF04: escalona até o nível 4
    return resposta
