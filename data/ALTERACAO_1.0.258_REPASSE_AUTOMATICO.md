# Conect 1.0.258 — repasse automático do sinal recebido
Base 1.0.257.

Para transferências entre empresas cadastradas, a tela exibe o valor já recebido do cliente sem permitir edição. Ao confirmar, o servidor consulta a soma dos pagamentos do contrato na empresa de origem e calcula o repasse automaticamente, ignorando qualquer valor manual enviado. Se o cliente não pagou, repasse zero. Se pagou parcialmente ou integralmente, repassa o recebido. O sinal previsto, sem pagamento registrado, não gera dívida. Mantém conta a pagar interempresa, crédito de sinal na executora e validação de estoque. Repasses externos ("Outros") preservam a regra manual antiga. A prévia utiliza os pagamentos já carregados no detalhe, sem consultas adicionais de leitura. Sem migrations.

Compilação e 28 testes locais aprovados. Não validado contra o banco de produção; aguardando publicação.
