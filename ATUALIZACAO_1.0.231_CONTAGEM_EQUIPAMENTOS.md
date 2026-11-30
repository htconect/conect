# Conect 1.0.231 — contagem de equipamentos alugados

## Instalação

Faça backup do banco e do repositório. Extraia este ZIP sobre o projeto Conect 1.0.230, mantendo as variáveis de ambiente e os arquivos locais. A inicialização existente aplica as duas colunas adicionais (sem recriar o banco). Não execute scripts de carga de dados. Faça commit e push para o Render.

## Regra de contagem

- Um contrato continua sendo um registro. A quantidade comercial é a soma das unidades de cada item, inclusive os produtos principais que compõem combos.
- Recursos extras que são equipamentos também contam, inclusive opcionais contratados vinculados a esses recursos. O menu Recursos/Estoque dos itens e opcionais permite selecionar Equipamento alugado, Acessório (não conta), ou Automática (caixas JBL). No modo automático, nomes contendo JBL contam, exceto nomes de acessórios como cabo, microfone, pedestal, fonte, carregador, suporte, bolsa e capa. Revise a classificação dos recursos da empresa antes de usar a nova cobrança.
- Produtos comercializados avulsos continuam contando por unidade. O estoque, o sinal, valores do contrato e pagamentos não são recalculados pela contagem comercial.
- Calendário: cada dia de uso mostra a quantidade; o total do mês considera locações iniciadas no mês, sem multiplicar pelo número de dias. A operação distingue a quantidade de equipamentos nos contratos da quantidade de movimentações de entrega e retirada.
- Filtros, cancelamentos e transferências seguem os critérios anteriores de cada tela.
- Histórico importado: quantidades originais preservadas; quando há registros detalhados no sistema, a contagem utiliza a composição disponível no cadastro atual. Se o cadastro de um combo foi alterado depois da locação, não é possível recuperar sua composição histórica exata a partir dos dados disponíveis. Relatórios históricos podem refletir essa alteração.

## Humiat

Um Humiat por equipamento no primeiro aceite novo, descontando primeiro a franquia gratuita disponível. O restante utiliza créditos comprados ou permanece pendente se o saldo for insuficiente, conforme o fluxo existente. O custo e a parcela gratuita são gravados no aceite para que consultas futuras e quitação não recalcularem o passado. Aceites antigos já processados mantêm os valores originais. A migração protege aceites anteriores ainda não processados de cobrança retroativa. Não há cobrança adicional automática em edições de contratos já aceitos. A taxa da geração de rota é independente e não foi alterada. A API do Conect preserva as chaves antigas para integração; o código externo da Humiat ID não está incluído.

## Validação

- Três testes novos: 10 contratos/15 equipamentos/valor financeiro intacto, combos e opcionais/locações multidia, Humiat gratuito/parcial/pago/pendente/idempotência e ausência de cobrança retroativa.
- Suite completa no ZIP original 1.0.230: 137 passaram, 7 falharam (testes antigos de estoque 219, versão fixa 224 e busca de CEP 162).
- Suite completa na versão 1.0.231: 140 passaram, as mesmas 7 falharam. Nenhuma falha nova detectada.
- Validação local em SQLite e compilação de Python/templates Jinja. Sem acesso ao banco de produção ou deploy no Render; validar migração e primeira cobrança em ambiente de teste antes de produção.
