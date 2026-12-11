# Conect 1.0.257 — conversão de parceria em repasse total
Base 1.0.256.

O erro 409 na transferência do contrato 276 é gerado pelo bloqueio de parceria operacional existente. Agora, ao selecionar como destino a mesma empresa que executa as etapas pendentes, o repasse total interno pode seguir pela validação física e financeira normal. Não requer recolher manualmente a operação. O estoque é validado antes de confirmar; se falhar, rollback mantém a parceria original. A agenda da origem é retirada e a cópia na executora passa a ter os cards próprios. Preserva a programação válida da parceira, a equipe ativa e as instruções no histórico operacional. Operações concluídas, em andamento, duplicadas, de terceira empresa ou de outra cópia continuam protegidas. Se houver conflito, volta ao contrato com motivo em vez da página genérica 409. Para empresa diferente, recolha a parceria e avise a equipe antes de transferir. Sem migration.

Verificado: compilação e 33 testes locais (regras, roteiro, privacidade, opcionais e desempenho). Não testado contra o PostgreSQL de produção; SQLAlchemy indisponível neste ambiente. Publicação pendente.
