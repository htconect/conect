# Conect 1.0.264 — Saldo em todos os cards da Operação

- Resumo de entregas e retiradas próprias, parcerias recebidas e parcerias enviadas: saldo pendente ("Falta receber: R$ ...") em vermelho e negrito, mesmo com o card fechado.
- Contratos sem saldo apresentam "Quitado" em verde. O saldo é limitado a zero, sem valores negativos.
- A indicação na área expandida também usa vermelho/verde. As regras de cor e tamanho têm precedência sobre o tema administrativo.
- Paradas na loja não exibem saldo. A cobrança continua vinculada à empresa proprietária do contrato, sem mudança no fluxo InfinitePay.
- Sem alterações em banco de dados, regras de parceria ou cálculo de estoque.

Validação: 100 testes automatizados de regressão aprovados, incluindo cards próprios, parceiros, entrega, retirada, saldo pendente e quitado. A validação visual em navegador local não pôde ser executada por falta do binário Chromium; foi verificada a precedência das regras CSS e a renderização Jinja em testes.
