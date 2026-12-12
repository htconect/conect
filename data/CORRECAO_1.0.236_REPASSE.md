# Conect 1.0.236 — conferência do repasse
Patch cumulativo sobre o ZIP original e 1.0.235. Substitua app.py, config.py e templates/admin/solicitacao_detalhe.html.
- Vitrine e consultas administrativas usam a mesma agregação de quantidades reservadas. A vitrine pública não pode ser armazenada em cache HTTP.
- Antes de concluir o repasse, compara as quantidades efetivamente reservadas no destino e a exclusão do original em cada dia de ocupação.
- Recupera vínculo histórico reverso único quando faltar o ID da cópia; bloqueia duplicidade ambígua.
- O contrato original mostra a quantidade reservada por este contrato, saldo da vitrine de cada empresa e ID da cópia; repasse apenas financeiro é sinalizado.
- Mantém financeiro do sinal da 1.0.235. Não altera quantidade física cadastrada nem migra automaticamente contratos antigos.
- Reabra os dois contratos originais, selecione o mesmo destino e salve. Se houver erro ou saldo inesperado, confira a mensagem de validação e o quadro de conferência (data, empresa, item e saldo). Outros contratos, bloqueios comerciais e componentes compartilhados podem manter saldo zero.
- Testes locais SQLite: 10 passaram, incluindo dois repasses de Jukebox em transações/sessões independentes e reparo de vínculo legado sem duplicação. Não reproduzido no banco PostgreSQL de produção; não foi possível determinar a causa exata da divergência observada no ambiente Render.
