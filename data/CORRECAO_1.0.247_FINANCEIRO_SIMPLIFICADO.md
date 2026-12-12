# Conect 1.0.247 — Financeiro simplificado por empresa

- ADM Geral → editar empresa → Funcionalidades do Connect → Financeiro: Completo ou Simplificado — contratos e recebimentos.
- Todas as empresas existentes permanecem no modo completo após a migração. Para Viviokê, selecione Simplificado e salve. Pode voltar ao modo completo sem apagar nenhum dado.
- No modo simplificado, Recebimentos abre um único relatório, com datas (mês atual por padrão), número de contratos próprios confirmados, valor contratado, saldo atual a receber dos contratos do período, pagamentos registrados no período e totais por forma de pagamento.
- Contratos são filtrados pela data do evento; recebimentos pela data registrada de pagamento, inclusive sinais de outros meses. São valores brutos de pagamentos, sem conciliação, extrato, taxas, fluxo de caixa ou dedução de despesas.
- Cópias operacionais de repasse não contam como contratos próprios. Pagamentos reais registrados na empresa são contados uma vez, sem copiar valor pago de outra empresa. Uma operação delegada à parceira continua pertencendo financeiramente à origem.
- Oculta os links de evolução financeira, relatórios financeiros detalhados e alertas de conciliação; bloqueia as rotas completas também pelo servidor. Cadastro, edição e recebimento de pagamentos nos contratos permanecem disponíveis conforme permissões existentes.
- Migração idempotente no startup normal; nenhum dado anterior é apagado e integração InfinitePay é preservada.
- Esta versão inclui a 1.0.246; não inclui a proposta futura de compartilhamento de estoque.

Validação: 35 testes locais aprovados, incluindo regressão de Agenda, Operação, parceria, cadastro de equipes, menus, relatório e bloqueio de rotas. Um teste SQLAlchemy/SQLite não pôde ser executado por ausência da dependência neste ambiente. Validar os valores com contratos reais após publicar no Render.

Commit: 1.0.247 - Financeiro simplificado por empresa
