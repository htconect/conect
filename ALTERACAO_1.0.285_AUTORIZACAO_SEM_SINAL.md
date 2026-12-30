# Conect 1.0.285 — autorização individual sem sinal

- No Painel > Pendências > Sinal pendente, o atendente autorizado pode confirmar “Autorizar sem sinal”.
- A mesma autorização fica em Contrato > Pagamento; é válida para um único contrato com itens e sem pagamentos recebidos.
- A ação salva data e usuário, remove exclusivamente a pendência do sinal do painel/calendário e permite enviar o contrato final depois do aceite. A pendência de aceite ou de envio, quando existente, continua.
- Não registra recebimento, não concede desconto e não modifica o total ou saldo. O pagamento manual passa a sugerir o saldo integral; no link público só é oferecido o valor integral/saldo.
- A empresa proprietária mantém o controle financeiro e pode solicitar o saldo normalmente pela Operação. As regras de quitação e encerramento não mudam.
- O PDF e as mensagens do contrato informam a dispensa. Na mensagem de pré-aceite, utiliza-se o resumo padrão para evitar instruções antigas exigindo sinal.
- Se já existir checkout de sinal InfinitePay, a autorização não cancela esse link nem cria outro pagamento automaticamente. Verifique a cobrança na seção InfinitePay antes de solicitar o saldo; a rotina de proteção contra duplicação continua ativa.
- A migração automática cria dois campos opcionais em solicitacoes (sinal_dispensado_em e sinal_dispensado_por); os contratos existentes mantêm o comportamento atual até autorização individual.
- Testes locais: autorização, isolamento de empresa, permissões, bloqueio de cancelados/repasses enviados e recebimentos, idempotência, cálculo do saldo, aceite e templates. Não houve alteração de dados em produção.
