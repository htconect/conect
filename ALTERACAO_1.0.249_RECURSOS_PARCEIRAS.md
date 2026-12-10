# Conect 1.0.249 — estoque de recursos em parceria

Base: 1.0.248 (roteiro independente da empresa parceira).

## Configuração
1. No ADM geral, abra a empresa dona do recurso (Karaokê RJ).
2. Ative o módulo Recursos nas duas empresas e a parceria operacional entre elas.
3. Em **Recursos compartilhados**, selecione o item físico JBL cadastrado em Recursos, a Viviokê e limite simultâneo 1. Autorizar não reserva nem transfere uma unidade.
4. No painel da Viviokê, em Cadastro > Recursos, confira o item vinculado, somente leitura.
5. Em Produtos e Serviços, crie/edite o produto da Viviokê que usa seu próprio portátil, marque JBL (Karaokê RJ) em recursos e quantidade por locação 1. Não cadastre uma segunda JBL física. Use um novo modelo se a alteração afetar contratos ativos. O mesmo vínculo pode ser selecionado no cadastro de opcionais.
6. Consulte Agenda > Consumo de estoque e Operação > Estoque do dia na data prevista. O saldo para novas reservas considera os dois estoques; o estoque físico continua na dona.

## Regras
- A autorização é direcional; qualquer recurso adicional próprio ativo pode ser disponibilizado a uma parceira. A cota pode ser alterada ou suspensa (0).
- A cota é um teto de uso simultâneo, limitado pela disponibilidade da origem. Várias parceiras disputam as mesmas unidades físicas.
- Reservas confirmadas ocupam o intervalo do sistema, inclusive os dias intermediários. A validação de confirmação bloqueia as mesmas linhas físicas no PostgreSQL.
- Suspender o vínculo ou a parceria não elimina consumo de reservas ativas já confirmadas. Cancelamento/crédito libera segundo os critérios de estoque existentes.
- Não há repasse do contrato nem financeiro; a parceira só recebe a disponibilidade do recurso autorizado e não vê clientes/contratos da dona.
- A migração adiciona coluna nullable e índices de forma idempotente no startup. Nenhuma autorização é criada automaticamente.
- A concessão deve usar o recurso em **Estoque dos itens e opcionais**, não um produto principal avulso como estoque duplicado.
- Se uma composição compartilhada já está em uso em contratos ativos, não pode ser alterada diretamente; crie um novo produto.
- O módulo de recursos deve permanecer ativo nas empresas com vínculos.

## Testes
- test_recursos_parceria_249.py: sete regressões executáveis sem dependências externas.
- test_recursos_parceria_sql_249.py: integração de banco para executar em ambiente com requirements.txt. Não executado nesta entrega por indisponibilidade de SQLAlchemy no ambiente.
- Regresões visuais de Agenda/Operação/Parceria e testes de acesso executados com os interpretadores que disponibilizam as dependências correspondentes.
