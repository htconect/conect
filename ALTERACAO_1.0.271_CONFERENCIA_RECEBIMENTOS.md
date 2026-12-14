# Conect 1.0.271 — Conferência dos contratos e recebimentos (financeiro simplificado)

O relatório anterior colocava lado a lado os valores dos contratos por data de evento, o caixa registrado por data de pagamento e o saldo dos clientes. Esses conceitos têm competências diferentes. O saldo do cliente também considera sinais pagos na empresa de origem de repasses totais validados.

- Os quatro cards superiores agora usam a competência do evento: quantidade, valor contratado, pago pelos clientes e a receber dos clientes. O valor pago considerado nos contratos é o contratado menos o saldo a receber.
- A composição mostra pagamentos locais dos mesmos contratos dentro e fora do período, sinais recebidos na origem e eventual diferença nos registros a conferir (não fabricamos pagamentos para fechar a conta).
- Mostra repasses já baixados na origem, repasses ainda pendentes e a receber total (clientes + repasses). Uma baixa na origem não é um pagamento novo do cliente nem confirma entrada no banco da empresa de destino.
- Os recebimentos por data de pagamento e forma continuam disponíveis no bloco inferior, com o valor de recebimentos dos contratos do período e de outros contratos. Cancelados continuam identificados no relatório de recebimentos.
- A conferência consulta somente contratos da empresa logada e vínculos dos repasses de origem correspondentes a cópias válidas. Não registra pagamentos, não altera saldos armazenados, não modifica o financeiro completo nem a Agenda.
- Exemplo ilustrativo: contratos R$ 2.752,69; saldo dos clientes R$ 197,91; pago pelos clientes R$ 2.554,78. Se R$ 800,00 foram sinal na origem e ainda não baixados, a receber total R$ 997,91. Caso tenha sido baixado, o saldo a receber de repasse é zero. Os dados reais aparecerão após a atualização.
- Validação local: lógica de centavos, classificação de pagamentos de outros períodos, baixa parcial e total, diferença explícita, isolamento e renderização de template. Teste SQLAlchemy do conjunto anterior indisponível neste ambiente; validar execução com banco real após publicar.
