# Conect 1.0.281 — Frete de curta distância e prevenção/diagnóstico de memória

## Frete

- O cálculo anterior rejeitava rotas menores que 200 metros em três pontos da lógica. Agora aceita distâncias reais de pelo menos 1 metro, mantém a validação de origem, destino e CEP, rejeita zero e valores inválidos. A apresentação preserva a precisão em metros.
- Para 170 m, o resultado é 0,170 km de ida e 0,340 km de ida + volta, multiplicados pelo preço por km configurado. Não altera a tarifa cadastrada.
- Para o CEP 21031670, os logs de 26/12/2026 registraram uma referência postal divergente em 9,9 km. O sistema tenta a outra fonte postal independente, conferindo CEP, município, UF e proximidade com a chegada do Google. Mantém o limite de 2,5 km. A segunda consulta por endereço agora preserva o bairro.
- A rota de número não confirmado permanece sinalizada como estimada. Se ainda não for possível confirmar, continua sob consulta. Não inventa distância ou frete.
- Pedidos previamente marcados como frete pendente não são modificados automaticamente; refazer o cálculo através da vitrine.
- O erro REQUEST_DENIED na busca de CEP por endereço, observado em 24/12, é separado do cálculo de rotas: verificar a configuração da chave de Geocoding API no Google Cloud (o fallback postal continuou funcionando). Não foi alterada a configuração externa.

## Memória

O alerta do Render confirma que houve reinicialização por excesso de memória. O gráfico fornecido mostra crescimento aproximado de 200 MB para 500 MB antes do reinício no dia 24, redução a cerca de 200 MB e novo crescimento a ~400 MB no dia 26. Isso sugere retenção de memória, mas não prova a causa exata. Os logs também demonstram perda da conexão SSL com PostgreSQL e requisições muito longas (até 886 s); a espera pelo banco e outros recursos pode agravar o acúmulo.

Proteções incluídas:
- Limpeza periódica dos registros expirados do limitador de requisições; máximo de 10 mil chaves ativas, sem liberar as chaves ainda em uso.
- Detalhes do monitor de desempenho limitados a 100 por categoria/requisição (configurável, limitado a 200); mantém as contagens e tempos totais, histórico limitado a 300.
- Limpeza de mídias consulta apenas IDs, não carrega todas as imagens em memória.
- Logs MEM (aproximadamente a cada minuto, quando há tráfego monitorado) indicam RSS atual/pico do processo, requisições monitoradas ativas e threads Python. MEM_JUMP registra crescimento de RSS de pelo menos 8 MB durante uma requisição, usando a rota parametrizada. O crescimento simultâneo pode pertencer a outra requisição concorrente: é um indício, não prova causal. Os dados de RSS são do processo, não a métrica completa da instância Render.
- Configurações opcionais: PERFORMANCE_MEMORY_MONITORING=false desliga a coleta; PERFORMANCE_MEMORY_JUMP_MB ajusta o limiar; PERFORMANCE_MAX_DETAILS ajusta o máximo de detalhes. Mantém o monitor de desempenho existente.
- Não altera planos, banco, credenciais, mídia real nem pagamentos. Não exige migração.

## Validação
Testes offline com respostas Google/postais simuladas, testes do monitor e regressões de versões anteriores. Ainda falta validar com as credenciais reais do Google e observar a memória em produção após a instalação.
