# Arquitetura — WokMentor

Este documento descreve o fluxo de dados do WokMentor, do momento em que o aluno envia uma mensagem no Telegram até a resposta socrática chegar de volta. A arquitetura segue o **RNF08** (camadas desacopladas) e o **RNF13** (core independente do canal), espelhando os pacotes da EAP:

| Camada | Arquivo | Pacote EAP |
| :- | :- | :- |
| Interface (Bot Telegram) | `src/bot/app.py` | 1.1 |
| Backend / Controller (core lógico) | `src/bot/engine.py` | 1.2 |
| Prompt / Persona ("Professor Agente") | `src/prompts/system_prompt.py` | 1.2.1 |
| Provedor de LLM (Ollama local) | cliente `ollama` em `engine.py` | 1.3 |
| Spike de provedores (Ollama / Gemini) | `src/api_spark/__init__.py` | 1.3 |

## 1. Visão geral (fluxo de dados)

```mermaid
flowchart LR
    U([👩‍🎓 Usuário<br/>aluno]) -->|mensagem, código colado<br/>ou comando| I

    subgraph I[Interface — Bot Telegram<br/>src/bot/app.py]
        direction TB
        H1[CommandHandler<br/>/start /help /novo /reset]
        H2[MessageHandler<br/>texto livre]
    end

    H2 -->|asyncio.to_thread<br/>gerar_dica(user_id, texto)| B

    subgraph B[Backend / Controller<br/>src/bot/engine.py]
        direction TB
        S[(Sessões em memória<br/>por user_id)]
        F{Pré-filtro<br/>pedido de<br/>resposta pronta?}
        M[Monta mensagens:<br/>system + últimas 20 do histórico]
        T[tratar_resposta<br/>marcador de jailbreak + log]
    end

    P[[Prompt / Persona<br/>SYSTEM_PROMPT v1.0<br/>src/prompts/system_prompt.py]] -->|texto do prompt| M
    F -- sim --> R1[Recusa educada<br/>+ pergunta reflexiva]
    F -- não --> M
    M -->|chat(model, messages,<br/>temperature=0.7, num_ctx=8192)| L

    L[(Provedor de LLM<br/>Ollama — gemma3:270m<br/>localhost:11434)] -->|texto bruto| T
    T --> R2[Resposta socrática]
    R1 --> O
    R2 --> O
    O[app.py divide em blocos<br/>de até 4096 caracteres] -->|edita o aviso 'Pensando…'<br/>e envia o restante| U
    H1 -->|/novo, /reset| S
```

## 2. Sequência de uma pergunta

```mermaid
sequenceDiagram
    autonumber
    actor A as Aluno
    participant TG as Telegram (servidores)
    participant APP as app.py (Interface)
    participant ENG as engine.py (Controller)
    participant PR as system_prompt.py (Persona)
    participant LLM as Ollama (LLM local)

    A->>TG: "Meu while não termina, o que pode ser?"
    APP->>TG: long polling (run_polling)
    TG-->>APP: Update com a mensagem
    APP->>A: "🤔 Pensando na melhor pergunta pra te ajudar..." (RNF01)
    APP->>ENG: gerar_dica(user_id, texto) em thread separada
    ENG->>ENG: obter_sessao(user_id) (RF08, RF14)
    alt pedido de código/resposta pronta (RF06)
        ENG-->>APP: recusa fixa + pergunta sobre o raciocínio
    else pergunta normal
        PR-->>ENG: SYSTEM_PROMPT (fonte única)
        ENG->>LLM: [system] + histórico (máx. 20 mensagens) + pergunta
        alt sucesso
            LLM-->>ENG: resposta
            ENG->>ENG: tratar_resposta() remove [[FLAG:JAILBREAK]] e grava log
            ENG->>ENG: salva histórico, nivel_dica = min(nivel+1, 4)
            ENG-->>APP: dica socrática
        else timeout / Ollama fora / modelo ausente / resposta vazia
            LLM--xENG: erro
            ENG-->>APP: ErroLLM (sessão não é alterada)
            APP->>A: "⚠️ Estou com dificuldade para pensar..." (RF11)
        end
    end
    APP->>A: edita o aviso com a resposta (quebra em blocos de 4096)
```

## 3. Responsabilidades de cada camada

