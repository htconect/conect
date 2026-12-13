# Conect 1.0.269 — Identificação do pagamento no e-mail InfinitePay

A InfinitePay apresenta o código da cobrança (order_nsu) no assunto do e-mail.
Sua API documenta o código e a descrição do item, não a edição do título padrão
"Novo pedido recebido". Para distinguir cobranças, os novos códigos contêm:

- CONECT-1-305-SINAL-...: primeiro pagamento de sinal.
- CONECT-1-305-INTEGRAL-...: pagamento integral sem pagamento anterior.
- CONECT-1-305-COMPLEMENTO-...: cobrança do saldo após pagamento anterior.

A descrição enviada ao checkout também é explícita. Cada cobrança mantém data,
hora e sufixo aleatório, e o mesmo código é salvo no banco e enviado à InfinitePay.
Não há alteração no valor, conta recebedora, forma de pagamento, conciliação,
proteção de duplicidade ou registro financeiro. O tipo interno de saldo continua
"restante". Cobranças antigas e links já gerados não são alterados nem recriados.
A alteração vale para novas cobranças criadas após a atualização.
