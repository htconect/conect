# Conect 1.0.262 — comunicação e saldo bilateral em parcerias
Base 1.0.261.

Cards enviados e recebidos possuem Previsão, A caminho (seleção de contato e WhatsApp), marcação sem mensagem, retorno a pendente e solicitação do saldo quando houver. A caminho é salvo no mesmo card compartilhado e auditado com empresa e usuário; a executora também abre navegação/ETA, quando disponível. A origem pode comunicar sem iniciar navegação da outra equipe. Encerramento permanece com a executora.

O botão de saldo consulta o servidor somente quando clicado. A autorização verifica empresa dona ou executora ativa autorizada, contrato aprovado, vínculo de equipe e titularidade. Não aceita slug, valor, conta ou token enviados pelo navegador. Utiliza a empresa dona do contrato e o link público permanente já usado pela operação própria. O cliente paga via InfinitePay/PIX da origem; não cria checkout novo ao solicitar, não registra pagamento nem permite editar financeiro. O link é o mesmo disponibilizado ao cliente (página pública do contrato), não acesso administrativo. Apenas indicador de saldo é incluído no DTO da tela; valor e link são entregues exclusivamente ao operador autorizado quando solicita a mensagem. Nenhuma alteração de schema.

Compilação Python, 91 testes locais aprovados, sintaxe JavaScript conferida. Testes isolados de ambos os sentidos e renderização; não testado com banco de produção ou uma cobrança real.
