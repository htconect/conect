# Connect 1.0.251 — Vitrine, operação e financeiro

- Vitrine: estoque físico, recursos próprios/compartilhados, reservas e bloqueios carregados em lote para todo o período, sem cache entre requisições. A data de retirada permanece exclusiva. Oferta de período usa a menor disponibilidade diária. O bloqueio transacional e a validação do aceite permanecem intactos.
- Carrinho: produtos, fotos, configurações comerciais e opcionais batidos em lote; sem carregar as fotos no POST de seleção.
- Fotos: miniaturas fora das primeiras posições carregadas de forma preguiçosa; galeria completa somente ao abrir os detalhes.
- Home: pendências operacionais apontam para a data, tipo de etapa, equipe própria quando atribuída, situação Todos, parcerias marcadas e card correspondente; não mostra pendências de contratos sem aprovação.
- Financeiro: movimento manual, a receber e a pagar iniciam na data corrente do Brasil, independente do período selecionado.
- Testes locais: sintaxe Python, templates Jinja e regressões unitárias sem banco. Testes SQL em SQLite incluídos para execução em ambiente com requirements.txt (SQLAlchemy não instalado nesta sessão). Validar latência de produção no Render após o deploy, sem prometer números antes das medidas.
