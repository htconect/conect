"""Regressões: somente a última etapa (retirada) exige quitação."""
import ast
import unittest
from datetime import date, datetime, time
from pathlib import Path
from types import SimpleNamespace as NS
from urllib.parse import quote, unquote_plus, urlencode, urlparse, urlunparse, parse_qsl
from test_agenda_operacao_visual_243 import AgendaOperacaoVisualTest
from test_parceria_operacional_visual_245 import dados_teste

TREE=ast.parse(Path(__file__).with_name("app.py").read_text())
DEFS={n.name:n for n in TREE.body if isinstance(n,ast.FunctionDef)}
class Agenda: pass
class Equipe: pass
class RotaInteligente: pass
class RotaInteligenteParada: pass
class HTTPException(Exception): pass

class Query:
    def __init__(self,rows): self.rows=rows
    def filter_by(self,**kw):
        self.rows=[row for row in self.rows if all(getattr(row,k,None)==v for k,v in kw.items())]
        return self
    def with_for_update(self):return self
    def first(self):return self.rows[0] if self.rows else None

class DB:
    def __init__(self,sol):
        self.sol=sol
        self.ag=NS(id=11,empresa_id=sol.empresa_id,solicitacao=sol,solicitacao_id=sol.id,empresa_parceira_id=None,
              status_operacional="pendente",tipo_evento="entrega",data=sol.data_evento,hora_inicio=time(12),
              observacoes_operacionais="")
        self.agendas=[self.ag]
        self.equipe=NS(id=2,empresa_id=sol.empresa_id,ativa=True)
        self.commits=0
        self.criadas=[]
    def query(self,model):
        return Query(self.agendas if model is Agenda else [self.equipe] if model is Equipe else [])
    def commit(self):self.commits+=1

def carregar(**kw):
    nomes=("valor_falta","moeda_br","_erro_encerramento_operacao","atualizar_roteiro","concluir_parada_inteligente")
    nodes=[ast.parse(ast.unparse(DEFS[n])).body[0] for n in nomes]
    for n in nodes:n.decorator_list=[]
    ns=dict(globals(),Request=object,Session=object,Empresa=object,Depends=lambda f:None,Form=lambda x:x,
        get_db=lambda:None,empresa_logada=lambda:None,equipes_visiveis_usuario=lambda req,db,eid:[db.equipe],
        retirada_obrigatoria_ativa=lambda s:False,criar_retirada_apos_entrega=lambda db,ag:db.criadas.append(ag.id),
        RedirectResponse=lambda url,status_code: url,**kw)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),"app.py","exec"),ns)
    return ns

class EncerramentoSaldoTest(unittest.TestCase):
    def setUp(self):
        self.sol=NS(id=10,empresa_id=1,valor=430.30,valor_pago=100.00,data_evento=date(2026,12,11))
        self.db=DB(self.sol)
        self.ns=carregar()
        self.req=NS(headers={"referer":"/painel/reservas?mostrar_entregas=1"},session={"usuario_nome":"Operador"})
    def salvar(self,status="concluido"):
        return self.ns["atualizar_roteiro"](request=self.req,agenda_id=self.db.ag.id,status_operacional=status,
            direcao="",previsao_entrega="",data_evento="",data_operacao="",equipe_id="2",
            link_localizacao="",instrucoes_parceira="",db=self.db,empresa=NS(id=1),confirmar_retirada_obrigatoria=False)
    def test_retirada_propria_post_direto_nao_encerra_com_debito(self):
        self.db.ag.tipo_evento="retirada"
        for status in ("pendente","a_caminho"):
            self.db.ag.status_operacional=status
            antes=vars(self.db.ag).copy()
            r=self.salvar()
            self.assertIn("R$ 330,30",unquote_plus(r))
            self.assertEqual(vars(self.db.ag),antes)
            self.assertEqual(self.db.commits,0)
        self.assertEqual(self.db.criadas,[])
    def test_entrega_com_saldo_encerra_e_cria_retirada(self):
        self.salvar()
        self.assertEqual(self.db.ag.status_operacional,"concluido")
        self.assertEqual(self.db.criadas,[11])
        self.assertEqual(self.db.commits,1)
        self.assertEqual(self.sol.valor_pago,100.00)
    def test_entrega_quitada_encerra_e_cria_retirada(self):
        self.sol.valor_pago=self.sol.valor
        self.salvar()
        self.assertEqual(self.db.ag.status_operacional,"concluido")
        self.assertEqual(self.db.criadas,[11])
        self.assertEqual(self.db.commits,1)
    def test_retirada_integral_e_entrega_concluida_sao_necessarias(self):
        self.db.ag.tipo_evento="retirada"
        self.sol.valor_pago=self.sol.valor
        self.assertIn("antes de concluir a entrega",unquote_plus(self.salvar()))
        self.assertEqual(self.db.commits,0)
        self.db.agendas.append(NS(empresa_id=1,solicitacao_id=10,tipo_evento="entrega",status_operacional="concluido",id=12))
        self.salvar()
        self.assertEqual(self.db.ag.status_operacional,"concluido")
    def test_regra_usada_na_inteligencia_e_antes_das_mutacoes(self):
        cod=ast.unparse(DEFS["concluir_parada_inteligente"])
        self.assertLess(cod.index("_erro_encerramento_operacao("),cod.index("parada.status = 'concluido'"))
        self.assertIn("parada.solicitacao, parada.tipo",cod)
        cod=ast.unparse(DEFS["concluir_operacao_parceira"])
        self.assertLess(cod.index("_erro_encerramento_operacao("),cod.index("item.status_operacional = 'concluido'"))
    def test_ui_card_proprio_e_parceria_entrega_retirada(self):
        base=AgendaOperacaoVisualTest();base.setUp()
        base.sol.valor=430.3
        base.sol.valor_pago=100
        for tipo in ("entrega","retirada"):
            base.agenda.tipo_evento=tipo
            html=base.render("preparar",itens_timeline=[{"tipo_linha":"agenda","agenda":base.agenda}])
            if tipo=="retirada":
                self.assertIn('<option value="concluido" disabled>',html)
                self.assertIn("O encerramento da retirada exige a quitação do saldo.",html)
            else:
                self.assertNotIn('<option value="concluido" disabled>',html)
                self.assertNotIn("O encerramento da retirada exige",html)
            d=dados_teste(valor=430.30,valor_pago=100)
            d["tipo"]=tipo
            html=base.render("preparar",itens_timeline=[{"tipo_linha":"parceria","dados":d,"enviado":False}])
            if tipo=="retirada":
                self.assertNotIn("/parceria/123/concluir",html)
                self.assertIn("Aguardando pagamento</button>",html)
            else:
                self.assertIn("/parceria/123/concluir",html)
                self.assertNotIn("Aguardando pagamento</button>",html)
            self.assertIn("/parceria/123/solicitar-saldo",html)
            d["status"]="concluido"
            for enviado in (True,False):
                html=base.render("preparar",itens_timeline=[{"tipo_linha":"parceria","dados":d,"enviado":enviado}])
                if tipo=="retirada":
                    self.assertIn("Retirada encerrada anteriormente com saldo pendente.",html)
                else:
                    self.assertNotIn("encerrada anteriormente com saldo pendente.",html)
                self.assertIn("/parceria/123/solicitar-saldo",html)

if __name__=="__main__":unittest.main()
