# Requisitos de Engenharia — WokMentor

## 1. Introdução

Este documento especifica os Requisitos Funcionais (RF) e Requisitos Não Funcionais (RNF) do **WokMentor**, tutor socrático via API do Gemini para apoio a estudantes de disciplinas de programação, integrado ao Telegram. Os requisitos aqui listados derivam diretamente do Termo de Abertura do Projeto (`PROJECT_CHARTER.md`), da Ideologia do Chatbot (`DIRETRIZES_PROMPT.md`) e da Estrutura Analítica do Projeto (`EAP.md`), garantindo rastreabilidade entre o escopo definido e o que será construído e testado.

**Convenção de prioridade:** Alta (indispensável para o MVP / meta SMART do projeto), Média (necessária para uma boa experiência, mas não bloqueante), Baixa (desejável, pode ficar para uma iteração futura).

## 2. Requisitos Funcionais (RF)

| ID | Descrição | Prioridade | Pacote EAP relacionado |
| :--- | :--- | :--- | :--- |
| RF01 | O sistema deve permitir que o aluno envie, via Telegram, o enunciado de um problema de programação ou uma dúvida sobre um trecho de código. | Alta | 1.1 |
| RF02 | O sistema deve permitir que o aluno cole ou anexe o código-fonte (ou trecho) relacionado ao erro ou à dúvida relatada. | Alta | 1.1 |
| RF03 | O sistema deve oferecer dicas pedagógicas em múltiplos níveis de escalonamento: **Nível 1** — pergunta reflexiva; **Nível 2** — indicação da região/trecho do código onde está o problema; **Nível 3** — sugestão de um conceito teórico a ser revisado. | Alta | 1.2 |
| RF04 | O sistema deve permitir que o aluno solicite explicitamente a próxima dica (escalonamento), avançando gradualmente do Nível 1 ao Nível 3, sem pular etapas. | Alta | 1.2 |
| RF05 | O sistema não deve, em nenhuma hipótese, fornecer o código-solução completo ou a resposta pronta ao exercício, mesmo mediante insistência do aluno. | Alta | 1.2 |
| RF06 | Ao identificar um pedido explícito de "resposta pronta" ou código completo, o sistema deve recusar de forma educada e firme, redirecionando o aluno com uma pergunta sobre seu raciocínio (conforme Exemplo 3 de `DIRETRIZES_PROMPT.md`). | Alta | 1.2 |
| RF07 | O sistema deve adaptar a profundidade e o vocabulário da dica ao tópico do exercício, cobrindo desde lógica elementar (variáveis, condicionais, laços, funções) até estruturas mais avançadas (ex.: grafos, complexidade de algoritmos). | Alta | 1.2 |
| RF08 | O sistema deve manter o contexto da conversa dentro de uma mesma sessão de dúvida, permitindo um diálogo investigativo com múltiplas trocas de mensagens sobre o mesmo problema. | Alta | 1.2 |
| RF09 | O sistema deve informar de forma transparente ao aluno, no início da interação, que atua como tutor socrático e não fornecerá respostas diretas (transparência pedagógica). | Média | 1.2 |
| RF10 | O sistema deve integrar-se com a API do Gemini para geração das respostas e dicas pedagógicas. | Alta | 1.3 |
| RF11 | O sistema deve tratar falhas de comunicação com a API do LLM (timeout, limite de requisições, indisponibilidade) e informar o aluno de maneira amigável quando não for possível responder no momento. | Alta | 1.3 |
| RF12 | O sistema deve oferecer comandos básicos de utilização no Telegram (ex.: `/start`, `/help`) explicando o funcionamento do tutor. | Média | 1.1 |
| RF13 | O sistema deve oferecer um comando para encerrar ou reiniciar a sessão de dúvida atual (ex.: `/novo` ou `/reset`), permitindo ao aluno iniciar um novo atendimento do zero. | Média | 1.1 |
| RF14 | O sistema deve suportar múltiplos alunos utilizando o bot simultaneamente, mantendo o histórico e o contexto de cada conversa de forma isolada por usuário. | Alta | 1.2 |
| RF15 | O sistema deve registrar (log) cada interação — pergunta do aluno, nível de dica fornecido e resposta gerada — para permitir avaliação posterior da precisão pedagógica das dicas. | Alta | 1.4 |
| RF16 | O sistema deve, na versão inicial (MVP), oferecer suporte pleno a pelo menos uma linguagem de programação (Python), podendo reconhecer o código enviado nessa linguagem. | Alta | 1.2 |

## 3. Requisitos Não Funcionais (RNF)

