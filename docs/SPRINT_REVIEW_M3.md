# Sprint Review — Módulo 3 (Interface com o Usuário)

| Campo | Valor |
| :- | :- |
| Projeto | WokMentor — tutor socrático de programação (Telegram + Ollama) |
| Período analisado | 16/10/2026 a 18/10/2026 (prazo da sprint: 19/10/2026) |
| Equipe | Evelyze Pinheiro dos Reis (PO & Prompt), Pedro Cláudio Jácome (Backend & IA), Hugo Vicente (PM/Scrum Master & CI/CD), Victor Gabriel Magione Soares (PO & Prompt) |

---

## 1. Planejado vs. Entregue

### 1.1 O que foi planejado para a interface

No início da sprint, o escopo da interface foi definido a partir do pacote **EAP 1.1 — Interface com o Usuário (bot Telegram)** e dos requisitos ligados a ele :

- Bot no Telegram que recebe dúvidas e código colado.
- Comandos `/start`, `/help` e `/novo` ou `/reset`.
- Mensagem de transparência pedagógica no início da conversa.
- Aviso de "processando" quando a resposta demorar .
- Mensagem amigável quando o LLM falhar.
- Vários alunos ao mesmo tempo, com contexto isolado.
- Interface separada do core lógico.
- Recebimento de arquivos enviados pelo aluno.
- Pipeline de CI/CD com testes e lint bloqueando merges.

### 1.2 Situação de cada item

| Item planejado | Requisito | Situação | Evidência |
| :- | :- | :- | :- |
| Receber dúvida/código como texto | RF01, RF02 (parcial) | ✅ Entregue | `MessageHandler(filters.TEXT & ~filters.COMMAND)` em `app.py` |
| Comandos `/start` e `/help` | RF12 | ✅ Entregue | `start()` e `help_command()` |
| Comandos `/novo` e `/reset` | RF13 | ✅ Entregue | ambos chamam `engine.reiniciar_sessao()` |
| Transparência pedagógica | RF09 | ✅ Entregue | `MENSAGEM_BOAS_VINDAS` explica o método socrático |
| Aviso "Pensando…" | RNF01 | ✅ Entregue | o aviso é enviado e depois editado com a resposta |
| Erro amigável quando o LLM falha | RF11 | ✅ Entregue | `ErroLLM` vira `MENSAGEM_ERRO_LLM`; a sessão do aluno é preservada |
| Vários alunos simultâneos | RF14 | ✅ Entregue | sessões por `user_id` + `asyncio.to_thread` |
| Interface desacoplada do core | RNF08, RNF13 | ✅ Entregue | `engine.py` não importa nada do Telegram; funciona pelo terminal |
| Respostas longas | RNF12 | ✅ Entregue (extra) | `dividir_mensagem()` respeita o limite de 4096 caracteres |
| Token fora do código e dos logs | RNF02 | ✅ Entregue | `TELEGRAM_BOT_TOKEN` por variável de ambiente; log do `httpx` silenciado |
| Integração com o Ollama + system prompt | RF10 | ✅ Entregue | `_chamar_llm()` + `SYSTEM_PROMPT` v1.0 |
| Recusa de resposta pronta | RF05, RF06 | ✅ Entregue | pré-filtro no engine + regras do prompt |
| Testes unitários do engine | RNF06 (parcial) | ✅ Entregue | `test_engine.py`: 13 funções (15 casos) com LLM falso |
| Bateria de diálogo T1–T7 | RNF03 | ✅ Entregue | `test_dialogo.py` + resultados em `testes/teste-dialogo-resultados/` |
| Pipeline de CI/CD (testes + lint) | RNF05, RNF07 | ✅ entregue | há `.gitlab-ci.yml` no repositório |
| Escalonamento de dica nos níveis 1→4 | RF03, RF04 | 🟡 Parcial | o contador `nivel_dica` existe, mas não é enviado ao modelo; não há comando para pedir a próxima dica |
| Log de interações para avaliar precisão | RF15 | 🟡 Parcial | só o log de jailbreak existe, e o marcador está desligado no prompt usado pelo engine |
| Recebimento de arquivos | RF02, EAP 1.3.5 | ❌ Não entregue | documentos e imagens são ignorados pelo filtro de texto |
| Retry com backoff exponencial | R01, RNF09 | ❌ Não entregue | há timeout configurável, mas não há nova tentativa automática |
| Persistência das sessões | — | ⏭️ Adiado | sessões em memória; SQLite previsto sem mudar a interface do engine |


---

## 2. Métricas da Sprint

### 2.1 Merge Requests e Commits (extraído do Git)
Total de commits: 42 (atualizado em 13/11/2026)

