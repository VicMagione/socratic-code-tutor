# Termo de Abertura do Projeto (Aulas 1 e 2)

## Justificativa do Projeto: 
Alunos iniciantes em programação enfrentam uma barreira recorrente: quando travam em um exercício, as opções disponíveis são (a) esperar o professor/monitor ficar livre, o que gera filas e ociosidade; ou (b) buscar a resposta pronta em fóruns, ChatGPT genérico ou colegas, o que resolve o exercício mas não constrói o raciocínio.

Plataformas como o WokDex (e correlatas de coding practice) já demonstraram que exercícios com feedback automático aumentam engajamento, mas a maioria oferece apenas "certo/errado" ou, no outro extremo, a solução completa. Existe uma lacuna entre esses dois modelos: um mediador que investiga o raciocínio do aluno antes de revelar qualquer solução.

Construir esse assistente resolve dois problemas simultâneos:

Para o aluno: feedback imediato e disponível 24/7, no momento exato da dúvida (quando o aprendizado é mais efetivo).

Para o professor: redução da sobrecarga de dúvidas repetitivas e de baixa complexidade, liberando tempo para casos que realmente exigem intervenção humana.

## Ideologia e Proposta de Valor do Assistente: 

Postura pedagógica declarada: o assistente adota o Método Socrático como princípio inegociável de design.
Princípios que orientam esse comportamento:
Guiar, não entregar:	Em vez de "o erro está na linha 5, troque = por ==", o assistente pergunta: "O que essa linha faz quando x vale 3? É isso que você esperava?"
Escalonamento de dicas:	Nível 1: pergunta reflexiva. Nível 2: aponta a região do código. Nível 3: sugere um conceito a revisar. Nunca pula direto para o código-solução.
Adaptação ao nível do aluno: A profundidade da dica varia conforme o tópico (lógica elementar vs. grafos) e o histórico de interação.
Transparência pedagógica: O aluno sempre sabe que está sendo guiado, não "respondido" — isso é parte do contrato de uso da ferramenta.

## Objetivos SMART: 

Construir um Tutor Socrático via API do Ollama, capaz de fornecer dicas (não soluções) em exercícios de programação com 95% de precisão nas dicas geradas, disponível até a última semana de aula do semestre letivo, com o objetivo de reduzir a sobrecarga dos professores.


## Fronteiras do Escopo:
DENTRO do escopo (compromisso da equipe até o fim do semestre):

Integração funcional com a API do Ollama para geração de dicas socráticas.
Cobertura de exercícios de lógica elementar (variáveis, condicionais, laços, funções) até estruturas de grafos, conforme declarado na ideologia.
Mecanismo de dicas escalonadas (múltiplos níveis, sem entrega de código-solução).
Suporte a pelo menos uma linguagem de programação principal (Python é o candidato mais provável para fins didáticos).
Interface mínima viável para o aluno interagir com o tutor (chat integrado ao ambiente de exercícios).
Registro/log de interações para permitir avaliação de precisão das dicas.

FORA do escopo (Anti-Scope Creep — o que a equipe explicitamente NÃO fará):

Não construiremos um juiz online próprio (execução/avaliação automática de código); o projeto assume integração com uma solução existente (ex.: a própria infraestrutura do WokDex) ou avaliação manual.
Não suportaremos múltiplas linguagens exóticas; o foco é uma  linguagem didática.
Não substituiremos o professor em avaliações formais (provas, notas) — o assistente é uma ferramenta de apoio ao estudo, não de correção oficial.
Não desenvolveremos sistema de gamificação, ranking ou funcionalidades sociais nesta fase.
Não faremos correção de estilo de código avançado — o foco é lógica e raciocínio, não formatação.

## Critérios de Sucesso e Riscos Iniciais.
O projeto será considerado bem-sucedido se, até a última semana do semestre:

O tutor estiver funcional e integrado, respondendo dicas (não soluções) para os tópicos definidos no escopo.
Houver evidência (qualitativa ou quantitativa) de redução na demanda de dúvidas repetitivas direcionadas a professores/monitores.
O produto for entregue dentro do Anti-Escopo definido — ou seja, sem features não planejadas que comprometeram prazo/qualidade do core.

RISCOS INICIAIS:

Dependência da API Ollama (custo, rate limits, mudanças de política/preço):	Monitorar uso desde cedo; ter fallback de prompt/modelo definido
Assistente "vazar" a resposta pronta (falha na postura socrática): Testes de prompt engineering dedicados + revisão pedagógica antes de cada release
Scope creep (pedidos de novas linguagens/features):	Escopo documentado nesta seção, revisado a cada sprint/reunião
Atraso em tarefas do Caminho Crítico (ex.: integração com API, definição de exercícios-piloto): atraso direto no Milestone final;	Monitoramento próximo das tarefas críticas, comunicação antecipada de riscos
Baixa adesão dos alunos ao formato de dicas (preferência por resposta direta): Piloto com turma reduzida para coleta de feedback