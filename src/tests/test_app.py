"""
tests/test_app.py
-----------------
Testes do tratamento de erros da camada do Telegram (RNF09), sem conectar
ao Telegram de verdade: update, mensagens e bot são objetos falsos.

Rodar com: uv run pytest
"""

import asyncio
from datetime import datetime
from types import SimpleNamespace

import pytest
from telegram import (
    Chat,
    Document,
    Message,
    MessageEntity,
    PhotoSize,
    Sticker,
    Update,
    User,
    Voice,
)
from telegram.ext import Application

from bot import app, engine


class MensagemFalsa:
    """Imita uma mensagem do Telegram: guarda o texto atual e as respostas enviadas."""

    def __init__(self, texto="", falha_ao_editar=None, falha_ao_responder=None):
        self.text = texto
        self.respostas = []  # mensagens novas enviadas com reply_text
        self.edicoes = []  # textos aplicados com edit_text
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
    contexto = SimpleNamespace(
        error=RuntimeError("erro"), bot=BotFalso(falha=ConnectionError("sem rede"))
    )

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


def _update_real(edicao=False, **campos):
    """Update de verdade do python-telegram-bot, para testar qual handler é escolhido."""
    chat, aluno = Chat(1, "private"), User(1, "Aluno", False)
    mensagem = Message(1, datetime.now(), chat, from_user=aluno, **campos)
    mensagem.set_bot(
        SimpleNamespace(username="wokmentor_bot")
    )  # comandos conferem o nome do bot
    return Update(1, edited_message=mensagem) if edicao else Update(1, message=mensagem)


def _comando(texto):
    return {"text": texto, "entities": [MessageEntity("bot_command", 0, len(texto))]}


def _handler_escolhido(update):
    aplicacao = Application.builder().token("123:teste").build()
    app.registrar_handlers(aplicacao)
    for handler in aplicacao.handlers[0]:
        if handler.check_update(update):
            return handler.callback
    return None


@pytest.mark.parametrize(
    "update, esperado",
    [
        (_update_real(text="meu while não para"), "responder_mensagem"),
        (_update_real(**_comando("/start")), "start"),
        (_update_real(**_comando("/novo")), "novo"),
        (
            _update_real(
                photo=[PhotoSize("f", "u", 10, 10)], caption="olha meu código"
            ),
            "responder_nao_texto",
        ),
        (
            _update_real(document=Document("f", "u", file_name="exercicio.py")),
            "responder_nao_texto",
        ),
        (_update_real(voice=Voice("f", "u", 3)), "responder_nao_texto"),
        (
            _update_real(sticker=Sticker("f", "u", 10, 10, False, False, "regular")),
            "responder_nao_texto",
        ),
        (
            _update_real(edicao=True, text="meu while não para (corrigido)"),
            "responder_edicao",
        ),
        (_update_real(edicao=True, **_comando("/novo")), "responder_edicao"),
    ],
    ids=[
        "texto",
        "start",
        "novo",
        "foto",
        "arquivo",
        "audio",
        "figurinha",
        "texto-editado",
        "comando-editado",
    ],
)
def test_cada_tipo_de_mensagem_vai_para_o_handler_certo(update, esperado):
    callback = _handler_escolhido(update)
    assert callback is not None and callback.__name__ == esperado


@pytest.mark.parametrize(
    "campos, esperado",
    [
        ({"photo": [object()]}, app.MENSAGEM_IMAGEM),
        ({"document": object()}, app.MENSAGEM_ARQUIVO),
        ({"voice": object()}, app.MENSAGEM_AUDIO),
        ({"audio": object()}, app.MENSAGEM_AUDIO),
        ({"video_note": object()}, app.MENSAGEM_AUDIO),
        ({}, app.MENSAGEM_NAO_TEXTO),  # figurinha, localização, contato...
    ],
    ids=["foto", "arquivo", "voz", "audio", "video-redondo", "outros"],
)
def test_nao_texto_recebe_orientacao_e_nao_entra_no_historico(campos, esperado):
    tipos = {
        "photo": None,
        "document": None,
        "voice": None,
        "audio": None,
        "video_note": None,
    }
    update = update_falso()
    for nome, valor in {**tipos, **campos}.items():
        setattr(update.message, nome, valor)

    asyncio.run(app.responder_nao_texto(update, None))

    assert update.message.respostas == [esperado]
    assert engine.obter_sessao(1).historico == []


def test_mensagem_editada_recebe_orientacao():
    update = SimpleNamespace(edited_message=MensagemFalsa("texto editado"))

    asyncio.run(app.responder_edicao(update, None))

    assert update.edited_message.respostas == [app.MENSAGEM_EDITADA]


def test_resposta_normal_continua_funcionando():
    update = update_falso()

    asyncio.run(app.responder_mensagem(update, None))

    assert update.message.respostas[0].edicoes == ["dica"]
