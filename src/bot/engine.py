"""
bot/engine.py
-------------
Camada de Core Lógico / Engenharia de Prompt (pacote EAP 1.2).

Este módulo é INDEPENDENTE do Telegram (RNF08 - arquitetura em camadas
desacopladas). A interface (bot/app.py) só chama as funções daqui e não sabe
como a dica é gerada internamente. Isso também ajuda no RNF13 (trocar de
canal no futuro sem reescrever o core).

Por enquanto está como um STUB (simulação) até o Pedro (Backend/IA)
plugar a chamada real para a API do Ollama. Trocar SOMENTE o conteúdo
da função `gerar_dica` quando a integração real estiver pronta.
"""

from dataclasses import dataclass, field


@dataclass
class SessaoAluno:
    """Guarda o estado da dúvida atual de um aluno (RF08, RF14)."""
    historico: list = field(default_factory=list)  # lista de (autor, texto)
    nivel_dica: int = 1  # RF03/RF04: escalonamento 1 -> 2 -> 3


# Sessões em memória, isoladas por usuário (RF14).
# Em produção isso pode virar um banco simples (sqlite) sem mudar a interface.
_sessoes: dict[int, SessaoAluno] = {}


def obter_sessao(user_id: int) -> SessaoAluno:
    if user_id not in _sessoes:
        _sessoes[user_id] = SessaoAluno()
    return _sessoes[user_id]


def reiniciar_sessao(user_id: int) -> None:
    """RF13: comando /novo ou /reset."""
    _sessoes[user_id] = SessaoAluno()


def pedido_e_resposta_pronta(texto: str) -> bool:
    """
    Detecção simples de pedido de código/resposta pronta (RF06).
    Isso é só um filtro de apoio -- a recusa "de verdade" também deve
    estar reforçada no system prompt que vai para o LLM (ver
    docs/DIRETRIZES_PROMPT.md).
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


def gerar_dica(user_id: int, mensagem: str) -> str:
    """
    Ponto único de entrada que o bot/app.py chama.

    Fluxo esperado quando a integração real (Ollama) estiver pronta:
      1. Recuperar a sessão/histórico do aluno.
      2. Montar o prompt com o system prompt de DIRETRIZES_PROMPT.md
         + histórico + nível de dica atual.
      3. Chamar a API do Ollama (RF10) com tratamento de timeout/erro (RF11).
      4. Registrar a interação em log (RF15).
      5. Retornar o texto da dica ao bot/app.py.
    """
    sessao = obter_sessao(user_id)
    sessao.historico.append(("aluno", mensagem))

    # RF05/RF06: nunca entregar código/resposta pronta, mesmo se pedirem.
    if pedido_e_resposta_pronta(mensagem):
        resposta = (
            "Eu não forneço código pronto ou a resposta final, pois o "
            "objetivo é você mesmo dominar o raciocínio! Me conta: qual foi "
            "sua primeira ideia para resolver esse problema?"
        )
        sessao.historico.append(("bot", resposta))
        return resposta

    # --- STUB: aqui entra a chamada real para a API do Ollama ---
    resposta = (
        f"[stub nível {sessao.nivel_dica}] Entendi sua dúvida. Antes de "
        "seguirmos: o que você já tentou até agora e qual é a sua hipótese "
        "sobre o que está dando errado?"
    )
    sessao.nivel_dica = min(sessao.nivel_dica + 1, 3)  # RF04: escalona até nível 3
    sessao.historico.append(("bot", resposta))
    return resposta
