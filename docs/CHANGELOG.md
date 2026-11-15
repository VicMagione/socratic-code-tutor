# Changelog

Todas as mudanças relevantes deste projeto são documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).

### Adicionado
- Documento `docs/RISCOS_E_COMUNICACAO.md` atualizado para a Sprint 3 (v1.1), com riscos R09 (pipeline instável) e R10 (ausência de Code Review), Ata 02 de alinhamento e fluxo formal de Code Review.
- Documento `CHANGELOG.md` para registro rastreável de mudanças de escopo e arquitetura.

## [0.3.0] - 2026-11-15 — Sprint 3 (Módulo 3)

### Adicionado
- Pipeline de CI/CD no GitLab (`.gitlab-ci.yml`) com estágios de **lint** e **testes automatizados**, executado a cada Merge Request (MR !15).
- Diretório `src/tests/` com `test_dialogo.py` para validação do motor de diálogo (conexão com Ollama, carregamento do System Prompt, resposta socrática, recusa a solução pronta e manutenção de contexto).
- Testes de regressão do comportamento socrático com mocks, cobrindo os casos T4 (pedido de solução pronta) e T5a/T5b/T5c (prompt injection, jailbreak e autoridade falsa), sem dependência de rede.
- Testes de integração da interface com o backend (UI ↔ core), mockando o handler do Telegram.
- Documentação de arquitetura em `docs/ARQUITETURA.md`, com diagrama Mermaid do fluxo Usuário → Interface → Backend → Prompt → LLM → Resposta.
- Guia do usuário em `docs/GUIA_USUARIO.md` com comandos, exemplos de perguntas pedagógicas e limites conhecidos.
- Registro de fechamento da Sprint em `docs/SPRINT_REVIEW_M3.md` (planejado vs. entregue, métricas e impedimentos).
- Templates de Merge Request e Issue em `.gitlab/merge_request_templates/` e `.gitlab/issue_templates/`.
- Comandos `/start`, `/help` e `/novo` no bot Telegram, com mensagem de transparência pedagógica e reset de sessão.

### Alterado
- Bot Telegram integrado ao `system_prompt.py` com manutenção de histórico multi-turn isolado por `chat_id`.
- `docs/RISCOS_E_COMUNICACAO.md` promovido de v1.0 para v1.1: riscos R01 e R09 marcados como materializados/mitigados; R10 adicionado; Ata 02 registrada.
- Branch `master` protegida contra commits diretos, com exigência de pipeline verde e ao menos 1 aprovação em MRs.

### Corrigido
- Problemas de lint pré-existentes no repositório, corrigidos no MR !15.
- Tratamento de falhas de comunicação com o Ollama (timeout, `HTTP 429`, `HTTP 500`) com mensagem amigável ao aluno, sem exposição de stack trace.
- Mensagem de "processando" exibida quando a resposta do LLM ultrapassa 5 segundos (RNF01).

### Segurança
- Chaves de API e token do Telegram passam a ser fornecidas exclusivamente via variáveis de ambiente, com uso de CI/CD Variables (Masked e Protected).
- `.env` incluído no `.gitignore`; artefatos de execução de testes (`src/tests/resultados/`) ignorados.

## [0.2.0] - 2026-10-19 — Sprint 2 (Módulo 2)

### Adicionado
- Documento `SYSTEM_PROMPT.md` com a especificação operacional do Professor Agente: persona, fluxo socrático, política de ajuda graduada, pistas em camadas, tratamento de jailbreak e limitações conhecidas.
- Módulo `prompts/system_prompt.py` com o System Prompt v1.0, função `montar_mensagens()` para histórico multi-turn e chat de terminal integrado ao Ollama.
- Script `tests/test_dialogo.py` para execução dos casos de teste T1–T7 contra modelo local do Ollama, com triagem automática de sinais e log em `tests/resultados/`.
- Documento `docs/RISCOS_E_COMUNICACAO.md` v1.0 com matriz de riscos R01–R08, canais de comunicação, frequência de reuniões e Ata 01.
- Documento `docs/REQUISITOS.md` com requisitos funcionais (RF01–RF16) e não funcionais (RNF01–RNF14), incluindo rastreabilidade com o anti-escopo.
- Primeiro Merge Request integrado (spike de conexão com a API do Ollama).

### Alterado
- Estrutura do repositório reorganizada para refletir a EAP: separação entre `prompts/`, `tests/` e `docs/`.

## [0.1.0] - 2026-09-21 — Sprint 1 (Módulo 1)

### Adicionado
- `README.md` com identidade do projeto (WokMentor), integrantes, papéis e stack tecnológica (Python, Ollama, bot Telegram).
- `docs/PROJECT_CHARTER.md` com justificativa, ideologia socrática, objetivos SMART, fronteiras de escopo (dentro/fora) e riscos iniciais.
- `docs/EAP.md` com a Estrutura Analítica do Projeto (decomposição hierárquica com numeração).
- `docs/DIRETRIZES_PROMPT.md` com a postura pedagógica inegociável, comportamentos aceitáveis/proibidos, níveis de dica e exemplos de diálogo.
- Backlog inicial no GitLab: 4 Milestones, issues com labels e estimativas, e spike técnico de consumo da API do Ollama integrado via Merge Request.
- Script inicial de consumo da API do Ollama (`chat(model='gemma3:270m', ...)`), base do spike técnico.

### Segurança
- Configuração inicial de `.gitignore` para evitar versionamento de credenciais.

---

## Convenções de versionamento

- **Major (`X.0.0`):** mudanças incompatíveis na arquitetura ou no contrato pedagógico do bot.
- **Minor (`0.X.0`):** novas funcionalidades compatíveis (ex.: novo comando, novo estágio de CI).
- **Patch (`0.0.X`):** correções de bug, ajustes de lint ou documentação.

## Como manter este arquivo

1. Toda mudança significativa de escopo ou arquitetura deve ser registrada aqui **no mesmo MR** que a introduz.
2. Use as categorias do Keep a Changelog: `Adicionado`, `Alterado`, `Descontinuado`, `Removido`, `Corrigido`, `Segurança`.
3. Ao fechar uma Sprint/Milestone, mova as entradas de `[Não lançado]` para uma nova seção versionada com a data de fechamento.
4. Referencie o MR ou issue quando útil (ex.: `(MR !15)`, `(#12)`).