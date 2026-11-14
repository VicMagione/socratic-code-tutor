"""
tests/test_app.py
-----------------
Testes do tratamento de erros da camada do Telegram (RNF09), sem conectar
ao Telegram de verdade: update, mensagens e bot são objetos falsos.

Rodar com: uv run pytest
"""

import asyncio
from types import SimpleNamespace

import pytest

from bot import app, engine


class MensagemFalsa:
    """Imita uma mensagem do Telegram: guarda o texto atual e as respostas enviadas."""

    def __init__(self, texto="", falha_ao_editar=None, falha_ao_responder=None):
        self.text = texto
        self.respostas = []          # mensagens novas enviadas com reply_text
        self.edicoes = []            # textos aplicados com edit_text
        self.falha_ao_editar = falha_ao_editar
        self.falha_ao_responder = falha_ao_responder

    async def reply_text(self, texto, **kwargs):
        if self.falha_ao_responder and texto != app.MENSAGEM_PROCESSANDO:
            raise self.falha_ao_responder
        aviso = MensagemFalsa(falha_ao_editar=self.falha_ao_editar)
        self.respostas.append(aviso if texto == app.MENSAGEM_PROCESSANDO else texto)
        return aviso

    async def edit_text(self, texto, **kwargs):
        if self.falha_ao_editar and texto != app.MENSAGEM_ERRO_GENERICO:
            raise self.falha_ao_editar
        self.edicoes.append(texto)


class BotFalso:
    def __init__(self, falha=None):
        self.enviadas = []
        self.falha = falha

    async def send_message(self, chat_id, text):
        if self.falha:
            raise self.falha
        self.enviadas.append((chat_id, text))


def update_falso(texto="dúvida", user_id=1, chat_id=99, **kwargs):
    return SimpleNamespace(
        effective_user=SimpleNamespace(id=user_id),
        effective_chat=SimpleNamespace(id=chat_id),
        message=MensagemFalsa(texto, **kwargs),
    )


@pytest.fixture(autouse=True)
def engine_falsa(monkeypatch):
    engine._sessoes.clear()
    monkeypatch.setattr(engine, "gerar_dica", lambda user_id, texto: "dica")


def test_tratador_global_avisa_o_aluno_sem_detalhes_tecnicos():
    bot = BotFalso()
    contexto = SimpleNamespace(error=RuntimeError("detalhe técnico interno"), bot=bot)

    asyncio.run(app.tratar_erro(update_falso(chat_id=42), contexto))

    assert bot.enviadas == [(42, app.MENSAGEM_ERRO_GENERICO)]
    assert "detalhe técnico" not in app.MENSAGEM_ERRO_GENERICO


def test_tratador_global_sem_conversa_so_registra_no_log():
    """Erro fora de uma conversa (ex.: rede no polling) não tem para quem avisar."""
    bot = BotFalso()
    contexto = SimpleNamespace(error=ConnectionError("rede caiu"), bot=bot)

    asyncio.run(app.tratar_erro(None, contexto))

    assert bot.enviadas == []


def test_tratador_global_nao_quebra_se_o_aviso_tambem_falhar():
    contexto = SimpleNamespace(error=RuntimeError("erro"), bot=BotFalso(falha=ConnectionError("sem rede")))

    asyncio.run(app.tratar_erro(update_falso(), contexto))  # não pode levantar exceção


def test_falha_ao_enviar_resposta_troca_o_pensando_pela_mensagem_de_erro():
    """Ex.: 'Message too long' ou rede instável: o aluno não fica parado no 'Pensando...'."""
    update = update_falso(falha_ao_editar=RuntimeError("Message too long"))

    asyncio.run(app.responder_mensagem(update, None))

    aviso = update.message.respostas[0]
    assert aviso.edicoes == [app.MENSAGEM_ERRO_GENERICO]


def test_falha_no_meio_de_resposta_longa_avisa_em_mensagem_nova(monkeypatch):
    """Se a 1ª parte já foi enviada, o erro vai numa mensagem nova em vez de apagar a dica."""
    monkeypatch.setattr(engine, "gerar_dica", lambda user_id, texto: "a" * 5000)
    update = update_falso(falha_ao_responder=RuntimeError("rede instável"))

    with pytest.raises(RuntimeError):
        # A mensagem de erro também falha (mesma rede instável); quem assume é o tratador global.
        asyncio.run(app.responder_mensagem(update, None))

    aviso = update.message.respostas[0]
    assert aviso.edicoes == ["a" * 4096]  # a 1ª parte da dica continua lá


def test_resposta_normal_continua_funcionando():
    update = update_falso()

    asyncio.run(app.responder_mensagem(update, None))

    assert update.message.respostas[0].edicoes == ["dica"]
