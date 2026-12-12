# Conect 1.0.261 — filtros de parcerias na Operação
Base 1.0.260.

O filtro único Parcerias foi separado em Parcerias recebidas (trabalho da equipe local; marcado por padrão) e Parcerias enviadas (trabalho da outra empresa; desmarcado por padrão). Ambos são independentes de Entregar, Retirar, Encerrado, equipe e situação. A preferência fica na sessão por empresa, sem mudanças de contrato, estoque, pagamento, rota ou status. Filtros de direção aplicados na consulta, mantendo permissões; total do período e lista de opcionais acompanham os cards visíveis. Operações enviadas não reaparecem automaticamente ao atribuir um novo serviço a parceiro. Links diretos de pendências e operações vinculadas continuam permitindo consultar a etapa enviada sem alterar preferências. Formulário antigo com filtro ativo migra para recebidas e preferência de enviadas; links antigos explícitos continuam compatíveis.

Sem nova coluna nem migração. Compilação Python e 80 testes locais aprovados. Não validado no Render/banco de produção.
