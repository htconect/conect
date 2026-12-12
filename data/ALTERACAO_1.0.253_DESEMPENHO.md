# Conect 1.0.253 — redução adicional de consultas
Base: 1.0.252. Sem alteração de layout, regras comerciais, migrations ou configuração do banco.

## Diagnóstico
No relatório de 11/12/2026, a vitrine administrativa realizou 35 SQL em 4,68 s, a disponibilidade 33 em 4,20 s, operação 36 em 5,73 s, financeiro 30 em 6,63 s e painel 32 em 4,16 s. A amostra não mede a vitrine pública. Os tempos indicam latência relevante por consulta; região/conexão do banco ainda precisam de conferência.

## Alterações
- Vitrine administrativa: grava tokens apenas se faltarem, e conclui a eventual gravação antes de carregar os produtos e fotos. Evita expiração de ORM seguida de SELECT individual por card.
- Disponibilidade: uma leitura em lote de contratos, clientes, recursos, ajustes, bloqueios e empresas relacionadas; mantém distinção entre bloqueios parciais e integrais e datas de retirada.
- Vitrine pública: reutiliza o catálogo já carregado para identificar combos e opcionais físicos no cálculo de disponibilidade.
- Painel e operação: removidas duas consultas redundantes por empresa na análise de estoque; dados de produtos legados permanecem contemplados.
- Operação: calcula a quantidade comercial com os itens já carregados, respeitando empresa e fallback dos contratos antigos.
- Financeiro: uma leitura de títulos abertos alimenta as listas de conciliação e as abas filtradas, com filtros calculados em SQL. Preserva saldo de títulos parcialmente baixados.

## Verificação
Compilação Python e 38 testes locais de regressão aprovados (estoque compartilhado, operações, combos sazonais, vitrine, filtros financeiros e alterações desta versão). Não executado contra o banco PostgreSQL real ou ambiente completo nesta sessão. Os ganhos reais precisam ser medidos após publicação; não é um benchmark da nova versão.

## Publicação
Substituir arquivos pela versão do ZIP, revisar git diff e publicar. Verificar o monitor com acessos à vitrine pública, escolha de data, frete, carrinho, cadastro, aceite e reserva, além das telas internas.
