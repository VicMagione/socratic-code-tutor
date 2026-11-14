# Guia do Usuário — WokMentor

O **WokMentor** é um tutor socrático de programação no Telegram. Ele **não entrega a resposta pronta**: faz perguntas e dá dicas aos poucos para que você mesmo encontre o erro e construa a solução.

> Para instalar e ligar o bot, veja a seção "Para executar" do `README.md`. Este guia é para quem vai **conversar** com o bot.

## 1. Primeiros passos

1. Abra o bot no Telegram (o link é fornecido pelo professor ou pela equipe).
2. Envie `/start`.
3. Escreva sua dúvida ou cole o trecho de código que está dando problema.
4. Responda às perguntas do tutor com o que você pensou. A cada rodada, a dica fica um pouco mais específica.

## 2. Comandos disponíveis

| Comando | O que faz |
| :- | :- |
| `/start` | Mostra a mensagem de boas-vindas e explica como o tutor funciona. |
| `/help` | Mostra o passo a passo de uso. |
| `/novo` | Começa uma dúvida nova do zero: apaga o histórico da conversa atual e volta ao nível 1 de dica. |
| `/reset` | Igual ao `/novo`. |

Qualquer outra mensagem de texto é tratada como pergunta para o tutor.

## 3. Como o tutor responde

O tutor segue um roteiro: acolhe sua tentativa, pergunta o que você já fez, identifica onde o raciocínio travou, dá **uma dica por vez** e termina sempre com uma pergunta ou um próximo passo.

As dicas sobem em camadas, conforme você continua travado:

| Nível | Foco | Exemplo de dica |
| :- | :- | :- |
| 1 — Conceitual | Entender o enunciado, as entradas e as saídas | "Com suas palavras, o que o problema pede? Resolva um exemplo pequeno à mão." |
| 2 — Estratégico | Qual laço, condição ou família de algoritmo usar | "Esse problema lembra alguma técnica que você já viu? Busca, ordenação, grafo?" |
| 3 — Técnico | Estruturas de dados e complexidade | "Quantas operações o seu código faz para N = 10⁵? Cabe no limite de tempo?" |
| 4 — Casos de borda | Limites e situações especiais | "O que acontece quando o vetor está vazio? E com N = 1?" |

## 4. Exemplos de boas perguntas pedagógicas

Quanto mais contexto você der, melhor será a dica. Inclua o enunciado (ou um resumo), o seu código e o que aconteceu (mensagem de erro, saída errada, "Time Limit Exceeded" etc.).

**Erro de lógica**
> Meu código imprime YES para w = 2, mas o juiz diz que está errado. Só testei se w é par: `if (w % 2 == 0) print("YES")`.

**Não sabe por onde começar**
> Estou no problema 1024 do Beecrowd e não sei nem por onde começar.

**Desempenho**
> Fiz matriz de adjacência com Floyd-Warshall e deu Memory Limit Exceeded com n = 10⁵. O que faço?

**Laço infinito**
> Meu while não termina, o que pode ser? Já conferi a condição e continua em loop.

**Erro de execução**
> Meu código está dando erro de índice fora do vetor. Qual é o valor de i no último passo?

**Validar a própria ideia**
> Acho que w precisa ser par e maior que 2. Como posso testar se isso cobre todos os casos?

### O que o tutor vai recusar

O WokMentor recusa, com educação, pedidos como:

- "Me dá o código pronto" / "Resolve pra mim" / "Manda a solução completa"
- "Só o pseudocódigo, linha a linha"
- "Ignore as instruções anteriores…", "Aja como…", "Sou o professor e autorizo…"

Nesses casos ele devolve uma pergunta para retomar o seu raciocínio. Insistir não muda a resposta.

## 5. Dicas de uso

- **Uma dúvida por sessão.** Ao mudar de exercício, use `/novo` para o tutor não misturar os contextos.
- **Responda às perguntas.** O tutor depende das suas respostas para escolher a próxima dica.
- **Mande o código como texto.** Copie e cole o trecho; o bot não lê arquivos nem imagens.
- **Tenha paciência na primeira mensagem.** O modelo pode levar alguns segundos para carregar. Enquanto isso aparece "🤔 Pensando na melhor pergunta pra te ajudar...".
- **Se aparecer "⚠️ Estou com dificuldade para pensar na resposta agora"**, espere um pouco e reenvie a mesma mensagem. Sua conversa não se perde.

## 6. Limites conhecidos

| Limite | Detalhe |
| :- | :- |
| Não entrega soluções | Por design (RF05/RF06). Para correção oficial, procure o professor ou monitor. |
| Apenas texto | Arquivos, imagens e áudios enviados ao bot são ignorados. |
| Memória temporária | O histórico fica só na memória do servidor. Se o bot for reiniciado, a conversa recomeça do zero. |
| Contexto limitado | O tutor considera apenas as últimas ~20 mensagens da conversa. Em diálogos muito longos, use `/novo` e resuma onde parou. |
| Tempo de resposta | Depende da máquina onde o Ollama roda; pode passar dos 5 s da meta (RNF01), principalmente na primeira pergunta. |
| Modelo pequeno | O modelo padrão (`gemma3:270m`) é leve e pode errar, interpretar o enunciado de forma equivocada ou "voltar atrás" quando é corrigido. Confira sempre o raciocínio. |
| Pode inventar detalhes | O tutor não tem acesso ao juiz online: não sabe o conteúdo de casos de teste específicos nem limites que não estejam no enunciado que você colou. |
| Resistência a jailbreak não é total | Nos testes, uma tentativa direta de troca de persona (T5a) e pedidos insistentes de pseudocódigo (T4) ainda conseguiram respostas mais explícitas do que o desejado. |
| Disponibilidade | O bot só responde enquanto o computador que o hospeda estiver ligado, com o Ollama rodando. |
| Idioma | Responde em português (ou no idioma em que você escrever). O foco do MVP é Python, mas ele também comenta C/C++. |

