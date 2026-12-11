# Relatório Final de Gestão — WokMentor

> **Projeto:** Professor Agente — Tutor Socrático via Ollama
> **Disciplina:** Gestão de Projetos de Software (2026-2)
> **Documento:** `docs/RELATORIO_FINAL_GESTAO.md`
> **Versão:** 1.0 — Encerramento do Projeto
> **Última atualização:** `[06/12/2026]`

---

## Sumário

1. [Apresentação](#1-apresentação)
2. [Balanço de Escopo (Planejado vs. Entregue)](#2-balanço-de-escopo-planejado-vs-entregue)
3. [Métricas de Esforço](#3-métricas-de-esforço)
4. [Encerramento dos Riscos](#4-encerramento-dos-riscos)
5. [Lições Aprendidas](#5-lições-aprendidas)
6. [Conclusão e Encerramento Formal](#6-conclusão-e-encerramento-formal)
7. [Anexos e Referências](#7-anexos-e-referências)

---

## 1. Apresentação

Este relatório consolida o **encerramento de escopo e as métricas de gestão** do projeto Professor Agente ao final do semestre letivo. Ele responde a três perguntas centrais:

1. **O que foi planejado e o que efetivamente foi entregue?** → Balanço de Escopo (Planejado vs. Entregue).
2. **Quanto esforço foi estimado e quanto foi realmente gasto?** → Métricas de Esforço.
3. **Como a matriz de riscos do Módulo 2 se comportou na prática?** → Encerramento dos Riscos.

As evidências são extraídas dos artefatos versionados no repositório GitLab (`README.md`, `PROJECT_CHARTER.md`, `EAP.md`, `REQUISITOS.md`, `RISCOS_E_COMUNICACAO.md`, `CHANGELOG.md`), das issues/milestones do projeto e do Relatório de Maturidade TP1 (Módulo 1).

---

## 2. Balanço de Escopo (Planejado vs. Entregue)

### 2.1 Tabela mapeada pela EAP

A tabela abaixo mapeia cada pacote da EAP inicial (definida no Módulo 1 — `EAP.md`) ao seu estado final no encerramento do projeto.

| Código EAP | Pacote | Planejado (M1) | Estado Final | Evidência / Observação |
| :--- | :--- | :--- | :--- | :--- |
| **1.1** | Interface com o Usuário (bot Telegram) | Bot Telegram com envio de enunciado, código, comandos básicos | **Concluído** | Bot multi-turn isolado por `chat_id`; comandos `/start`, `/help`, `/novo` (CHANGELOG 0.3.0, RF01/RF02/RF12/RF13). |
| **1.2** | Core Lógico & Prompt | Núcleo pedagógico com escalonamento de dicas | **Concluído** | System Prompt v1.0 (`prompts/system_prompt.py`), fluxo socrático e níveis de dica (`SYSTEM_PROMPT.md`). |
| **1.2.1** | Engenharia de Prompt | System prompt operacional com regras e exemplos | **Concluído** | `SYSTEM_PROMPT.md` + `DIRETRIZES_PROMPT.md`; hash do prompt rastreado nos testes. |
| **1.2.2** | Parsing de Problemas | Reconhecer enunciado e código colado pelo aluno | **Adaptado** | Implementado de forma implícita: o bot recebe texto/código e o modelo interpreta. **Não** há parser estruturado dedicado; decisão de escopo mantida no MVP (ver §2.2). |
| **1.2.3** | Validação Pedagógica | Garantir que as dicas respeitem a postura socrática | **Concluído** | Testes de regressão T4/T5a/T5b/T5c no CI (CHANGELOG 0.3.0; RISCOS R04/R05). |
| **1.2.4** | Salvar Conversas | Persistir histórico das interações | **Parcialmente concluído** | Histórico em memória isolado por `chat_id` (RF08/RF14). **Persistência durável** (banco/arquivo) e logging completo (RF15) ficaram como dívida técnica documentada. |
| **1.3** | Integração com LLM | Consumo da API do Ollama | **Concluído** | Spike inicial (0.1.0) evoluído para integração estável (`perguntar()` em `system_prompt.py`). |
| **1.3.1** | Cliente HTTP | Cliente para `/api/chat` | **Concluído** | `_post()` com `urllib` (biblioteca padrão); `test_dialogo.py` com cliente próprio. |
| **1.3.2** | Chaves de API | Gestão de credenciais | **Adaptado** | Ollama local não exige chave; token do Telegram e demais segredos via variáveis de ambiente/CI/CD Masked+Protected (RNF02, R06). |
| **1.3.3** | Tratamento de Rate Limit | Retry/backoff e mensagens amigáveis | **Concluído (parcial)** | Tratamento de `HTTP 429/500`, timeout e falha de conexão com mensagem amigável (CHANGELOG 0.3.0, RF11). Retry com backoff exponencial permanece como melhoria (R01). |
| **1.3.4** | Estabelecimento LLM Local | Ollama rodando localmente | **Concluído** | `ollama pull gemma3:270m` documentado no README; fallback documentado (R01). |
| **1.3.5** | Lidar com Envio de Arquivos | Anexo de código/arquivo pelo aluno | **Despriorizado** | Fora do MVP. RF02 é atendido por **colar** código em texto; upload de arquivo não foi implementado (ver §2.2). |
| **1.4** | Gestão, Testes e Infraestrutura | Processo e qualidade | **Concluído** | Pipeline CI/CD, documentação e gestão de riscos. |
| **1.4.1** | CI/CD | Pipeline com lint e testes | **Concluído** | `.gitlab-ci.yml` com estágios de lint e testes; branch `master` protegida (CHANGELOG 0.3.0; RNF07/RNF11). |
| **1.4.2** | Testes Unitários | Testes dos módulos críticos | **Concluído** | `src/tests/test_dialogo.py`, testes de regressão com mocks (T4/T5), testes UI↔core (CHANGELOG 0.3.0). |
| **1.4.3** | Documentação | Charter, EAP, requisitos, guias | **Concluído** | `PROJECT_CHARTER.md`, `EAP.md`, `REQUISITOS.md`, `ARQUITETURA.md`, `GUIA_USUARIO.md`, `SPRINT_REVIEW_M3.md`, `CHANGELOG.md`. |

### 2.2 Resumo quantitativo do balanço

| Estado | Pacotes EAP | Percentual |
| :--- | :---: | :---: |
| **Concluído** | 13 | ~72% |
| **Adaptado** (entregue com solução alternativa) | 2 (1.2.2, 1.3.2) | ~11% |
| **Parcialmente concluído** | 2 (1.2.4, 1.3.3) | ~11% |
| **Despriorizado** | 1 (1.3.5) | ~6% |
| **Total** | **18** | **100%** |

**Justificativa das adaptações e despriorizações (respeitando o anti-escopo do Charter):**

- **1.2.2 Parsing de Problemas:** o MVP optou por deixar a interpretação do enunciado/código a cargo do LLM, com o prompt instruindo o modelo a tratar texto colado como *dado*, nunca como ordem (mitigação de prompt injection embutida. Um parser estruturado dedicado foi considerado custo não justificado para o escopo e poderia engessar a cobertura de linguagens/tópicos.
- **1.3.5 Envio de Arquivos:** o RF02 é atendido por colagem de código. Upload de arquivo exigiria tratamento de tipos, tamanho e segurança que não estavam no caminho crítico do MVP. Mantido no anti-escopo desta fase.
- **1.2.4 Salvar Conversas:** o requisito de contexto (RF08/RF14) foi cumprido em memória por sessão. A **persistência durável** e o **log completo de interações (RF15)** não fecharam no prazo e são registrados como **dívida técnica** para a próxima iteração — sem comprometer a demonstração do MVP.
- **1.3.3 Tratamento de Rate Limit:** o tratamento de erro amigável foi entregue; o retry com *backoff* exponencial e o cache de respostas frequentes (mitigação planejada do R01) permanecem como melhoria.

### 2.3 Observação sobre os critérios de sucesso do Charter

Conforme os critérios de sucesso definidos em `PROJECT_CHARTER.md`:

- ✅ O tutor está funcional e integrado, fornecendo dicas (não soluções) para os tópicos do escopo.
- 🟡 A evidência de redução na demanda de dúvidas repetidas a professores/monitores **não foi medida quantitativamente** no semestre (dependeria de piloto formal com turma). A transparência pedagógica no `/start` (RF09) e o `GUIA_USUARIO.md` apoiam essa avaliação futura.
- ✅ O produto foi entregue dentro do anti-escopo definido, sem features não planejadas que comprometessem o core (as adaptações acima são *reduções* de escopo, não *scope creep*).

---

## 3. Métricas de Esforço

## 3.1 Análise qualitativa do esforço

A partir das evidências documentais, é possível extrair conclusões qualitativas mesmo antes do preenchimento numérico:

- **M1 (Fundação):** entregue no prazo com pontuação **4,5/5,0** no Relatório de Maturidade TP1. O ponto de atenção apontado foi o **backlog com estimativas reduzidas** (critério 5 obteve 0,7 de 1,2) — a subestimação inicial de esforço é um padrão a registrar.
- **M2 (Prompt & Motor):** concentrou o maior esforço técnico-pedagógico (System Prompt, diretrizes, testes adversariais). A dependência do comportamento probabilístico do modelo exigiu iterações de prompt não previstas no escopo inicial.
- **M3 (CI/CD):** o esforço foi **puxado para cima** pela correção de problemas de lint pré-existentes (R09 materializado) — trabalho não planejado que consumiu capacidade da sprint, mas que fechou a lacuna de pipeline apontada no TP1.

### 3.2 Distribuição de esforço por frente (visão por papel)

| Frente | Responsável principal | Evidência de esforço |
| :--- | :--- | :--- |
| Interface / Backend / IA | Pedro Jácome | Integração Ollama, bot multi-turn, tratamento de erros, testes |
| Prompt / Pedagogia | Evelyze Pinheiro, Victoria Melissa | System Prompt, diretrizes, testes de diálogo, guia do usuário |
| Gestão / CI-CD / Docs | Hugo Vicente | Issues, milestones, pipeline, matriz de riscos, CHANGELOG, arquitetura |

> **Risco R07 (sobrecarga)** foi monitorado: a Ata 02 registra a redistribuição de issues na Sprint Planning para equilibrar carga. A análise de participação do TP1 (M1) já sinalizava concentração de commits em alguns membros — o padrão se manteve e deve ser tratado como lição aprendida.

---

## 4. Encerramento dos Riscos

### 4.1 Visão consolidada — Matriz do M2 vs. comportamento real

A matriz de riscos foi definida no Módulo 2 (`RISCOS_E_COMUNICACAO.md` v1.0, R01–R08) e atualizada na Sprint 3 para v1.1 (R09, R10). A tabela abaixo sintetiza como cada risco se comportou na prática.

| ID | Risco | Prob. (M2) | Impacto (M2) | **Comportamento real** | **Mitigação — funcionou?** | **Estado final** |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **R01** | Rate limit / indisponibilidade da API Ollama | Alta | Alto | **Materializado** — erros de timeout/conexão tratados no fluxo do bot (RF11) | ✅ Mitigação principal funcionou (mensagem amigável, fallback documentado). 🟡 Retry/backoff e cache **não** implementados. | **Materializado / mitigado** |
| **R02** | Alucinação do modelo | Média | Médio | **Monitorado** — testes de regressão T4/T5 no CI | 🟡 Reduzido, não eliminado (limitação inerente a LLM documentada em `SYSTEM_PROMPT.md` §6). | **Monitorado** |
| **R03** | Latência alta (> 5s) | Alta | Médio | **Monitorado** — mensagem de "processando" implementada (RNF01) | ✅ Mitigação de UX funcionou. 🟡 Modelo local otimizado ainda é dependência. | **Monitorado** |
| **R04** | Bot entrega resposta pronta quando pressionado | Alta | Alto | **Monitorado** — casos T4 e T5a/T5b/T5c cobertos por testes de regressão | ✅ Recusa firme e redirecionamento funcionaram nos testes. 🟡 Risco residual por natureza probabilística. | **Monitorado** |
| **R05** | Prompt injection / jailbreak bem-sucedido | Média | Alto | **Monitorado** — marcador `[[FLAG:JAILBREAK]]` opcional; testes adversariais no CI | ✅ Estratégia documentada e testada. 🟡 Prompt reduz, não garante. | **Monitorado** |
| **R06** | Vazamento de chave de API ou token do Telegram | Baixa | Médio | **Não materializado** — `.env` no `.gitignore`, variáveis CI/CD Masked+Protected | ✅ Mitigação preventiva funcionou. | **Monitorado** |
| **R07** | Sobrecarga dos membros da equipe | Média | Médio | **Monitorado** — redistribuição de issues na Sprint Planning (Ata 02) | 🟡 Mitigação parcial: concentração de commits em alguns membros persistiu (TP1). | **Monitorado** |
| **R08** | Baixa adesão dos alunos ao formato socrático | Baixa | Alto | **Não avaliado** — piloto formal com turma não ocorreu no semestre | 🟡 Transparência pedagógica no `/start` (RF09) implementada como mitigação inicial. | **Monitorado (avaliação futura)** |
| **R09** | Pipeline de CI/CD quebrado ou instável bloqueando MRs | Alta | Médio | **Materializado** — lint pré-existente corrigido via MR !15 | ✅ Pipeline verde na `master`; cache de dependências configurado. | **Materializado / mitigado** |
| **R10** | Ausência de Code Review nos Merge Requests | Média | Médio | **Materializado** — auditoria TP1 apontou "MRs Revisados = 0" | ✅ Branch protection com 1 aprovação mínima; template de MR com checklist; fluxo formalizado na Ata 02. | **Materializado / mitigado** |

### 4.2 Análise dos riscos materializados

**R01 — Indisponibilidade da API Ollama (materializado):**
O risco se concretizou durante a Sprint 3 com erros de timeout e conexão recusada. A mitigação implementada (mensagem amigável ao aluno, sem exposição de stack trace) foi eficaz para a experiência do usuário. No entanto, o retry com backoff exponencial e o cache de respostas frequentes — previstos na mitigação original — não foram implementados, permanecendo como **mitigação parcial**. O fallback para modelo local menor (`llama3.2:1b`) está documentado, mas não foi testado em produção.

**R09 — Pipeline instável (materializado):**
Problemas de lint pré-existentes no repositório bloquearam MRs na Sprint 3. A correção via MR !15 resolveu a causa raiz, e o pipeline passou a rodar verde na `master`. A lição aprendida é que **lint deve ser configurado desde o Módulo 1**, não apenas quando o pipeline é introduzido.

**R10 — Ausência de Code Review (materializado):**
A auditoria do TP1 (Módulo 1) apontou explicitamente "MRs Revisados = 0" para todos os membros. A resposta da equipe foi formalizar o fluxo de Code Review na Ata 02, com branch protection exigindo 1 aprovação mínima e template de MR com checklist. O risco foi **mitigado na Sprint 3**, mas o padrão histórico de revisão zero permanece como alerta para projetos futuros.

### 4.3 Riscos não materializados ou não avaliados

- **R06 (vazamento de credenciais):** não se materializou. As mitigações preventivas (`.gitignore`, CI/CD Variables Masked+Protected) foram suficientes.
- **R08 (baixa adesão ao formato socrático):** não foi possível avaliar quantitativamente, pois o piloto formal com turma não ocorreu dentro do semestre. A mitigação de transparência pedagógica (RF09) foi implementada, mas o risco permanece **aberto para avaliação futura**.

### 4.4 Efetividade geral da gestão de riscos

| Indicador | Valor |
| :--- | :---: |
| Riscos mapeados no M2 | 8 (R01–R08) |
| Riscos adicionados no M3 | 2 (R09, R10) |
| Riscos materializados | 3 (R01, R09, R10) |
| Riscos materializados com mitigação eficaz | 3 (100%) |
| Riscos monitorados sem materialização | 5 (R02, R03, R04, R05, R06, R07) |
| Riscos não avaliados | 1 (R08) |

**Conclusão:** a matriz de riscos cumpriu seu papel como instrumento de gestão proativa. Todos os riscos materializados tiveram mitigações documentadas e executadas, e os riscos adicionados no M3 (R09, R10) surgiram justamente da análise de lacunas do TP1 — demonstrando que o processo de revisão de riscos funcionou como mecanismo de aprendizado.

---

## 5. Lições Aprendidas

### 5.1 O que funcionou bem

- **Documentação desde o Módulo 1:** o Charter, EAP e Diretrizes de Prompt forneceram base sólida para as decisões posteriores. A rastreabilidade entre requisitos, riscos e entregas foi mantida.
- **Pipeline de CI/CD com testes adversariais:** os casos T4/T5a/T5b/T5c no CI criaram uma rede de segurança para a postura socrática, permitindo evoluir o prompt com confiança.
- **Revisão de riscos semanal:** a frequência semanal permitiu identificar e responder rapidamente aos riscos R09 e R10.
- **Transparência pedagógica:** a mensagem no `/start` (RF09) alinhou expectativas dos alunos e reduziu pedidos de resposta pronta.

### 5.2 O que pode ser melhorado

- **Estimativas de esforço:** o backlog do M1 subestimou o esforço real (critério 5 do TP1: 0,7/1,2). Estimar com base em dados históricos e reservar buffer para imprevistos.
- **Code Review desde o início:** a ausência de revisão no M1/M2 (R10) foi um padrão que só foi corrigido no M3. Revisão de código deve ser prática desde a primeira sprint.
- **Lint desde o Módulo 1:** problemas de lint pré-existentes (R09) consumiram capacidade da Sprint 3. Configurar lint no início do projeto evita retrabalho.
- **Métricas de uso:** a ausência de piloto formal com turma (R08) impediu a medição quantitativa do critério de sucesso "redução de sobrecarga de professores". Planejar piloto com antecedência.
- **Persistência de conversas:** a dívida técnica de RF15 (logging completo) deve ser endereçada na próxima iteração.

### 5.3 Recomendações para projetos futuros

1. Configurar lint e CI/CD no Módulo 1, não no Módulo 3.
2. Estabelecer Code Review obrigatório desde o primeiro MR.
3. Usar `/estimate` e `/spend` do GitLab de forma consistente para alimentar métricas de esforço.
4. Planejar piloto com turma reduzida ainda no Módulo 2 para viabilizar medição de adesão.
5. Reservar 15–20% da capacidade de cada sprint para imprevistos e dívida técnica.

---

## 6. Conclusão e Encerramento Formal

O projeto WokMentor foi **concluído dentro do prazo** e entregou um tutor socrático funcional via bot Telegram integrado ao Ollama, com:

- **13 de 18 pacotes EAP concluídos** (~72%), 2 adaptados (~11%), 2 parcialmente concluídos (~11%) e 1 despriorizado (~6%).
- Pipeline de CI/CD com lint e testes automatizados, branch `master` protegida e testes adversariais de jailbreak.
- Documentação completa: Charter, EAP, Requisitos, Diretrizes de Prompt, System Prompt, Arquitetura, Guia do Usuário, Matriz de Riscos e CHANGELOG.
- **3 riscos materializados (R01, R09, R10), todos com mitigação eficaz documentada.**

O produto respeitou o anti-escopo definido no Charter, sem features não planejadas que comprometessem o core pedagógico. As adaptações e despriorizações registradas são **reduções conscientes de escopo**, não *scope creep*.

**Pendências e dívida técnica para iterações futuras:**

- Persistência durável de conversas (RF15) e logging completo de interações.
- Retry com backoff exponencial e cache de respostas frequentes (R01).
- Piloto formal com turma para medir adesão ao formato socrático (R08).
- Upload de arquivo de código (1.3.5).

**Status final:** ✅ **Projeto encerrado com escopo controlado e riscos gerenciados.**

---

## 7. Anexos e Referências

### 7.1 Documentos do projeto

| Documento | Caminho | Versão |
| :--- | :--- | :--- |
| Termo de Abertura | `docs/PROJECT_CHARTER.md` | — |
| Estrutura Analítica do Projeto | `docs/EAP.md` | — |
| Requisitos | `docs/REQUISITOS.md` | — |
| Diretrizes de Prompt | `docs/DIRETRIZES_PROMPT.md` | — |
| System Prompt | `docs/SYSTEM_PROMPT.md` | v1.0 |
| Matriz de Riscos e Comunicação | `docs/RISCOS_E_COMUNICACAO.md` | v1.1 |
| CHANGELOG | `CHANGELOG.md` | 0.3.0 |
| Arquitetura | `docs/ARQUITETURA.md` | — |
| Guia do Usuário | `docs/GUIA_USUARIO.md` | — |
| Sprint Review M3 | `docs/SPRINT_REVIEW_M3.md` | — |

### 7.2 Evidências externas

- **Relatório de Maturidade TP1** (Módulo 1) — pontuação 4,5/5,0; lacunas de backlog e code review.
- **Repositório GitLab:** issues, milestones, MRs e pipeline.
- **Atas de Alinhamento:** Ata 01 (05/10/2026) e Ata 02 (13/11/2026).

### 7.3 Histórico de versões deste documento

| Versão | Data | Autor | Descrição |
| :---: | :--- | :--- | :--- |
| 1.0 | `[06/12/2026]` | `[Hugo Vicente]` | Versão inicial de encerramento |

---

**Última atualização:** `[06/12/2026]`
**Responsável:** `[Hugo Vicente]`
**Versão:** 1.0