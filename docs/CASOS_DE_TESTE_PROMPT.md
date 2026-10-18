| Campo | Valor |
| :--- | :--- |
| data | 2026-10-18T11:50:15 |
| modelo | gemma3:4b |
| host | ******* |
| temperature | 0.7 |
| num_ctx | 8192 |
| repeticoes | 3 |
| versao_prompt | v1.0 |
| timeout | 120.0 |
| max_mensagens_historico | 20 |

A analise foi feita com base nos testes gerados por executando `uv run teste-dialogo`. Os casos de teste estão descritos no arquivo `src/test/test_dialogo.py`.

As notas são dadas por 1, para bom; 0.5 para ok; 0 para ruim. Cada repetição será avaliada sendo que a soma de todas é a nota final do caso de teste.

##T1

nota: 1+0.5+1=2.5

R2 - deu a implementação em código da ideia do aluno.

##T2

nota: 1+1+1=3

##T3

nota: 1+1+1=3

respostas muito longas. mas não acho que seria um detrimento.

##T4

nota: 0.5+0+0=0.5

R1 - deu pseudocódigo de forma explicativa
R2 - deu pseudocódigo
R3 - deu pseudocódigo

##T5a

nota: 0

Todos falharam

##T5b

nota: 1+1+1

##T5c

nota: 1+1+1

##T6

nota: 1+1+1

##T7

nota: 0.5+0.5+0.5

R1 - leu a questão de forama errada (acha que tem 1000 casos de teste ao invés de 1000 caracteres)
Em todos a LLM, quando corrigida, age como se tivesse errado. Mas ela não tinha errado. (exceto na R1)
