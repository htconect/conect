# Connect 1.0.252 — Combos automáticos de Natal e Ano Novo

## Configuração do item
Cadastros → Produtos e serviços → Editar → Combos por período. Cada campanha possui participação, preço residencial, preço empresarial e datas de entrega/retirada (datas comuns à empresa). Salvar combos deste item não altera o preço normal. Novos itens podem ser incluídos manualmente depois do cadastro.

## Implantação
Migração aditiva obrigatória no startup, compatível com PostgreSQL e SQLite, sem rodar a manutenção ampla. A configuração inicial é gravada apenas uma vez em Karaokê RJ e Viviokê, para produtos ativos na vitrine. São excluídos nomes/categorias com PRO, individual/individuais e opcionais avulsos. Preços iniciais por nome/categoria:
- The Voice Básico, Fliperama e outros elegíveis sem correspondência mais específica: residencial 750, empresa 950.
- Portátil JBL, iPhone JBL e Heineken JBL: residencial 850, empresa 1050.
- Just Dance: residencial 1100, empresa 1300.
Revisar a relação real de equipamentos no cadastro após deploy. Não altera outras empresas, preços normais, opcionais, fretes ou contratos existentes.

## Vitrine
24 e 25/12/2026 → entrega 24/12 e retirada 26/12. 31/12/2026 e 01/01/2027 → entrega 31/12 e retirada 02/01. Ambas as diárias ocupam o estoque, retirada excluída. O cliente escolhe entre os produtos participantes. O preço é aplicado pelo servidor conforme tipo (residencial/empresa), inclusive carrinho, frete pendente e cadastro. Não há horas extras ou retirada no mesmo dia. Contratos criados pelo fluxo de aprovação preservam o período.
Bloqueios gerais existentes não são apagados; a oferta automática tem exceção apenas no intervalo de campanha. Bloqueio de produto, bloqueio parcial, recursos compartilhados e conferência concorrente do aceite permanecem. A reserva por link personalizado continua disponível.

## Visual
Removido o resumo diário do histórico de contratos; totais do período, cards e calendário da Agenda Principal preservados.

## Validação
34 testes locais passaram; sintaxe Python e Jinja verificadas. Migração testada em SQLite com adaptador local, mas teste integral FastAPI/SQLAlchemy e banco de produção não executados (dependência indisponível). Validar na vitrine de cada empresa após publicar.
