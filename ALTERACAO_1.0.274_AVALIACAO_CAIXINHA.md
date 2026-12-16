# Conect 1.0.274 — Avaliações e caixinha geral da equipe

Base: versão 1.0.273 (fila de previsões WhatsApp).

- Operação: solicitar avaliação via WhatsApp para contratos ainda não avaliados; nota de uma a cinco estrelas, comentário opcional e status "Avaliado".
- O link existente de solicitação de saldo de uma reserva aprovada abre avaliação opcional e, na sequência, pagamento. Saldo quitado também permite avaliação e contribuição independente.
- A contribuição começa em zero, com sugestões de R$ 5, R$ 10 e R$ 20, além de valor livre. Ao pagar via InfinitePay, saldo e caixinha aparecem como itens separados no mesmo checkout. O valor principal permanece na conta da empresa dona do contrato; a contribuição é atribuída à empresa que executa a entrega, conforme a agenda no momento da emissão. O valor bruto da contribuição é registrado, sem deduzir taxas.
- Pagamento de caixinha não altera o saldo do aluguel, o sinal, a aprovação ou a receita. A entrada é um movimento de terceiros da categoria caixinha, no banco virtual InfinitePay da empresa que recebeu. Créditos de cartão respeitam a data de disponibilidade.
- Financeiro > Caixinha geral da equipe: contribuição por contrato, saldo disponível, crédito futuro, valores sob custódia e repassados. A baixa integral por equipe e empresa custodiante exige confirmar conta e total; registra somente uma saída interna e vincula as contribuições. Não aciona transferência bancária. Não separa por entregador. Caso uma empresa receba em nome da outra, o repasse é registrado pela empresa custodiante e visível à parceira. O caixa livre desconta a custódia e os indicadores de receitas/despesas excluem os movimentos de caixinha.
- Relatórios > Avaliações dos clientes: filtro por data de avaliação, média, distribuição de notas e comentários.
- Migração de tabelas/colunas automática, aditiva e idempotente no startup.

Validação local: compilação Python/Jinja, testes unitários e de regressão. O ambiente de preparação não possui SQLAlchemy instalado, por isso testes de integração de banco foram ignorados. Antes de usar em produção, testar uma cobrança pequena em ambiente autorizado, verificar retorno/webhook, conciliação da InfinitePay e baixa de caixinha. Os valores em checkout externo não podem ser revogados automaticamente pelo Conect; a proteção local preserva histórico e não recria a mesma transação. Não houve alteração em dados reais nem publicação no Render.