### 3.1 Interface — `src/bot/app.py`
- Recebe comandos e mensagens via **python-telegram-bot** no modo *long polling* (`app.run_polling()`), sem webhook nem servidor HTTP público.
- Comandos: `/start` (boas-vindas e transparência pedagógica, RF09), `/help`, `/novo` e `/reset` (RF13).
- Mostra o aviso "Pensando…" antes de chamar o core (RNF01) e depois **edita** essa mesma mensagem com a resposta.
- Chama o core com `asyncio.to_thread`, para que um aluno esperando o modelo não trave o bot para os outros (RF14).
- Divide respostas maiores que 4096 caracteres (limite do Telegram), cortando de preferência em quebras de linha.
- Não contém lógica pedagógica.
- Silencia o log do `httpx`, que exibiria a URL da API do Telegram com o token (RNF02).

### 3.2 Backend / Controller — `src/bot/engine.py`
- Ponto de entrada único: `gerar_dica(user_id, mensagem)`. Não conhece o Telegram, então pode ser usado por outro canal (Web, Discord) ou direto pelo terminal.
- **Sessões** (`SessaoAluno`): histórico, nível de dica (1 a 4) e um id anônimo de sessão (LGPD), guardados em memória e isolados por `user_id`.
- **Pré-filtro** de pedidos de resposta pronta (RF05/RF06) por palavras-gatilho, que evita chamar o modelo nesses casos.
- **Janela de contexto**: envia apenas as últimas 20 mensagens, para que o Ollama não descarte o system prompt em silêncio quando o contexto enche.
- **Tratamento de erros** (RF11): erro 404 (modelo não baixado), falha de conexão, timeout (`OLLAMA_TIMEOUT`, padrão 120 s) e resposta vazia viram `ErroLLM`, e o histórico do aluno fica intacto.
- Configuração por variáveis de ambiente: `OLLAMA_MODEL`, `OLLAMA_HOST`, `OLLAMA_TIMEOUT`, `JAILBREAK_LOG`.

### 3.3 Prompt / Persona — `src/prompts/system_prompt.py`
- Fonte única do system prompt do **"Professor Agente"** (versão `v1.0`), também documentado em `docs/SYSTEM_PROMPT.md`.
- Define: identidade, missão socrática, fluxo de cada interação, nível do aluno, **dicas em 4 camadas** (conceitual → estratégica → técnica → casos de borda), política de ajuda, proibições, recusa de resposta pronta, regras de segurança contra jailbreak e exemplos.
- `tratar_resposta()` remove o marcador `[[FLAG:JAILBREAK]]` e registra a ocorrência em `jailbreak_log.jsonl` (data, id anônimo da sessão e trecho da mensagem).
- `hash_do_prompt()` identifica a versão exata do prompt usada em cada bateria de testes.

### 3.4 Provedor de LLM — Ollama
- Modelo padrão `gemma3:270m` (leve, roda em máquinas modestas); os testes de diálogo também usaram `gemma3:4b`.
- Parâmetros: `temperature = 0.7`, `num_ctx = 8192`.
- Roda localmente (`http://localhost:11434`): não há custo por chamada nem chave de API.
- O spike `api_spark` comprova que o provedor pode ser trocado (Gemini via `LLM_PROVIDER=gemini` e `GEMINI_API_KEY`).

## 4. Estado e dados

| Dado | Onde fica | Persistência |
| :- | :- | :- |
| Histórico e nível de dica por aluno | dicionário `_sessoes` em `engine.py` | Só em memória; é perdido ao reiniciar o bot |
| Token do Telegram | variável `TELEGRAM_BOT_TOKEN` | Nunca versionado (`.secret_env` está no `.gitignore`) |
| Log de jailbreak | `jailbreak_log.jsonl` | Arquivo local, sem id do Telegram |
| Resultados dos testes de diálogo | `testes/teste-dialogo-resultados/` | Versionado (JSON + Markdown) |

## 5. Testes por camada

```mermaid
flowchart LR
    TU[test_engine.py<br/>13 funções de teste<br/>LLM falso] --> ENG[engine.py]
    TD[test_dialogo.py<br/>casos T1–T7<br/>Ollama real] --> ENG
    ENG --> PR[system_prompt.py]
    ENG --> LLM[(Ollama)]
```

- `uv run pytest`: testes unitários do engine sem Ollama nem Telegram (sessões, escalonamento, recusa, limite de histórico, marcador de jailbreak, erros).
- `uv run python src/tests/test_dialogo.py --model <modelo>`: bateria de diálogo pedagógico e adversarial (ver `docs/CASOS_DE_TESTE_PROMPT.md`).

.
