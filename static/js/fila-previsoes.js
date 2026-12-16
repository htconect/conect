/* Fila de previsões das entregas já roteirizadas e visíveis na Operação.
 * O WhatsApp não informa ao Conect se uma mensagem foi enviada: somente o
 * operador confirma. Nunca disparar uma mensagem automaticamente. */
(function () {
  'use strict';

  function telefoneWhatsApp(valor) {
    let tel = String(valor || '').replace(/\D/g, '');
    if (tel.length === 10 || tel.length === 11) tel = '55' + tel;
    return /^55[1-9]\d{9,10}$/.test(tel) ? tel : '';
  }

  function montarFila(botoes) {
    const fila = [], usados = new Set();
    let semTelefone = 0, semPrevisaoValida = 0;
    for (const botao of botoes) {
      const d = botao.dataset;
      if (d.filaPrevisao !== '1' || d.tipo !== 'entrega' || !d.filaId || usados.has(d.filaId)) continue;
      usados.add(d.filaId);
      const item = {id: d.filaId, nome: d.clienteContrato || d.clienteNome || 'Cliente',
        data: d.filaData, hora: d.filaHora, empresa: d.previsaoEmpresa || '',
        dataEvento: d.previsaoEventoData, horaEvento: d.previsaoEventoHora};
      if (!calcularJanela(item)) { semPrevisaoValida++; continue; }
      const contatos = [];
      function adicionar(rotulo, nome, bruto) {
        const tel = telefoneWhatsApp(bruto);
        if (tel && !contatos.some(c => c.tel === tel)) contatos.push({rotulo, nome: nome || 'cliente', tel});
      }
      // O cliente do contrato vem primeiro. O responsável no local é uma
      // alternativa, inclusive se o telefone do cliente estiver ausente.
      adicionar('Cliente', d.clienteNome, d.filaTel);
      adicionar('Responsável no local', d.localNome, d.localTel);
      if (!contatos.length) { semTelefone++; continue; }
      fila.push({...item, contatos});
    }
    return {fila, semTelefone, semPrevisaoValida};
  }

  function textoSimples(texto, fallback) {
    // Nomes não devem carregar marcações de WhatsApp ou entidades de texto
    // copiadas de um editor rico. Preserva letras, acentos e espaços.
    return String(texto || '').replace(/&(?:#160|#x20|nbsp);/gi, ' ')
      .replace(/[\\*_~`]/g, '').replace(/\s+/g, ' ').trim() || fallback;
  }

  function lerDataHora(data, hora) {
    const partes = /^(\d{2})\/(\d{2})\/(\d{4})$/.exec(data || '');
    const horario = /^([01]\d|2[0-3]):([0-5]\d)$/.exec(hora || '');
    if (!partes || !horario) return null;
    const [, dia, mes, ano] = partes;
    const base = new Date(Date.UTC(Number(ano), Number(mes) - 1, Number(dia), Number(horario[1]), Number(horario[2])));
    return base.getUTCDate() === Number(dia) && base.getUTCMonth() + 1 === Number(mes)
      && base.getUTCFullYear() === Number(ano) ? base : null;
  }

  const MARGEM_ANTES_MIN = 30, MARGEM_DEPOIS_MIN = 30;

  function calcularJanela(item) {
    // O limite é o início do evento contratado, não a hora roteirizada.
    // Sem limite válido ou com entrega salva após o início, não emitir aviso.
    const base = lerDataHora(item.data, item.hora);
    const limite = lerDataHora(item.dataEvento, item.horaEvento);
    if (!base || !limite || base > limite) return null;
    const inicio = new Date(base.getTime() - MARGEM_ANTES_MIN * 60000);
    const fim = new Date(Math.min(base.getTime() + MARGEM_DEPOIS_MIN * 60000, limite.getTime()));
    return {inicio, fim};
  }

  function montarMensagem(item, contato) {
    const periodo = calcularJanela(item);
    if (!periodo) return '';
    const {inicio, fim} = periodo;
    const pad = v => String(v).padStart(2, '0');
    const dataBr = d => pad(d.getUTCDate()) + '/' + pad(d.getUTCMonth() + 1) + '/' + d.getUTCFullYear();
    const horaBr = d => pad(d.getUTCHours()) + ':' + pad(d.getUTCMinutes());
    const nome = textoSimples(contato.nome, 'cliente').replace(/[.!]+$/, '');
    const empresa = textoSimples(item.empresa, 'Equipe');
    const janela = dataBr(inicio) === dataBr(fim)
      ? 'no dia ' + dataBr(inicio) + ' é entre ' + horaBr(inicio) + ' e ' + horaBr(fim)
      : 'é entre ' + horaBr(inicio) + ' de ' + dataBr(inicio) + ' e ' + horaBr(fim) + ' de ' + dataBr(fim);
    return 'Olá, ' + nome + '!\n\n'
      + 'Nossa previsão de chegada para a entrega do seu equipamento ' + janela + '.\n\n'
      + 'Esse intervalo é estimado e poderá sofrer alterações.\n\n'
      + '📢 Esta é uma mensagem automática. Não é necessário confirmar o recebimento.\n\nPedimos que responda apenas se houver algum impedimento para receber o equipamento nesse período, para que possamos avaliar um ajuste com antecedência.\n\n'
      + (empresa === 'Equipe' ? empresa : 'Equipe ' + empresa);
  }

  if (typeof module !== 'undefined' && module.exports) module.exports = {telefoneWhatsApp, montarFila, montarMensagem, calcularJanela};
  if (typeof window !== 'undefined') window.conectMontarMensagemPrevisao = montarMensagem;
  if (typeof document === 'undefined') return;

  const el = id => document.getElementById(id);
  const iniciar = el('iniciarFilaPrevisoes'), dialog = el('dialogFilaPrevisoes');
  if (!iniciar || !dialog) return;
  const total = el('totalFilaPrevisoes'), progresso = el('progressoFilaPrevisoes');
  const cliente = el('clienteFilaPrevisoes'), nome = el('nomeFilaPrevisoes'), horario = el('horarioFilaPrevisoes');
  const contato = el('contatoFilaPrevisoes'), ajuda = el('ajudaFilaPrevisoes');
  const abrir = el('abrirFilaPrevisoes'), pular = el('pularFilaPrevisoes'), proximo = el('proximoFilaPrevisoes');
  const resultado = el('resultadoFilaPrevisoes'), fechar = el('fecharFilaPrevisoes');
  const dados = montarFila(document.querySelectorAll('#listaRoteirizacao [data-fila-previsao="1"]'));
  const fila = dados.fila;
  let indice = 0, enviados = 0, pulados = 0, aberto = false, iniciada = false;
  total.textContent = ' · ' + fila.length;
  const avisoInvalidas = dados.semPrevisaoValida ? ' · ' + dados.semPrevisaoValida + ' previsão(ões) inválida(s); confira o horário do evento' : '';

  function mostrar() {
    const item = fila[indice];
    aberto = false;
    proximo.disabled = true;
    cliente.hidden = !item;
    resultado.hidden = Boolean(item);
    if (!item) {
      progresso.textContent = 'Fila concluída';
      resultado.textContent = enviados + ' envio(s) confirmado(s) por você · ' + pulados + ' pulado(s)'
        + (dados.semTelefone ? ' · ' + dados.semTelefone + ' sem WhatsApp válido' : '') + avisoInvalidas + '.';
      return;
    }
    progresso.textContent = 'Cliente ' + (indice + 1) + ' de ' + fila.length + ' · ' + enviados + ' enviado(s)' + avisoInvalidas;
    nome.textContent = item.nome;
    horario.textContent = 'Entrega: ' + item.data + ' às ' + item.hora;
    contato.replaceChildren();
    item.contatos.forEach((c, i) => {
      const opt = document.createElement('option');
      opt.value = String(i);
      opt.textContent = c.rotulo + ' · ' + c.nome + ' · +' + c.tel;
      contato.appendChild(opt);
    });
    contato.value = '0';
    ajuda.textContent = 'Envie a mensagem no WhatsApp, volte aqui e toque em Enviei · Próximo.';
    proximo.textContent = indice === fila.length - 1 ? 'Enviei · Finalizar' : 'Enviei · Próximo';
  }

  function abrirWhatsApp() {
    const item = fila[indice];
    const destinatario = item && item.contatos[Number(contato.value)];
    if (!destinatario) return;
    const mensagem = montarMensagem(item, destinatario);
    if (!mensagem) {
      ajuda.textContent = 'Confira a previsão salva e o início do evento; a entrega não pode ultrapassar esse limite.';
      return;
    }
    const url = 'https://wa.me/' + destinatario.tel + '?text=' + encodeURIComponent(mensagem);
    // A abertura acontece somente em um clique real, uma por vez.
    const janela = window.open('about:blank', '_blank');
    if (!janela) {
      ajuda.textContent = 'Permita a abertura do WhatsApp no navegador e toque em Abrir WhatsApp.';
      aberto = false;
      proximo.disabled = true;
      return;
    }
    try {
      janela.opener = null;
      janela.location.replace(url);
    } catch (_) {
      janela.close();
      ajuda.textContent = 'Não foi possível abrir o WhatsApp. Tente novamente.';
      aberto = false;
      proximo.disabled = true;
      return;
    }
    aberto = true;
    proximo.disabled = false;
    ajuda.textContent = 'Depois de enviar a mensagem e voltar ao Conect, confirme para chamar o próximo cliente.';
  }

  function avancar(confirmado) {
    if (!fila[indice] || (confirmado && !aberto)) return;
    if (confirmado) enviados++; else pulados++;
    indice++;
    mostrar();
    if (fila[indice]) abrirWhatsApp();
  }

  iniciar.addEventListener('click', () => {
    if (!fila.length) {
      alert('Nenhuma entrega pendente com previsão salva e WhatsApp válido no filtro atual. Confira a roteirização e o início do evento.' + avisoInvalidas);
      return;
    }
    if (indice >= fila.length) {
      if (!confirm('A fila já foi concluída. Deseja iniciar novamente?')) return;
      indice = enviados = pulados = 0;
      iniciada = false;
    }
    if (!dialog.open) dialog.showModal();
    // Fechar e reabrir não deve chamar o mesmo cliente sem necessidade.
    if (!iniciada) {
      iniciada = true;
      mostrar();
      abrirWhatsApp();
    }
  });
  fechar.addEventListener('click', () => dialog.close());
  abrir.addEventListener('click', abrirWhatsApp);
  contato.addEventListener('change', () => {
    aberto = false;
    proximo.disabled = true;
    ajuda.textContent = 'Toque em Abrir WhatsApp para avisar o contato escolhido.';
  });
  proximo.addEventListener('click', () => avancar(true));
  pular.addEventListener('click', () => avancar(false));
})();
