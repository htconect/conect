# Conect 1.0.242 — crédito InfinitePay no próximo dia útil

Base: ZIP Conect(20261205-112513).zip, v1.0.241.

## Regra
- O pagamento confirmado pela InfinitePay continua baixando o contrato e confirmando a reserva imediatamente.
- A data de pagamento do cliente fica no horário de Brasília. Apenas a data do movimento financeiro online via cartão passa para o próximo dia útil (D+1).
- PIX continua com entrada imediata. Pagamentos manuais continuam com suas datas escolhidas pelo operador.
- Sábados, domingos, feriados bancários nacionais fixos e móveis (Carnaval, Sexta-Feira da Paixão e Corpus Christi) são considerados. Não se alterou a tolerância de datas do extrato efetivo do Banco Principal.
- A previsão é calculada segundo o plano D+1 informado pelo usuário e o calendário bancário nacional. Não consulta a confirmação de crédito efetivo da InfinitePay; eventuais exceções podem ser corrigidas na data do movimento em Financeiro.
- Os créditos futuros aparecem como "Crédito previsto", ficam em A receber e no saldo projetado, mas não entram no saldo bancário nem nas entradas realizadas do mês/relatório de categorias até a data prevista. Na data, entram automaticamente nas entradas realizadas, sem criar outro pagamento ou depender de tarefa agendada.
- Editar o valor do pagamento não altera a data de crédito já registrada; alteração da data/forma de pagamento recalcula a previsão. O movimento continua editável no Financeiro para ajustar divergências com o extrato efetivo.
- Não há migração de datas antigas: pagamentos anteriores à atualização e conciliações existentes não são alterados. Não há mudança de esquema do banco.

## Exemplos
| Pagamento | Forma | Entrada financeira |
|---|---|---|
| 04/12/2026 (sexta) | cartão | 07/12/2026 |
| 05/12/2026 (sábado) | cartão | 07/12/2026 |
| 06/12/2026 (domingo) | cartão | 07/12/2026 |
| 24/12/2026 (quinta) | cartão | 28/12/2026 |
| 05/12/2026 (sábado) | PIX | 05/12/2026 |

## Aplicação
Substitua os arquivos da versão atual pela versão 1.0.242, faça o commit/push e redeploy no Render. Não é necessário script SQL. O ZIP completo mantém a estrutura do arquivo enviado.

Commit sugerido: `Conect 1.0.242 - Credito InfinitePay D+1 no financeiro`

## Testes
`python -m pytest -q test_infinitepay_credito_242.py test_financeiro_datas_banco_218.py test_bloqueio_quantidade_241.py`
18 testes passaram, cobrindo data, feriados, reserva, PIX, saldo, relatório, edição e repetição de confirmação.
