# Análise de Sentimento de Comentários

## O que é

A análise de sentimento é uma forma de processamento de linguagem natural (PLN) usada para identificar a opinião, a atitude ou a emoção expressa em um texto. Neste documento, o foco são comentários escritos por clientes, usuários ou participantes de uma comunidade.

Uma análise pode classificar cada comentário em categorias gerais, como positivo, neutro ou negativo. Também pode identificar aspectos específicos — por exemplo, atendimento, preço ou entrega — e avaliar o sentimento associado a cada aspecto.

## Qual é o objetivo

O objetivo é transformar um conjunto de comentários em informações que ajudem a entender a percepção das pessoas. Em vez de ler manualmente milhares de mensagens uma a uma, uma equipe pode usar a classificação e os temas recorrentes como apoio para encontrar padrões e decidir o que investigar.

Entre os usos comuns estão:

- acompanhar a satisfação com um produto ou serviço;
- perceber problemas que aparecem repetidamente;
- comparar a reação a versões, campanhas ou períodos diferentes;
- organizar comentários para facilitar a triagem e o atendimento;
- identificar elogios e sugestões que podem orientar melhorias.

A classificação ajuda a organizar a informação, mas não explica sozinha por que as pessoas pensam de determinada forma nem substitui a investigação do contexto.

## Como funciona

Em geral, o processo começa com a definição da pergunta que se quer responder e a coleta dos comentários relevantes. Depois, os textos são preparados e classificados por uma pessoa, por regras ou por um modelo de aprendizado de máquina ou de linguagem. Por fim, os resultados são revisados e resumidos.

Uma classificação simples pode usar três categorias:

- **Positivo:** o comentário expressa satisfação, aprovação ou elogio.
- **Neutro:** o comentário informa algo, mas não expressa claramente uma avaliação positiva ou negativa.
- **Negativo:** o comentário expressa insatisfação, reprovação ou frustração.

As categorias dependem do objetivo. Em uma análise de suporte, por exemplo, pode ser útil distinguir uma reclamação de uma dúvida ou sugestão. Também é possível marcar comentários mistos, que mencionam pontos positivos e negativos ao mesmo tempo.

## Exemplo

| Comentário | Classificação | Interpretação |
|---|---|---|
| “O atendimento foi rápido e resolveu meu problema.” | Positivo | Há elogio ao atendimento e ao resultado. |
| “Recebi o produto ontem.” | Neutro | O texto relata um fato sem avaliação explícita. |
| “A entrega atrasou e não recebi nenhuma atualização.” | Negativo | O comentário aponta atraso e falta de comunicação. |
| “O produto é ótimo, mas a entrega demorou muito.” | Misto | O produto recebe elogio, enquanto a entrega é criticada. |

## Métodos de análise

**Análise manual:** uma pessoa lê e classifica os comentários. É útil para conjuntos pequenos ou quando o contexto é importante, mas pode consumir bastante tempo e variar entre avaliadores.

**Regras e palavras-chave:** listas de termos ou padrões são usadas para atribuir categorias. São simples de implementar, mas podem falhar quando uma palavra muda de sentido conforme a frase, como em “não gostei”.

**Modelos de aprendizado de máquina e linguagem:** o sistema estima a categoria com base no texto e, em alguns casos, no contexto fornecido. Esses métodos conseguem lidar com mais variações, mas podem errar, reproduzir vieses dos dados ou produzir justificativas que parecem convincentes sem serem corretas.

## Etapas recomendadas

1. Definir a pergunta, o público e as categorias necessárias.
2. Registrar a origem e o período dos comentários e verificar se os dados representam o público que se deseja compreender.
3. Remover duplicatas e tratar informações pessoais conforme as regras aplicáveis, preservando o contexto útil.
4. Classificar uma amostra e revisar os casos ambíguos antes de analisar um volume maior.
5. Conferir a qualidade das classificações com revisão humana e exemplos conhecidos.
6. Resumir os resultados por sentimento e por tema, informando o período, o volume e o método utilizado.
7. Usar os achados como sinais para investigação e melhoria, acompanhando se as ações tomadas produziram mudanças.

## Dificuldades e limitações

O sentido de um comentário depende do contexto. Ironia, sarcasmo, gírias, abreviações, erros de escrita e referências culturais podem confundir tanto regras simples quanto modelos avançados. Negação também altera o significado: “gostei” e “não gostei” contêm palavras parecidas, mas expressam avaliações opostas.

Comentários curtos podem não fornecer informação suficiente. Um texto pode ainda conter opiniões diferentes sobre partes distintas de um serviço. Por isso, uma única etiqueta geral pode esconder detalhes relevantes.

Os resultados refletem os dados e as escolhas feitas na análise. Se os comentários vêm apenas de um canal ou de um grupo específico, eles podem não representar todas as pessoas usuárias. Uma porcentagem de comentários negativos não deve ser tratada automaticamente como medida da satisfação de toda a base de clientes.

## Exemplo de instrução para um modelo

```text
Classifique o comentário como positivo, neutro, negativo ou misto.

Considere negações e o contexto disponível. Se o texto não permitir uma
classificação segura, indique "incerto". Não invente informações.
Retorne JSON com as chaves "sentimento" e "justificativa_curta".

Comentário: "[insira o comentário aqui]"
```

## Como interpretar e comunicar os resultados

Apresente a quantidade de comentários analisados, a origem dos dados, o período, as categorias e o método. Mostre a distribuição junto de exemplos representativos e dos temas que aparecem com frequência. Quando possível, indique incertezas e valide os achados com leitura humana.

O resultado deve apoiar perguntas como “quais problemas aparecem com frequência?” e “o que merece investigação?”. A análise de sentimento organiza opiniões expressas nos textos; ela não revela, por si só, as causas dos problemas nem representa necessariamente a opinião de quem não comentou.
