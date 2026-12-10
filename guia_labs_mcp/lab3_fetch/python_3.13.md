# Novidades do Python 3.13

Fonte: https://docs.python.org/3/whatsnew/3.13.html

1. **Novo interpretador interativo**: suporte a edição mais avançada, histórico e sugestões.
2. **Mensagens de erro melhores**: tracebacks coloridos por padrão e diagnósticos aprimorados.
3. **Modo livre de GIL experimental**: permite execução experimental em modo free-threaded para CPython.
4. **JIT experimental**: um compilador JIT básico foi incluído, desativado por padrão.
5. **Semântica definida para `locals()`**: atualizações em escopos otimizados são mais previsíveis.
6. **Type parameters com valores padrão**: tipos genéricos podem declarar padrões.
7. **Novos recursos de typing**: `TypeIs`, `ReadOnly` e o decorador `warnings.deprecated`.
8. **Novas APIs da biblioteca padrão**: destaque para `base64.z85encode`, `base64.z85decode` e `copy.replace`.
9. **Remoções de módulos obsoletos**: vários módulos legados foram removidos após PEP 594.
10. **Melhorias de segurança**: verificações X509 mais rigorosas são usadas por padrão em `ssl.create_default_context`.
