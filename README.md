# Nome do Projeto & Logotipo/Identidade: WokMentor

Tabela de Integrantes e Papéis: 


| Nome Completo | Usuário GitLab | E-mail | Papel Principal na Equipe | 
| :- | :- | :- | :- | 
| Evelyze Pinheiro dos Reis | @evelyze | evelyzepinheiro@gmail.com | Product Owner & Engenharia de Prompt  | 
| Pedro Cláudio Jácome | @pejacome | pedro@claudiojacome.com.br | Dev Backend & IA | 
| Hugo Vicente Coelho de Carvalho | @hugovicente | hugovicente2208@gmail.com | PM/ Scrum Master & CI/CD |
| Victor Gabriel Magione Soares | @vicmagione | victormagione@gmail.com | Product Owner & Engenharia de Prompt |

Stack Tecnológica Escolhida: Linguagem (Python), Framework (N/A), Interface (Bot Telegram) e Provedor de LLM (Ollama).


## PROBLEMA REAL: 

Vamos construir um Tutor socrático via Ollama para dar dicas em resoluções de exercícios de programação com 95% de precisão, até a última semana de aula do semestre letivo, reduzindo a sobrecarga de professores.


## PÚBLICO E CANAL:

Público: Estudantes de disciplinas de programação 

Canal: TELEGRAM

## COMPORTAMENTO DA IA:

Dar dicas sobre o erro da resolução do exercício

## Para executar:

### 1. Preparar o ambiente (uma vez)