Merge Requests integrados na sprint:

| # | Branch de origem | Integrado por | Data | Conteúdo |
| :- | :- | :- | :- | :- |
| 1 | `system_prompt` | Evelyze | 16/10 | `system_prompt.py` e documentação do prompt |
| 2 | `test_dialogo` | Pedro | 17/10 | `system_prompt.py` + bateria `test_dialogo.py` |
| 3 | `dev/engine` | Victor | 17/10 | engine, app do Telegram, integração com Ollama, testes unitários, spike de API |
| 4 | `docs/riscos-comunicacao` | Hugo | 17/10 | `RISCOS_E_COMUNICACAO.md` |
| 5 | `dev/engine` | Victor | 17/10 | ajustes de README e testes com `gemma3:4b` |
| 6 | `bugfix/concerta-testedialogo` | Victor | 18/10 | correção do `test_dialogo.py`, execução da bateria e análise |

### 2.2 Issues e estimativas (GitLab) ✏️

| Métrica | Valor |
| :- | :- |
| Issues planejadas na sprint | ✏️ ___ |
| Issues fechadas | 21 |
| Pontos (ou horas) estimados | 41 |
| Pontos (ou horas) concluídos | 25 |
| Estimativas cumpridas (concluído ÷ estimado) | ✏️ ___ % |



---

## 3. Impedimentos e Soluções

| # | Impedimento | Impacto | Como foi contornado | Situação |
| :- | :- | :- | :- | :- |
| 1 | **Websockets / webhooks:** receber mensagens por webhook exige um servidor HTTPS público com certificado, o que a equipe não tinha. | Bloquearia testes locais do bot. | Uso de **long polling** (`app.run_polling()`) da python-telegram-bot: o bot busca as mensagens, sem conexão de entrada. Funciona em qualquer máquina com internet. | ✅ Resolvido |
| 2 | **Bot travava para todos durante a resposta:** a chamada ao Ollama é síncrona e demorada; dentro do loop assíncrono, um aluno bloqueava os demais. | Violaria RF14 e RNF01. | `asyncio.to_thread(engine.gerar_dica, ...)` executa o modelo em uma thread separada, e o aviso "Pensando…" é enviado antes. | ✅ Resolvido |
| 3 | **Rate limits / indisponibilidade do LLM (R01):** risco de limite de requisições e custo por chamada em API externa. | Bot sem resposta; custo. | Escolha do **Ollama local**, que não tem rate limit nem custo. Falhas (Ollama desligado, modelo não baixado, timeout, resposta vazia) viram `ErroLLM` com mensagem amigável, e o histórico é preservado para o aluno reenviar. O spike `api_spark` mantém o Gemini como alternativa. | 🟡 Parcial: falta retry com backoff |
| 4 | **Latência alta (R03):** modelos maiores eram lentos em máquinas comuns. | Respostas acima de 5 s. | Modelo padrão leve (`gemma3:270m`), timeout configurável (`OLLAMA_TIMEOUT`) e aviso de processamento. O `gemma3:4b` ficou como opção de maior qualidade. | 🟡 Mitigado |
| 5 | **Contexto estourado:** com o histórico cheio, o Ollama corta mensagens sem avisar e podia descartar o próprio system prompt. | O tutor "esquecia" as regras socráticas. | Janela de **20 mensagens** (`MAX_MENSAGENS_HISTORICO`) com `num_ctx = 8192`, e teste unitário que garante o limite. | ✅ Resolvido |
| 6 | **Respostas vazias de modelos pequenos.** | O aluno recebia uma mensagem em branco. | Resposta vazia vira `ErroLLM` e o aluno recebe a mensagem de instabilidade; caso coberto por teste parametrizado. | ✅ Resolvido |
| 7 | **Limite de 4096 caracteres do Telegram.** | Respostas longas falhavam no envio. | `dividir_mensagem()` quebra o texto, de preferência em quebras de linha. | ✅ Resolvido |
| 8 | **Token exposto em log:** o `httpx` registrava a URL da API do Telegram, que contém o token do bot (R06). | Vazamento de credencial. | Log do `httpx` limitado a `WARNING`; token apenas por variável de ambiente; `.secret_env` no `.gitignore`. | ✅ Resolvido |
| 9 | **Bateria de diálogo quebrada** e resultados versionados por engano. | Sem medição da qualidade pedagógica. | Correção no MR `bugfix/concerta-testedialogo`; resultados movidos para `testes/teste-dialogo-resultados/` e saídas temporárias ignoradas (`src/tests/resultados*`). | ✅ Resolvido |






