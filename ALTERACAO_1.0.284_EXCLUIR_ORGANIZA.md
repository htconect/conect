# Conect 1.0.284 — excluir saldo importado do Organiza

Base: 1.0.283 (mesma versão confirmada no GitHub).

- Financeiro > A receber, A pagar e Sistema: lixeira para saldo importado em aberto, sem vínculos.
- A exclusão exige confirmação, permissão financeira e correspondência da empresa, do ID e do saldo apresentado. Bloqueia quaisquer rateios e vínculos bancários ou manuais, inclusive os antigos 1:1.
- Exclui exclusivamente a linha da tabela lancamentos_organiza. Os totais e o saldo projetado passam a refletir a exclusão na próxima exibição. Nenhum pagamento ou lançamento do banco é excluído.
- Não apaga a manutenção, venda ou compra do Organiza. O Organiza pode recriar o saldo se enviá-lo novamente; regularize o valor na origem antes de sincronizar.
- Não exige migração de banco.

Validação local: 10 testes focados (incluindo renderização Jinja2), sintaxe Python e integridade do ZIP. Testes do endpoint são unitários com sessão de banco simulada; nenhum banco de produção foi utilizado.