1. Instale o [uv](https://docs.astral.sh/uv/getting-started/installation/) e o [Ollama](https://docs.ollama.com/quickstart).
2. Clone o repositório e entre na pasta do projeto:
   ```sh
   git clone https://git.juninho.com.br/cefet-gps-2026/gps-projetos-integradores/projetogps_equipeazul.git
   cd projetogps_equipeazul
   ```
3. Instale as dependências (o uv baixa o Python 3.14 sozinho, se precisar):
   ```sh
   uv sync
   ```
4. Baixe o modelo usado pelo engine:
   ```sh
   ollama pull gemma3:270m
   ```

### 2. Deixar o Ollama rodando

O engine conversa com o Ollama em `http://localhost:11434`. Se o Ollama não abriu sozinho (ícone na bandeja do sistema), rode em um terminal separado e deixe aberto:

```sh
ollama serve
```

### 3. Ligar a engine

A engine (`src/bot/engine.py`) **não é um programa separado**: ela liga sozinha quando é carregada, e há duas formas de fazer isso (com o Ollama do passo 2 rodando):

* **junto com o bot do Telegram:** `uv run wokmentor` (passo 4);
* **sozinha, no terminal:** `uv run python -i -c "from bot import engine"` (passo 5).

Para usar outro modelo ou outra configuração, defina as variáveis da seção [Configuração opcional da engine](#configuração-opcional-da-engine) **no mesmo terminal**, antes de ligar a engine.

### 4. Rodar o bot do Telegram (app + engine)

1. No Telegram, fale com o [@BotFather](https://t.me/BotFather), envie `/newbot` e copie o token que ele devolver.
2. Defina o token no terminal (nunca coloque o token no código nem faça commit dele):
   * PowerShell (Windows):
     ```powershell
     $env:TELEGRAM_BOT_TOKEN = "seu_token_aqui"
     ```
   * Bash (Linux/macOS/Git Bash):
     ```sh
     export TELEGRAM_BOT_TOKEN="seu_token_aqui"
     ```
3. Inicie o bot:
   ```sh
   uv run wokmentor
   ```
4. Quando aparecer `WokMentor iniciado. Aguardando mensagens...`, abra o seu bot no Telegram e mande `/start`. Para parar, use `Ctrl+C`.

Comandos do bot: `/start`, `/help`, `/novo` e `/reset` (reiniciam a dúvida atual). Qualquer outra mensagem vira uma pergunta para o tutor.

### 5. Usar só a engine (sem Telegram)

Com o Ollama ligado (passo 2), dá para conversar com a engine direto pelo terminal.

**Conversa interativa** (a sessão continua entre as perguntas e o nível de dica sobe de 1 a 4):

```sh
uv run python -i -c "from bot import engine"
```

Isso abre o Python já com a engine carregada. Quando aparecer o `>>>`, digite (ou cole) **uma linha por vez**, sem o `>>>`, e aperte Enter. Espere a resposta antes de mandar a próxima (a primeira demora mais, porque o modelo está carregando):

```python
print(engine.gerar_dica(1, "Meu while não termina, o que pode ser?"))
print(engine.gerar_dica(1, "Já conferi a condição e continua em loop."))
engine.reiniciar_sessao(1)
exit()
```

O `1` é o id do aluno: ids diferentes são conversas separadas.

**Pergunta única** (cada comando começa uma conversa nova, porque as sessões ficam só na memória):

```sh
uv run python -c "from bot import engine; print(engine.gerar_dica(1, 'Meu while não termina, o que pode ser?'))"
```

### Configuração opcional da engine

Variáveis de ambiente lidas por `src/bot/engine.py` (defina do mesmo jeito que o `TELEGRAM_BOT_TOKEN`):

| Variável | Padrão | Para que serve |
| :- | :- | :- |
| `OLLAMA_MODEL` | `gemma3:270m` | modelo do Ollama (precisa ter feito `ollama pull` dele) |
| `OLLAMA_HOST` | `http://localhost:11434` | endereço do Ollama |
| `OLLAMA_TIMEOUT` | `120` | tempo máximo de espera da resposta, em segundos |
| `JAILBREAK_LOG` | `jailbreak_log.jsonl` | arquivo onde as tentativas de jailbreak são registradas |

### Testes e outros comandos

* Testes unitários do engine (não precisam do Ollama nem do Telegram):
  ```sh
  uv run pytest
  ```
* Bateria de diálogo T1–T7 contra o Ollama (ver `docs/CASOS_DE_TESTE_PROMPT.md`):
  ```sh
  uv run python src/tests/test_dialogo.py --model gemma3:270m
  ```
* Spike de conexão com a LLM: `uv run api-spark`
  * para testar com o Gemini: `uv sync --extra gemini`, defina `LLM_PROVIDER=gemini` e `GEMINI_API_KEY`

### Problemas comuns

* `Defina a variável de ambiente TELEGRAM_BOT_TOKEN`: o token não foi definido **neste** terminal (ele vale só para o terminal onde foi definido).
* Bot responde "Estou com dificuldade para pensar na resposta agora": o Ollama não está rodando ou o modelo não foi baixado. Veja a mensagem de erro no terminal do bot.

### Estrutura do código

* `src/bot/app.py` — interface com o Telegram (EAP 1.1)
* `src/bot/engine.py` — core lógico / engenharia de prompt (EAP 1.2), independente do Telegram
* `src/api_spark/` — spike de conexão com a LLM (Ollama por padrão, Gemini opcional)
* `src/prompts/system_prompt.py` — system prompt do Professor Agente (fonte única, usado pelo engine)
* `src/tests/test_engine.py` — testes unitários do engine
* `src/tests/test_dialogo.py` — bateria de diálogo T1–T7 contra o Ollama

## Integrate with your tools

* [Set up project integrations](https://git.juninho.com.br/evelyze/projetogps_equipeazul/-/settings/integrations)

## Collaborate with your team

* [Invite team members and collaborators](https://docs.gitlab.com/user/project/members/)
* [Create a new merge request](https://docs.gitlab.com/user/project/merge_requests/creating_merge_requests/)
* [Automatically close issues from merge requests](https://docs.gitlab.com/user/project/issues/managing_issues/#closing-issues-automatically)
* [Enable merge request approvals](https://docs.gitlab.com/user/project/merge_requests/approvals/)
* [Set auto-merge](https://docs.gitlab.com/user/project/merge_requests/auto_merge/)

## Test and Deploy

Use the built-in continuous integration in GitLab.

* [Get started with GitLab CI/CD](https://docs.gitlab.com/ci/quick_start/)
* [Analyze your code for known vulnerabilities with Static Application Security Testing (SAST)](https://docs.gitlab.com/user/application_security/sast/)
* [Deploy to Kubernetes, Amazon EC2, or Amazon ECS using Auto Deploy](https://docs.gitlab.com/topics/autodevops/requirements/)
* [Use pull-based deployments for improved Kubernetes management](https://docs.gitlab.com/user/clusters/agent/)
* [Set up protected environments](https://docs.gitlab.com/ci/environments/protected_environments/)