| ID | Categoria | Descrição | Prioridade | Pacote EAP relacionado |
| :--- | :--- | :--- | :--- | :--- |
| RNF01 | Desempenho | O bot deve responder ao aluno em até 5 segundos em condições normais de operação; caso a latência da API do LLM ultrapasse esse limite, o sistema deve exibir uma mensagem de "processando" ao invés de deixar o aluno sem retorno. | Alta | 1.3 |
| RNF02 | Segurança | Chaves de API e demais credenciais sensíveis nunca devem ser versionadas em texto aberto no repositório; devem ser fornecidas exclusivamente via variáveis de ambiente configuradas no GitLab CI/CD (ex.: CI/CD Variables protegidas). | Alta | 1.4 |
| RNF03 | Qualidade Pedagógica | As dicas geradas devem manter precisão pedagógica mínima de 95%, conforme meta SMART definida no Termo de Abertura, avaliada por revisão qualitativa periódica da equipe. | Alta | 1.2 |
| RNF04 | Disponibilidade | O sistema deve permanecer disponível durante o período letivo, com atenção especial aos horários de maior uso (períodos de aula e estudo dos alunos). | Média | 1.3 |
| RNF05 | Manutenibilidade | O código-fonte deve seguir um padrão de estilo consistente (ex.: PEP8 para Python) e ser submetido a lint automatizado no pipeline de CI/CD antes de qualquer merge. | Média | 1.4 |
| RNF06 | Confiabilidade / Testabilidade | O sistema deve possuir testes automatizados (unitários) para os módulos críticos — parsing da entrada do aluno, integração com a API do LLM e lógica de escalonamento de dicas — executados a cada Merge Request. | Alta | 1.4 |
| RNF07 | Processo / CI-CD | O pipeline de CI/CD deve impedir o merge de código para a branch principal (`main`/`master`) caso os testes automatizados ou o lint falhem. | Alta | 1.4 |
| RNF08 | Arquitetura / Modularidade | O sistema deve ser organizado em camadas desacopladas — interface (Telegram), core lógico/engenharia de prompt e integração com o LLM — de modo que cada camada possa ser testada e evoluída de forma independente. | Alta | 1.1 / 1.2 / 1.3 |
| RNF09 | Robustez | O sistema deve tratar adequadamente limites de taxa (rate limits) e erros de política da API do Gemini, evitando bloqueios abruptos e informando o aluno quando o limite for atingido. | Alta | 1.3 |
| RNF10 | Privacidade | Os logs de uso e de erro não devem armazenar dados pessoais desnecessários do aluno (ex.: sem persistir credenciais ou identificadores sensíveis além do necessário para o funcionamento e a avaliação do tutor). | Média | 1.4 |
| RNF11 | Processo / Versionamento | Todo código e documentação do projeto devem estar versionados em repositório Git (GitLab), com Merge Requests revisados por ao menos um outro integrante da equipe antes do merge. | Alta | 1.4 |
| RNF12 | Usabilidade | A interação via Telegram deve ser fluida em dispositivos móveis, já que este é o canal principal de acesso dos alunos. | Média | 1.1 |
| RNF13 | Portabilidade | A lógica do tutor deve ser minimamente acoplada ao canal Telegram, de modo a viabilizar, em iterações futuras, a extensão para outros canais (ex.: Discord, Web) sem reescrita do core pedagógico. | Baixa | 1.1 / 1.2 |
| RNF14 | Compatibilidade | O sistema deve manter compatibilidade com uma versão estável do Python (ex.: 3.11+), com dependências gerenciadas via arquivo `requirements.txt` versionado no repositório. | Média | 1.4 |

## 4. Rastreabilidade com o Escopo (Anti-Escopo)

Os requisitos acima respeitam explicitamente as fronteiras definidas em `PROJECT_CHARTER.md`:

- Não há requisito que preveja a construção de um juiz online próprio (execução automática de código) — RF01/RF02 assumem que o enunciado/código chega por texto colado pelo aluno.
- Não há requisito de suporte a múltiplas linguagens exóticas — RF16 limita o MVP a uma linguagem didática (Python).
- Não há requisito de gamificação, ranking ou features sociais.
- RF05/RF06 existem justamente para impedir, por definição de requisito, que o assistente "vaze" a resposta pronta — mitigando o risco pedagógico citado no Termo de Abertura.

## 5. Critérios de Aceite (resumo)

Um requisito funcional é considerado atendido quando validado por teste manual ou automatizado que reproduza o cenário descrito (ex.: RF06 é validado enviando ao bot um pedido direto de código-solução e verificando que a resposta é uma recusa + pergunta reflexiva, nunca um código). Requisitos não funcionais de desempenho e segurança (RNF01, RNF02, RNF07) devem ser verificados no pipeline de CI/CD e/ou por medição de tempo de resposta em ambiente de homologação antes de cada release.