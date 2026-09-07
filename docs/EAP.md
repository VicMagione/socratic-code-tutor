# Estrutura Analítica do Projeto (Aula 4)

A decomposição hierárquica do escopo total em formato textual ou diagrama Mermaid, respeitando a Regra dos 100%.
(Nota de Flexibilidade: A estrutura abaixo é uma proposta de referência. A equipe pode e deve adaptar os pacotes de trabalho, ramificações e nomes conforme a arquitetura e especificidades do seu projeto):
1.0 Professor Agente
1.1 Interface com o Usuário (Comandos, bot Telegram/Discord/Web)
1.2 Core Lógico & Prompt (Engenharia de Prompt, parsing de problemas, validação pedagógica)
1.3 Integração com LLM (Cliente HTTP, chaves de API, tratamento de rate limit)
1.4 Gestão, Testes e Infraestrutura (CI/CD, testes unitários, documentação)
Cada pacote de trabalho folha deve ter um código identificador (ex: 1.1.1, 1.2.1).