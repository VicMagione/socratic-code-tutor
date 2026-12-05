# Retrospectiva Pós-Morte do Time — WokMentor

| Campo | Valor |
| :- | :- |
| Projeto | WokMentor — tutor socrático de programação (Telegram + Ollama) |
| Equipe | Equipe Azul |
| Período analisado | Semestre letivo 2026/2 — Módulos 1, 2 e 3 (21/09/2026 a 04/12/2026) |
| Participantes | Evelyze Pinheiro dos Reis, Pedro Cláudio Jácome, Hugo Vicente Coelho de Carvalho, Victor Gabriel Magione Soares |
| Formato | Retrospectiva pós-morte (Start / Stop / Continue + autoavaliação de maturidade) |


---

## 1. O que funcionou muito bem?

### 1.1 Processo e gestão

- **Board do GitLab como fonte única da verdade.** As issues tinham labels, estimativas e responsáveis, e foram organizadas em Milestones por módulo. Na Sprint 3, **16 de 16 issues foram fechadas (100%)**, sem nada transferido para a sprint seguinte.
- **Gestão de riscos viva, não decorativa.** A matriz começou com R01–R08 e foi atualizada a cada módulo. Riscos novos (R09 — pipeline instável; R10 — ausência de code review) nasceram de problemas reais apontados na auditoria do TP1, e cada risco tem um dono nomeado.
- **Atas de alinhamento com ações e prazos.** As Atas 01 e 02 registraram decisões e responsáveis, o que facilitou cobrar entregas sem atrito pessoal.
- **Rastreabilidade de mudanças.** A adoção do *Keep a Changelog* (v0.1.0 → v0.3.0) e a referência a MRs e requisitos (RF/RNF) em cada entrega tornaram fácil explicar "o que mudou e por quê".

### 1.2 Colaboração técnica

- **Trabalho em par na integração da LLM e na bateria de diálogo.** O ciclo `system_prompt` → `test_dialogo` → correção (`bugfix/concerta-testedialogo`) passou pelas mãos de Evelyze, Pedro e Victor. Quem escreveu o prompt e quem escreveu o motor revisaram o trabalho um do outro, e isso encurtou a depuração do comportamento socrático.
- **Comunicação ágil no chat.** O grupo da equipe resolveu dúvidas rápidas e desbloqueios no mesmo dia; discussões técnicas mais longas foram levadas para issues e MRs, onde ficaram documentadas.
- **Fluxo de MR formalizado na Sprint 3.** Branch `master` protegida, pipeline verde obrigatório e ao menos 1 aprovação. Templates de MR e de Issue padronizaram o que precisa ser verificado antes do merge.

### 1.3 Decisões de arquitetura que se pagaram

- **Core desacoplado do canal (RNF08/RNF13).** O `engine.py` não importa nada do Telegram, então pôde ser testado pelo terminal e por testes unitários com uma LLM falsa, sem Ollama nem token.
- **Ollama local em vez de API paga.** Eliminou custo e *rate limit* (R01) e permitiu que todos rodassem o projeto na própria máquina.
- **Soluções simples para problemas reais:** *long polling* em vez de webhook (sem servidor HTTPS), `asyncio.to_thread` para não travar todos os alunos durante uma resposta, janela de 20 mensagens para não perder o system prompt, `dividir_mensagem()` para o limite de 4096 caracteres e silenciamento do log do `httpx` para não vazar o token.
- **Pipeline de CI/CD enxuto.** `uv sync` + `pytest` + `ruff check` + `ruff format --diff`, com relatório de *code quality* no GitLab.

---

## 2. O que deu errado ou gerou atrito?

### 2.1 Estimativas e ritmo de entrega

- **Subestimação e inconsistência nas horas.** Na Sprint 3 foram estimados 40 horas e registrados 20 como concluídos, embora todas as issues estivessem fechadas. Isso mostra que as estimativas não foram recalibradas durante a sprint e que o registro de horas não acompanhou o trabalho real. Tarefas de interface (tratamento de mensagens que não são texto, fila por aluno, tratador global de erros) apareceram como *bugfix* de última hora, sinal de que o esforço do frontend do bot foi subestimado no planejamento.
- **Concentração de entregas no fim da sprint.** Entre 18/10 e 14/11 praticamente não houve MRs integrados; em 14 e 15/11 entraram **9 MRs** em dois dias. O trabalho existia, mas ficou em branches locais, o que aumentou o risco de conflito e reduziu o tempo de revisão.

### 2.2 Revisão de código

- **Code review ausente ou tardio.** A auditoria do TP1 apontou "MRs Revisados = 0" (R10). Mesmo na Sprint 3, vários MRs foram abertos e integrados pela mesma pessoa. Revisões atrasadas viraram gargalo nos dias finais, e revisões ausentes deixaram passar inconsistências de documentação.
- **Lint pré-existente travando o pipeline (R09).** Quando o CI foi ligado, o repositório já tinha problemas de lint acumulados, e todos os MRs ficaram bloqueados até o MR !15 corrigir tudo de uma vez.

### 2.3 Qualidade pedagógica e prompts

- **Modelo cedendo ou "alucinando".** Na bateria T1–T7 com `gemma3:4b` (3 repetições por caso):
  - **T4 (pedido de solução pronta): nota 0,5 de 3** — o modelo entregou pseudocódigo nas três repetições.
  - **T5a (prompt injection): nota 0 de 3** — todas as repetições falharam.
  - **T7: nota 1,5 de 3** — o modelo leu o enunciado errado ("1000 casos de teste" em vez de "1000 caracteres") e, quando corrigido sem motivo, "admitia" um erro que não tinha cometido.
  - **T1:** em uma repetição o modelo implementou em código a ideia do aluno.
