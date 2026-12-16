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
    let semTelefone = 0;
    for (const botao of botoes) {
      const d = botao.dataset;
      if (d.filaPrevisao !== '1' || d.tipo !== 'entrega' || !d.filaId || usados.has(d.filaId)) continue;
      if (!/^\d{2}\/\d{2}\/\d{4}$/.test(d.filaData || '') || !/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(d.filaHora || '')) continue;
      usados.add(d.filaId);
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
      let mensagem = '';
      try { mensagem = decodeURIComponent(d.msg || ''); } catch (_) { /* mensagem padrão */ }
      fila.push({id: d.filaId, nome: d.clienteContrato || d.clienteNome || 'Cliente',
        data: d.filaData, hora: d.filaHora, mensagem, contatos});
    }
    return {fila, semTelefone};
  }

  function montarMensagem(item, contato) {
    const mensagem = (item.mensagem || '').trim();
    const saudacao = 'Olá, ' + contato.nome + '.';
    const corpo = mensagem
      ? (/^Olá,\s*[^.]+\./i.test(mensagem) ? mensagem.replace(/^Olá,\s*[^.]+\./i, () => saudacao) : saudacao + '\n\n' + mensagem)
      : saudacao + '\n\nSegue a previsão de entrega do seu equipamento.';
    // A tela pode estar filtrada por vários dias. A data e a previsão salva
    // sempre acompanham a mensagem cadastrada pela empresa.
    return corpo + '\n\n*Entrega:* ' + item.data + '\n*Horário previsto:* aproximadamente ' + item.hora + '.';
  }

  if (typeof module !== 'undefined' && module.exports) module.exports = {telefoneWhatsApp, montarFila, montarMensagem};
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

  function mostrar() {
    const item = fila[indice];
    aberto = false;
    proximo.disabled = true;
    cliente.hidden = !item;
    resultado.hidden = Boolean(item);
    if (!item) {
      progresso.textContent = 'Fila concluída';
      resultado.textContent = enviados + ' envio(s) confirmado(s) por você · ' + pulados + ' pulado(s)'
        + (dados.semTelefone ? ' · ' + dados.semTelefone + ' sem WhatsApp válido' : '') + '.';
      return;
    }
    progresso.textContent = 'Cliente ' + (indice + 1) + ' de ' + fila.length + ' · ' + enviados + ' enviado(s)';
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
    const url = 'https://wa.me/' + destinatario.tel + '?text=' + encodeURIComponent(montarMensagem(item, destinatario));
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
      alert('Nenhuma entrega pendente com previsão salva e WhatsApp válido no filtro atual. Confira a roteirização.');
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
