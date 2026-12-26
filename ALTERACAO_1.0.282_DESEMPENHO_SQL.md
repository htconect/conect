# Conect 1.0.282 — desempenho e remarcação de retirada obrigatória

Base: 1.0.281 (mantém as correções de frete curto e os logs de diagnóstico de memória).

## Vitrine e reserva
- Reaproveita os produtos já lidos para garantir as categorias, sem consultar novamente os nomes.
- Consulta preços por tipo somente para produtos que os utilizam; não busca composição de combos se não há combos.
- Carrega apenas os campos usados no cálculo de consumo físico quando não precisa mostrar os dados dos clientes. Mantém estoque, recursos compartilhados, opcionais e bloqueios verificados no banco.
- Não carrega fotos para gravar oportunidade de frete pendente ou pré-reserva; mantém fotos no fluxo de visualização. Reutiliza o token responsável já validado na própria requisição.

## Operação
- Reutiliza itens/opcionais de contratos já carregados, consultando as demais reservas em lote.
- Reutiliza o snapshot de consumo de parceiros apenas dentro do mesmo cálculo e quando empresas e datas são idênticas. Cada empresa mantém sua regra de disponibilidade e autorização.

## Financeiro
- Consulta pagamentos do período e pagamentos pendentes de conciliação em um único lote; o indicador SQL de período mantém os filtros independentes.
- Reutiliza o extrato para cards somente quando mês, conta e outros filtros coincidem. Títulos (inclusive não reais) continuam incluídos.
- Reaproveita os contratos a receber para a posição sem busca textual; na busca mantém consulta sem o filtro textual.
- Calcula caixinha total e caixinha em conta com duas consultas, sem duplicar o cálculo de pagamentos online. Preserva os critérios de conciliação e os saldos.
- Consultas auxiliares de cards/projeção carregam só as colunas necessárias.

## Retirada obrigatória
- Alterar a data do evento preserva o intervalo de uma reserva por período, inclusive mudando para uma data anterior. O campo da retirada acompanha a data; se escolhido manualmente, prevalece.
- Corrige a sincronização que reinterpretava uma data de retirada já validada comparando com a antiga data do contrato.
- Preserva horários já acordados ao mudar somente as datas, inclusive horários legados; ao alterar horário, duração, extras ou período, segue a validação normal. Mantém a conferência de estoque antes de confirmar a nova data/período de uma reserva ativa.
- Sem alteração de pagamentos e sem migração de banco; nenhuma atualização em produção foi executada.

## Verificação
- Testes regressivos locais sem acesso a banco de produção, compilação Python, análise dos templates Jinja e verificação do ZIP.
- O ambiente local não possui SQLAlchemy/FastAPI instalados: os testes de integração com banco real e métricas efetivas de latência/RSS ficam para o ambiente de homologação/Render. Não há promessa de eliminação do OOM; acompanhar PERF, MEM e MEM_JUMP após implantar.
