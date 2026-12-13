# Conect 1.0.266 — Registro único e correção de pagamentos InfinitePay duplicados

## Prevenção
- Webhook e retorno do checkout passam pelo mesmo registro, que bloqueia o contrato e relê a cobrança com SELECT FOR UPDATE, inclusive se a sessão já tinha uma versão antiga da linha.
- A coluna nullable `pagamentos.infinitepay_order_nsu` e seu índice único impedem dois registros para o mesmo pedido. Pagamentos distintos, mesmo de igual valor, e pagamentos manuais continuam permitidos. O esquema é instalado no startup leve.
- A confirmação repetida da mesma transação é idempotente; também não recria uma cobrança paga cujo pagamento foi removido deliberadamente. Transações divergentes são rejeitadas.
- A confirmação não altera o valor de nenhuma cobrança externa.

## Correção histórica
Cerca de 15 segundos após a inicialização, uma rotina em background localiza registros automáticos iguais que apontam para a mesma cobrança PAGO, com NSU confirmado, empresa, contrato, valor, observação, forma e data coincidentes. Mantém o pagamento referenciado pela cobrança e elimina a cópia e seu movimento automático correspondente (somente se houver um movimento original equivalente). Preserva extratos reais e, se seguro, transfere seu vínculo para o pagamento original. Não remove registros ligados a outras cobranças, valores divergentes ou movimentos com baixas externas ambíguas. Cada correção é transacional, recalcula o total do contrato e o crédito de repasse quando aplicável, e guarda os dados removidos em `auditoria_pagamentos_infinitepay_duplicados`. Não há estorno ou nova cobrança na InfinitePay.

O log informa "InfinitePay: correção de duplicidades concluída; N registro(s) removido(s)". Possíveis duplicidades ambíguas são registradas para revisão. A rotina é idempotente e roda em cada startup, sem bloquear a abertura do serviço.

## Validação
Compilação Python, teste de migração e unicidade em SQLite real, simulação de callback com objeto desatualizado e regressões de agenda, financeiro e parceria passaram. Os testes de integração que dependem de SQLAlchemy foram incluídos mas não executados neste ambiente por falta da biblioteca. Não houve conexão ou alteração do banco de produção nesta sessão. Confirmar o log e o contrato #306 após o deploy.
