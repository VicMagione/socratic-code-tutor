""" MVP mínimo de conexão funcionial com a API de IA"""

Não basta planejar no papel; a equipe deve comprovar a viabilidade técnica inicial (mitigação do Cone da Incerteza):

Issue Dedicada: Criar uma issue: “Spike: Conexão e teste inicial com a API da LLM”.
Código Funcional: Um script mínimo no repositório (ex: test_api.py ou módulo equivalente) que carrega uma chave via variável de ambiente, envia um prompt de teste para a API (Gemini, OpenAI, Groq, etc.) e imprime a resposta no terminal.
Fluxo via Merge Request: O código do spike deve ser enviado via branch (ex: feature/api-spike) e integrado à branch principal através de um Merge Request aprovado por outro colega de time.