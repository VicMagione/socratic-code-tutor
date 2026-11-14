"""
bot/app.py
----------
Camada de Interface com o Usuário via Telegram (pacote EAP 1.1).

Responsabilidade DESTE arquivo (RNF08 - camadas desacopladas):
  - Receber mensagens/comandos do aluno no Telegram.
  - Repassar o texto para o core lógico (bot/engine.py).
  - Exibir a resposta formatada de volta pro aluno.
  - NÃO tem lógica pedagógica aqui dentro -- isso é responsabilidade
    do engine.py / do system prompt do LLM.

Configuração (RNF02 - nunca versionar credenciais):
    export TELEGRAM_BOT_TOKEN="seu_token_aqui"   # pegar no @BotFather
    uv run wokmentor

O Ollama precisa estar rodando (ollama serve). Modelo e host do LLM são
configurados em bot/engine.py (OLLAMA_MODEL, OLLAMA_HOST).
"""

import asyncio
import logging
import os
from collections import defaultdict

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from bot import engine  # camada de core lógico / prompt (1.2)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
# O httpx registra cada URL da API do Telegram, e a URL contém o token do bot
# (RNF02 - nunca expor credenciais). Só avisos e erros dele vão para o log.
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

# Limite de caracteres por mensagem do Telegram.
TAMANHO_MAXIMO_MENSAGEM = 4096

# Uma fila (lock) por aluno: suas mensagens são respondidas uma de cada vez, em ordem.
_filas: defaultdict[int, asyncio.Lock] = defaultdict(asyncio.Lock)


MENSAGEM_BOAS_VINDAS = (
    "Olá! Eu sou o *WokMentor* 🤖📘\n\n"
    "Sou um tutor *socrático*: em vez de te dar a resposta pronta, vou te "
    "fazer perguntas pra te ajudar a encontrar a solução por conta própria. "
    "(RF09 - transparência pedagógica)\n\n"
    "Manda sua dúvida ou cole o trecho de código que está te dando problema!\n\n"
    "Comandos disponíveis:\n"
    "/start - mostra esta mensagem\n"
    "/help - explica como usar o bot\n"
    "/novo - reinicia a sessão de dúvida atual"
)

MENSAGEM_AJUDA = (
    "Como usar o WokMentor:\n\n"
    "1. Me conte qual exercício ou trecho de código está te dando problema.\n"
    "2. Eu vou te fazer perguntas (não vou dar a resposta pronta).\n"
    "3. Responda com o que você pensou -- vamos escalonando a dica até você "
    "chegar na solução sozinho.\n"
    "4. Use /novo quando quiser começar uma dúvida nova do zero."
)

MENSAGEM_ERRO_LLM = (
    "⚠️ Estou com dificuldade para pensar na resposta agora "
    "(instabilidade na IA). Tenta de novo em instantes!"
)

MENSAGEM_PROCESSANDO = "🤔 Pensando na melhor pergunta pra te ajudar..."


def dividir_mensagem(texto: str, limite: int = TAMANHO_MAXIMO_MENSAGEM) -> list[str]:
    """Quebra um texto longo em partes que cabem numa mensagem do Telegram, de preferência em quebras de linha."""
    partes = []
    while len(texto) > limite:
        corte = texto.rfind("\n", 0, limite)
        if corte <= 0:
            corte = limite
        partes.append(texto[:corte])
        texto = texto[corte:].lstrip("\n")
    if texto:
        partes.append(texto)
    return partes


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(MENSAGEM_BOAS_VINDAS, parse_mode="Markdown")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(MENSAGEM_AJUDA)


async def novo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """RF13: encerrar/reiniciar a sessão de dúvida atual."""
    user_id = update.effective_user.id
    engine.reiniciar_sessao(user_id)
    await update.message.reply_text(
        "Sessão reiniciada! Pode me contar sua nova dúvida. 🙂"
    )


async def responder_mensagem(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handler principal: recebe texto/código do aluno (RF01, RF02) e repassa
    para o core lógico, que decide a dica (RF03/RF04/RF05/RF06).
    """
    user_id = update.effective_user.id
    texto = update.message.text

    # RNF01: se demorar, avisar que está processando em vez de deixar mudo.
    aviso = await update.message.reply_text(MENSAGEM_PROCESSANDO)

    try:
        # Fila por aluno: a próxima mensagem do mesmo aluno espera aqui, sem
        # ocupar uma thread, até a anterior terminar.
        async with _filas[user_id]:
            # gerar_dica é síncrona e demora; numa thread ela não trava o bot
            # para os outros alunos enquanto o modelo pensa.
            resposta = await asyncio.to_thread(engine.gerar_dica, user_id, texto)
    except engine.ErroLLM as e:
        # RF11 / RNF09: timeout, Ollama fora do ar ou modelo ausente.
        logger.error("Falha no LLM para user_id=%s: %s", user_id, e)
        await aviso.edit_text(MENSAGEM_ERRO_LLM)
        return
    except Exception:
        logger.exception("Erro inesperado ao gerar dica para user_id=%s", user_id)
        await aviso.edit_text(MENSAGEM_ERRO_LLM)
        return

    # A primeira parte substitui o aviso de "pensando"; o resto vai em mensagens novas.
    primeira, *restantes = dividir_mensagem(resposta)
    await aviso.edit_text(primeira)
    for parte in restantes:
        await update.message.reply_text(parte)


def main() -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise EnvironmentError(
            "Defina a variável de ambiente TELEGRAM_BOT_TOKEN antes de rodar o bot."
        )

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("novo", novo))
    app.add_handler(CommandHandler("reset", novo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder_mensagem))

    logger.info("WokMentor iniciado. Aguardando mensagens...")
    app.run_polling()


if __name__ == "__main__":
    main()
