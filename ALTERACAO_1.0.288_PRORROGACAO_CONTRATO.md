# Conect 1.0.288 — Prorrogação do contrato

## Uso
1. Abra o contrato ativo, antes de finalizar a retirada.
2. Em **Prorrogar contrato**, informe o número de dias adicionais e o valor adicional total (aceita R$ 0,00 como cortesia).
3. Confira a nova retirada, o novo total e o saldo a receber. Confirme.
4. Reenvie o contrato atualizado pelo mesmo link, se necessário.

Exemplo: retirada 02/01/2027, 2 dias adicionais e R$ 200,00. A nova retirada será 04/01/2027; o estoque fica reservado também nos dias 02 e 03, e o valor do mesmo contrato aumenta em R$ 200,00.

## Regras
- Valida o estoque dos novos dias, inclusive componentes, recursos compartilhados e opcionais. Em conflito o contrato inteiro permanece inalterado.
- Mantém o ID, token, início do evento, itens, sinal, pagamentos, frete e descontos já concedidos. Registra dias e adicionais acumulados separadamente; não cria novo contrato nem pagamento fictício.
- Atualiza o card de busca; mantém a atribuição de equipe/parceira, solicita revisão da roteirização e conserva a entrega.
- Impede prorrogação após retirada encerrada ou após repasse total enviado pela empresa de origem. O limite total de duração permanece 45 dias, conforme a regra de estoque existente.
- Se houver cobrança InfinitePay ativa, uma prorrogação com aumento de valor exige cancelar primeiro a cobrança local. Cortesia não modifica a cobrança.
- A migração idempotente adiciona dois campos com valor padrão zero antes do startup leve; não altera saldo dos contratos existentes.
- Testes locais com simulações e migração SQLite; nenhum acesso ao banco de produção.
