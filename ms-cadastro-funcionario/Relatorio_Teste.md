# 🧪 Relatório de Testes Automatizados

![Suíte aprovada](https://img.shields.io/badge/su%C3%ADte-APROVADA-2ea44f?style=for-the-badge)
![193 testes](https://img.shields.io/badge/testes-193%20aprovados-2ea44f?style=for-the-badge)
![Cobertura 60%](https://img.shields.io/badge/cobertura-60%25-f1c40f?style=for-the-badge)

## 🟢 Resultado

| Verificação | Resultado |
|---|---:|
| Testes aprovados | **193** |
| Testes falhos | **0** |
| Código de saída | **0 — execução concluída** |
| Cobertura total | **60% nesta execução** |

> ✅ A suíte terminou com sucesso. A cobertura é uma medida desta execução e pode mudar quando o código ou os testes forem alterados.

## 🔎 Áreas cobertas pela suíte existente

- 🟦 **Domínio:** entidade de funcionário e objetos de valor.
- 🟪 **Aplicação:** casos de uso.
- 🟧 **Infraestrutura:** modelo e repositório.
- 🟩 **Apresentação:** rotas e schemas.

## ▶️ Como executar novamente

Na raiz de `ms-cadastro-funcionario`, com a virtualenv ativa:

```powershell
python -m pip install -r requirements/dev.txt
python -m pytest tests -q -rA
```

O `pytest.ini` também configura um relatório de cobertura no terminal.

## 📌 Escopo

Este arquivo relata a execução da suíte existente. Nenhum teste foi adicionado ou alterado para gerar o relatório.
