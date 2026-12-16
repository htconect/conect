const assert = require('node:assert/strict');
const caminho = './static/js/fila-previsoes.js';
const {telefoneWhatsApp,montarFila,montarMensagem} = require(caminho);
const botao = (id, extras={}) => ({dataset:{
  filaPrevisao:'1',tipo:'entrega',filaId:String(id),filaData:'17/12/2026',
  filaHora:'14:30',clienteNome:'Cliente '+id,clienteContrato:'Cliente '+id,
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
assert.equal(dados.fila[1].contatos[0].rotulo,'Responsável no local');
assert.match(montarMensagem(dados.fila[0],dados.fila[0].contatos[1]),/^Olá, Local\./);
assert.match(montarMensagem(dados.fila[0],dados.fila[0].contatos[0]),/17\/12\/2026[\s\S]*14:30/);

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