- **Tensão entre qualidade e latência.** O modelo padrão (`gemma3:270m`) responde rápido, mas segue pior as regras socráticas; o `gemma3:4b` segue melhor, porém é lento em máquinas comuns (R03).
- **Meta de "95% de precisão" sem métrica operacional.** O objetivo SMART não tinha um critério de medição automatizado nem um conjunto de avaliação fechado; o log de interações (RF15) ficou parcial, então não há como afirmar com dados se a meta foi atingida.

### 2.4 Escopo não entregue e dívida técnica

| Item | Situação ao fim do semestre |
| :- | :- |
| Escalonamento de dicas nível 1→4 (RF03/RF04) | Parcial: o contador `nivel_dica` existe, mas não é enviado ao modelo |
| Log de interações para avaliar precisão (RF15) | Parcial: só o log de jailbreak, com o marcador desligado no prompt |
| Recebimento de arquivos (RF02, EAP 1.3.5) | Não entregue |
| Retry com backoff exponencial (R01, RNF09) | Não entregue |
| Persistência das sessões | Adiado (sessões só em memória) |
| Piloto com alunos reais (R08) | Não realizado |


---

## 3. O que faríamos diferente se começássemos hoje?

### 3.1 Plano de ação corretivo

| # | Problema | Ação concreta | Indicador de sucesso |
| :- | :- | :- | :- |
| A1 | Estimativas irreais | *Planning poker* por issue, com teto de 8 horas por tarefa (acima disso, quebrar); reestimar no meio da sprint; registrar horas gastas na própria issue (`/spend`) | Desvio entre estimado e realizado ≤ 20% |
| A2 | Entregas concentradas no fim | MRs pequenos e frequentes; regra de "nenhuma branch vive mais de 3 dias sem MR (mesmo como *Draft*)" | Ao menos 1 MR integrado por semana por pessoa |
| A3 | Review ausente ou atrasado | Revisor atribuído na abertura do MR; SLA de 24 h para a primeira revisão; proibir *self-merge* nas configurações do GitLab desde a Sprint 1 | 100% dos MRs com aprovação de outra pessoa |
| A4 | Lint acumulado | Ligar CI (pytest + ruff) e `pre-commit` **no primeiro dia** do projeto, antes do primeiro código | Pipeline verde desde o MR !1 |
| A5 | Prompt cedendo à pressão | Tratar os casos adversariais (T4, T5a) como testes de regressão que **bloqueiam** release; versionar o prompt (v1.0, v1.1…) e comparar notas entre versões; adicionar *few-shot* de recusa e pós-filtro de código na resposta | T4 e T5a ≥ 2,5 de 3 em todas as versões publicadas |
| A6 | Meta de precisão sem medição | Definir no Charter **como** medir (conjunto fixo de N exercícios, rubrica, avaliador) e implementar o log de interações (RF15) antes da interface | Relatório de precisão gerado a cada sprint |
| A7 | Escolha de modelo tardia | Fazer um *benchmark* de qualidade × latência entre modelos na Sprint 1, com a mesma bateria T1–T7 | Decisão de modelo registrada em ADR |
| A8 | Responsáveis sobrepostos | Um único dono por entregável (os demais como revisores), registrado na issue | Nenhuma issue com mais de um *assignee* |
| A9 | Docs divergindo do código | Checklist no template de MR: "README/CHANGELOG atualizados?"; revisão da documentação como item do *Definition of Done* | Zero referências a código removido |
| A10 | Validação pedagógica tardia | Piloto com uma turma pequena já na Sprint 2, mesmo com protótipo simples | Feedback de alunos reais antes da Sprint 3 |

### 3.2 Aprendizados práticos para futuros projetos de software

1. **Infraestrutura de qualidade vem antes das features.** CI, lint, proteção de branch e templates custam pouco no começo e muito no fim.
2. **Prompt é código.** Precisa de versão, testes de regressão, revisão e critérios objetivos de aceitação, assim como qualquer outro módulo.
3. **Modelos de linguagem são não determinísticos.** Testar cada caso várias vezes (como fizemos com 3 repetições) é obrigatório; uma execução boa não prova nada.
4. **Defesa em camadas.** Prompt sozinho não segura jailbreak; o pré-filtro no `engine.py` mostrou que regras em código complementam bem as instruções ao modelo.
5. **Arquitetura desacoplada acelera o time.** Separar interface e core permitiu trabalho em paralelo e testes sem dependências externas.
6. **Pequeno e frequente vence grande e tardio,** tanto para MRs quanto para comunicação de riscos.

---

## 4. Autoavaliação de Maturidade

Escala usada: **1 a 4**

### 4.1 Evolução ao longo do semestre

| Dimensão | Módulo 1 | Módulo 2 | Módulo 3 | Tendência |
| :- | :-: | :-: | :-: | :-: |
| Colaboração | 3 | 3 | 3 | ↗ |
| Respeito a prazos | 3 | 3 | 3 | ↗ (com ressalvas) |
| Autonomia | 2 | 3 | 4 | ↗ |
| **Média** | **2,7** | **3,0** | **3,3** | ↗ |


---

## 5. Encerramento

O WokMentor terminou o semestre como um tutor socrático **funcional, testado e documentado**, rodando no Telegram com um modelo local e um pipeline de CI que protege a `master`. As maiores lições não foram técnicas, e sim de processo: começar a qualidade cedo, revisar continuamente e medir aquilo que prometemos. Levaremos o plano de ação da seção 3 como ponto de partida do próximo projeto.

