# Conect 1.0.245 — Parceria operacional bilateral

## Configuração e uso
1. No administrador geral, abra o cadastro da Karaoke RJ.
2. Em **Parcerias operacionais**, selecione Viviokê e clique em Ativar parceria. O vínculo é bilateral.
3. No painel da origem, abra Operação, expanda a entrega (ou retirada) pendente e selecione a empresa parceira em **Responsável**, em vez de equipe própria. Informe data/hora e, se quiser, instruções estritamente operacionais; salve.
4. No painel da executora, abra Operação no mesmo período, com Entregar/Retirar habilitado e situação Todos ou Roteirizados. O card recebido independe da equipe local; autorização da fila de parceria: administrador da empresa ou operador com acesso à Operação e permissão de visualizar não roteirizados.
5. Abra o card para verificar itens, opcionais, componentes, endereço, CEP, complemento, responsável e telefones, horário, instruções e links de navegação. O botão Ver contrato operacional abre a mesma informação, somente leitura.
6. A empresa executora pode marcar A caminho, retornar a pendente ou concluir. A situação é a mesma nas duas empresas, sem copiar o contrato. Se ainda pendente, a origem pode recolher a operação e voltar a selecionar equipe própria. A conclusão da entrega segue a criação normal da retirada, que permanece na origem até eventual nova atribuição.

## Regras
- A empresa de origem continua sendo dona do contrato, estoque, catálogo, valor, pagamentos e cliente. A executora não precisa ter nenhum item equivalente no próprio catálogo. Não é gerado repasse financeiro nem nova solicitação.
- Não são fornecidos valores, saldo, PIX, CPF, documento PDF completo, pagamentos, tokens de contrato, links de cobrança nem acesso ao cadastro da outra empresa.
- Observações livres do contrato não são copiadas, pois podem conter dados de cobrança. Use o campo de instruções à parceira para enviar orientações de entrega, sem valores.
- A retirada com pendência financeira continua bloqueada de acordo com a regra anterior. A parceira recebe apenas mensagem genérica de liberação pela origem, sem valores.
- A delegação é por etapa. Não altera a Agenda Principal de locações, nem a contagem financeira. A fila de Operação exibe as etapas recebidas/enviadas junto ao restante.
- Uma operação compartilhada fica fora da rota inteligente local; se havia rota planejada, recalcule-a. O cálculo de deslocamentos utiliza apenas a equipe própria. A parceria não entra nesta versão no cálculo da Inteligência da executora.
- Somente o administrador geral habilita e desabilita a parceria. Desativação exige recolher/concluir as etapas pendentes. Terceiros não têm acesso.

## Banco e implantação
A migração do startup leve cria a tabela parcerias_operacionais, duas colunas opcionais em agenda e índice. É aditiva e idempotente, não transfere nem regrava contratos existentes. Não é necessário executar SQL manualmente.

Commit: Conect 1.0.245 - Parceria operacional bilateral sem repasse financeiro

## Validação
22 testes locais passaram: cinco de cadastro de equipe, cinco de renderização da versão anterior, cinco de privacidade e renderização da parceria e sete de regras de acesso/transições com dados simulados. Python compilado. O teste de integração real em SQLite, test_parceria_operacional_sql_245.py, foi incluído, mas não pôde ser executado neste ambiente devido à indisponibilidade de SQLAlchemy. Antes de usar em contratos reais, execute-o em ambiente com as dependências do projeto e valide o deploy e o fluxo bilateral com contrato de teste.
