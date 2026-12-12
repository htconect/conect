# Conect 1.0.234 — repasse interno com estoque

- Correspondência pelo nome normalizado, sem aproximação; exige cadastro ativo e composição equivalente de produtos, combos e recursos. Opcionais devem estar vinculados ao recurso físico correspondente nas duas empresas.
- Validação de disponibilidade de todos os itens e dias pela rotina de confirmação existente. Falha reverte a transação; origem mantém estoque. Origem e destino são bloqueados para reduzir concorrência no PostgreSQL.
- Somente contratos aprovados e ativos. O original permanece como histórico financeiro, a cópia validada ocupa estoque e operação do destino. Desfazer repasse exige disponibilidade na origem.
- Repasses antigos: abrir contrato original e salvar novamente a transferência para validar e corrigir. Não há migração automática. Repasses externos mantêm regra financeira antiga, sem validação externa.
- Alterações de datas, itens, recursos e status nas rotas principais exigem desfazer o repasse primeiro. Não alterar repasse depois de entrega/retirada concluída. A integração Google Agenda externa não foi testada.
- Testes SQLite: test_repasse_234.py, test_combos_multiplos_principais_222.py, test_retirada_periodo_172.py. O teste legado test_estoque_compartilhado_219.py usa campo Empresa.exigir_recurso_principal inexistente no modelo recebido.
- Sem deploy ou acesso ao banco de produção. Aplicar os arquivos na raiz do repositório, revisar e fazer deploy.
