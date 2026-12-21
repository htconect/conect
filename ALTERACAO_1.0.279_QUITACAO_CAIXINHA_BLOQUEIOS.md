# Conect 1.0.279 — Quitação manual e bloqueios históricos

## Registrar pagamento (PIX/dinheiro)
- Calcula o saldo real, incluindo sinal e pagamentos anteriores, em centavos.
- Se faltar de R$ 0,01 a R$ 5,00 para quitar, aplica desconto de quitação separado de cupom/desconto comercial. O valor recebido continua sendo o dinheiro real.
- Se receber acima do saldo, registra apenas o saldo como aluguel e o excedente na caixinha da equipe. Usa a mesma regra de beneficiário das contribuições InfinitePay, inclusive entregas em parceria.
- Valores parciais com diferença superior a R$ 5,00 continuam em aberto; cartão mantém a regra existente.
- A caixinha manual aparece no relatório e no repasse com as contribuições online. Nenhum envio ao banco ocorre. A conciliação usa o valor bruto efetivamente recebido, sem gerar uma segunda entrada; a receita considera apenas o aluguel.
- A exclusão de um pagamento reverte seu desconto. Contribuições já repassadas não podem ser excluídas ou alteradas financeiramente sem regularizar o repasse.
- Migração aditiva e idempotente no startup: novos campos com zero para registros anteriores. Não altera retroativamente os valores dos contratos.

## Bloqueios
- A tela filtrava automaticamente data_fim >= hoje e omitia bloqueios passados, embora a regra permanecesse ativa para aquela data histórica.
- Filtro por data específica, vigentes/futuros, passados ou todos. Exibe ID e situação do bloqueio. Preserva isolamento por empresa e permissões.
- Não remove ou ignora blocos automaticamente. A equipe autorizada pode remover o bloqueio específico após conferir seu motivo.

## Validação
- 60 testes locais passaram; sintaxe Python e 7 templates Jinja validados.
- SQLAlchemy não estava instalado no ambiente de edição: teste com banco e deploy de produção ainda necessários.
