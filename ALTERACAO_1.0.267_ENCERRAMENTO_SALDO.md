# Conect 1.0.267 — Encerramento condicionado ao pagamento integral

- Regra única de servidor para entrega e retirada, própria ou executada por uma empresa parceira, independentemente de qual empresa seja a origem.
- Se o contrato tiver saldo pendente (maior que R$ 0,009), nenhum novo encerramento é permitido. A retirada também exige uma entrega vinculada concluída, inclusive na parceria. A rota de Inteligência usa a mesma validação.
- O card de parceria recebida mostra "Aguardando pagamento" no lugar de concluir; o status Encerrado fica indisponível no card próprio até a quitação. Solicitar saldo, previsão, roteirização e A caminho permanecem permitidos.
- Os pagamentos continuam pertencendo à empresa de origem. Não há acesso financeiro novo, estorno, geração de pagamento ou mudança de estoque.
- Cards já encerrados anteriormente com saldo pendente continuam no histórico e apresentam aviso. Não se reabre automaticamente uma entrega/retirada fisicamente concluída.

Validação: testes de POST direto, saldo parcial/quitado, vínculo entrega-retirada, parcerias nos dois sentidos, autorização e renderização. Sem alteração de banco. Não aplicado à produção.
