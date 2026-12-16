const assert = require('node:assert/strict');
const caminho = './static/js/fila-previsoes.js';
const {telefoneWhatsApp,montarFila,montarMensagem,calcularJanela} = require(caminho);
const botao = (id, extras={}) => ({dataset:{
  filaPrevisao:'1',tipo:'entrega',filaId:String(id),filaData:'17/12/2026',
  filaHora:'14:30',previsaoEventoData:'17/12/2026',previsaoEventoHora:'18:00',previsaoEmpresa:'Karaokê RJ',clienteNome:'Cliente '+id,clienteContrato:'Cliente '+id,
  filaTel:'(21) 99999-8888',localNome:'Local',localTel:'21988887777',
  msg:encodeURIComponent('Olá, Cliente '+id+'.\n\nPrevisão da equipe.'),...extras
}});
assert.equal(telefoneWhatsApp('55 21 99999-8888'),'5521999998888');
assert.equal(telefoneWhatsApp('21999998888'),'5521999998888');
assert.equal(telefoneWhatsApp('123'),'');
const dados = montarFila([botao(1),botao(1),botao(2,{tipo:'retirada'}),botao(3,{filaTel:'',localTel:''}),
  botao(4,{filaHora:'25:00'}),botao(5,{filaTel:'',clienteTel:'12345678900'}),botao(6,{filaPrevisao:'0'})]);
assert.deepEqual(dados.fila.map(i=>i.id),['1','5']);
assert.equal(dados.semTelefone,1);
assert.equal(dados.semPrevisaoValida,1);
assert.equal(dados.fila[1].contatos[0].rotulo,'Responsável no local');
assert.match(montarMensagem(dados.fila[0],dados.fila[0].contatos[1]),/^Olá, Local!/);
assert.match(montarMensagem(dados.fila[0],dados.fila[0].contatos[0]),/17\/12\/2026[\s\S]*14:00 e 15:00/);

// A mensagem não depende de texto legado; ignora inclusive corpo duplicado e
// marcações copiadas de editores. A janela aparece uma única vez.
const duplicada = montarFila([botao(42, {
  filaHora:'08:30', clienteNome:'Cliente Teste ', clienteContrato:'Cliente Teste',
  msg:encodeURIComponent('Olá, Cliente Teste .\nEstamos nos preparando para sair.\n*Entrega:*&#x20;17/12/2026\nOlá, Cliente Teste .\nEstamos nos preparando para sair.')
})]).fila[0];
const previsao = montarMensagem(duplicada, duplicada.contatos[0]);
assert.equal(previsao, 'Olá, Cliente Teste!\n\nNossa previsão de chegada para a entrega do seu equipamento no dia 17/12/2026 é entre 08:00 e 09:00.\n\nEsse intervalo é estimado e poderá sofrer alterações.\n\n📢 Esta é uma mensagem automática. Não é necessário confirmar o recebimento.\n\nPedimos que responda apenas se houver algum impedimento para receber o equipamento nesse período, para que possamos avaliar um ajuste com antecedência.\n\nEquipe Karaokê RJ');
assert.equal((previsao.match(/Olá,/g)||[]).length,1);
assert.equal((previsao.match(/17\/12\/2026/g)||[]).length,1);
assert.doesNotMatch(previsao, /08:30|preparando|deslocamento|&#|\*/);
assert.match(montarMensagem({...duplicada,hora:'00:10',horaEvento:'00:20',empresa:'Viviokê'}, {nome:'Responsável J. Silva'}), /23:40 de 16\/12\/2026 e 00:20 de 17\/12\/2026[\s\S]*Equipe Viviokê/);
assert.equal(montarMensagem({...duplicada,data:'31/02/2026'},duplicada.contatos[0]),'');
assert.equal(montarMensagem({...duplicada,hora:''},duplicada.contatos[0]),'');
// O horário do evento é um teto, não o centro da previsão.
assert.match(montarMensagem({...duplicada,horaEvento:'08:45'},duplicada.contatos[0]),/08:00 e 08:45/);
assert.match(montarMensagem({...duplicada,horaEvento:'08:30'},duplicada.contatos[0]),/08:00 e 08:30/);
assert.equal(montarMensagem({...duplicada,horaEvento:'08:00'},duplicada.contatos[0]),'');
assert.equal(montarMensagem({...duplicada,horaEvento:''},duplicada.contatos[0]),'');
assert.match(montarMensagem({...duplicada,data:'16/12/2026',hora:'23:50',horaEvento:'00:05'},duplicada.contatos[0]),/23:20 de 16\/12\/2026 e 00:05 de 17\/12\/2026/);
assert.match(montarMensagem({...duplicada,data:'16/12/2026',hora:'16:00',horaEvento:'08:00'},duplicada.contatos[0]),/16\/12\/2026 é entre 15:30 e 16:30/);
const recusadas = montarFila([botao(90,{previsaoEventoHora:'13:00'}),botao(91,{previsaoEventoData:''})]);
assert.equal(recusadas.fila.length,0);
assert.equal(recusadas.semPrevisaoValida,2);
// Simula a interface sem abrir WhatsApp real.
const ids = {};
function elemento() {
  return {hidden:false,disabled:false,textContent:'',value:'',listeners:{},children:[],
    addEventListener(n,f){this.listeners[n]=f},replaceChildren(){this.children=[]},
    appendChild(x){this.children.push(x)},showModal(){this.open=true},close(){this.open=false},
    click(){if(!this.disabled)this.listeners.click?.()}
  };
}
const opened=[];
let bloquear=false;
global.document = { getElementById: id=>ids[id] ||= elemento(),
  querySelectorAll:()=>[botao(1),botao(7),botao(8)],createElement:()=>elemento() };
global.window = {open:()=>bloquear?null:{opener:{},location:{replace:url=>opened.push(url)},close(){}}};
global.confirm = ()=>true; global.alert=()=>{};
delete require.cache[require.resolve(caminho)];
require(caminho);
ids.iniciarFilaPrevisoes.click();
assert.equal(opened.length,1);
assert.match(decodeURIComponent(opened[0]),/Cliente 1/);
ids.fecharFilaPrevisoes.click(); ids.iniciarFilaPrevisoes.click();
assert.equal(opened.length,1); // retomar não reabre a mesma conversa
ids.proximoFilaPrevisoes.click();
assert.equal(opened.length,2);
assert.match(decodeURIComponent(opened[1]),/Cliente 7/);
bloquear=true;
ids.pularFilaPrevisoes.click();
assert.equal(opened.length,2);
assert.equal(ids.proximoFilaPrevisoes.disabled,true);
bloquear=false;
ids.abrirFilaPrevisoes.click();
assert.equal(opened.length,3);
ids.proximoFilaPrevisoes.click();
assert.equal(opened.length,3); // fim da fila
assert.match(ids.resultadoFilaPrevisoes.textContent,/2 envio\(s\) confirmado\(s\) por você · 1 pulado/);
console.log('OK: telefone, filtro, mensagem, envio manual, próximo, pular, popup bloqueado e encerramento');
