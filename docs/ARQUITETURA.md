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
    U([👩‍🎓 Usuário<br/>aluno]) -->|"mensagem, código colado<br/>ou comando"| I

    subgraph I[Interface — Bot Telegram<br/>src/bot/app.py]
        direction TB
        H1[CommandHandler<br/>/start /help /novo /reset]
        H2[MessageHandler<br/>texto livre]
    end

    H2 -->|"asyncio.to_thread<br/>gerar_dica(user_id, texto)"| B

    subgraph B[Backend / Controller<br/>src/bot/engine.py]
        direction TB
        S[(Sessões em memória<br/>por user_id)]
        F{Pré-filtro<br/>pedido de<br/>resposta pronta?}
        M[Monta mensagens:<br/>system + últimas 20 do histórico]
        T[tratar_resposta<br/>marcador de jailbreak + log]
    end

    P[[Prompt / Persona<br/>SYSTEM_PROMPT v1.0<br/>src/prompts/system_prompt.py]] -->|"texto do prompt"| M
    F -- sim --> R1[Recusa educada<br/>+ pergunta reflexiva]
    F -- não --> M
    M -->|"chat(model, messages,<br/>temperature=0.7, num_ctx=8192)"| L

    L[(Provedor de LLM<br/>Ollama — gemma3:270m<br/>localhost:11434)] -->|"texto bruto"| T
    T --> R2[Resposta socrática]
    R1 --> O
    R2 --> O
    O[app.py divide em blocos<br/>de até 4096 caracteres] -->|"edita o aviso 'Pensando…'<br/>e envia o restante"| U
    H1 -->|"/novo, /reset"| S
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

|

## 3. Testes por camada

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
