# Guia rápido: tratamento de erros em TypeScript

Fontes consultadas:
- https://www.typescriptlang.org/docs/handbook/declaration-files/do-s-and-don-ts.html
- Referência alternativa mencionada no laboratório: https://typescript-error-handling.netlify.app (retornou 404)

## Boas práticas

1. Use os tipos primitivos: `string`, `number`, `boolean` e `symbol`.
2. Evite os equivalentes boxed: `String`, `Number`, `Boolean`, `Symbol` e `Object`.
3. Use `object` em vez de `Object` quando qualquer objeto não primitivo for aceito.
4. Evite `any`: ele desativa a verificacao de tipos nas partes usadas.
5. Use `unknown` quando o tipo recebido nao puder ser determinado com antecedencia.
6. Use `void` como retorno de callbacks cujo valor sera ignorado.
7. Nao marque como opcionais os parametros de callbacks sem necessidade real.
8. Nao crie overloads que diferem apenas pela quantidade de parametros de callback.
9. Coloque overloads mais especificos antes dos mais gerais.
10. Quando overloads diferem apenas pelo tipo de um parametro, prefira uma union.
