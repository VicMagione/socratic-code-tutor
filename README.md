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

* instale [uv](https://docs.astral.sh/uv/getting-started/installation/)  e [Ollama](https://docs.ollama.com/quickstart) 
* clone o repositório
* entre no diretório do projeto e execute `uv sync`
* com o serviço ollama rodando, execute `ollama pull gemma3:270m`
* é só isso! para executar o teste de API use `uv run api-spark`
  * para testar com o Gemini: `uv sync --extra gemini`, defina `LLM_PROVIDER=gemini` e `GEMINI_API_KEY`
* para rodar o bot do Telegram: defina `TELEGRAM_BOT_TOKEN` (pegar no @BotFather) e execute `uv run wokmentor`
* para rodar os testes: `uv run pytest`

### Estrutura do código

* `src/bot/app.py` — interface com o Telegram (EAP 1.1)
* `src/bot/engine.py` — core lógico / engenharia de prompt (EAP 1.2), independente do Telegram
* `src/api_spark/` — spike de conexão com a LLM (Ollama por padrão, Gemini opcional)
* `src/tests/` — testes unitários do core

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






