"""Ações bilaterais com cobrança sempre vinculada à empresa de origem."""
import ast
import re
import unittest
from datetime import date, datetime
from types import SimpleNamespace as NS
from pathlib import Path
from urllib.parse import urlencode
from test_parceria_operacional_visual_245 import dados_teste
from test_agenda_operacao_visual_243 import AgendaOperacaoVisualTest

TREE=ast.parse(Path(__file__).with_name("app.py").read_text())
class HTTPException(Exception):
    def __init__(self,status_code,detail=""):
        self.status_code=status_code;self.detail=detail
class Col:
    def __init__(self,n):self.n=n
    def __eq__(self,v):return lambda a:getattr(a,self.n)==v
class Agenda:
    id=Col("id");empresa_parceira_id=Col("empresa_parceira_id")
class Empresa:pass
class ParceriaOperacional:
    ativa=Col("ativa");empresa_a_id=Col("empresa_a_id");empresa_b_id=Col("empresa_b_id")
class DB:
    def __init__(self):
        self.empresas={i:NS(id=i,nome=n,slug=s,ativa=True) for i,n,s in [(1,"Karaokê RJ","karaokerj"),(2,"Viviokê","vivioke"),(3,"Terceira","terceira")]}
        self.pares=[NS(empresa_a_id=1,empresa_b_id=2,ativa=True)]
        self.sol=NS(id=276,empresa_id=1,valor=750,valor_pago=200,cliente=NS(empresa_id=1,nome="Cliente",telefone="(21) 99999-8888"))
        self.ag=NS(id=7,empresa_id=1,empresa_parceira_id=2,solicitacao=self.sol,status_operacional="pendente",data=date(2026,12,12),observacoes_operacionais="")
        self.commits=0
    def query(self,m):
        class Q:
            def __init__(self,rows):self.rows=rows
            def filter(self,*p):self.rows=[r for r in self.rows if all(f(r) for f in p)];return self
            def filter_by(self,**kw):return self.filter(lambda a:all(getattr(a,k)==v for k,v in kw.items()))
            def with_for_update(self):return self
            def first(self):return self.rows[0] if self.rows else None
            def all(self):return self.rows
        return Q([self.ag] if m is Agenda else self.pares)
    def get(self,m,i):return self.empresas.get(i)
    def commit(self):self.commits+=1

def carregar():
    nomes={"_ids_parceiras_operacionais","_pode_operar_parceria","_agenda_parceira_autorizada",
        "_agenda_parceria_comunicacao_autorizada","montar_mensagem_whatsapp_saldo_operacao",
        "solicitar_saldo_operacao_parceria","iniciar_operacao_parceira","voltar_pendente_operacao_parceira","_retorno_operacao_parceria"}
    nodes=[n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name in nomes]
    # strip decorators/annotations using AST roundtrip, dependencies replaced by doubles
    nodes=[ast.parse(ast.unparse(n)).body[0] for n in nodes]
    for n in nodes:n.decorator_list=[]
    ns=dict(globals(),Request=object,Session=object,Solicitacao=object,Depends=lambda f:None,
          empresa_logada=lambda:None,get_db=lambda:None,or_=lambda *f:lambda a:any(p(a) for p in f),
          contrato_aprovado_para_operacao=lambda s:True,usuario_pode_ver_nao_roteirizados=lambda *a:False,
          equipes_visiveis_usuario=lambda *a:[NS(id=8)],
          valor_falta=lambda s:max(s.valor-s.valor_pago,0),moeda_br=lambda v:f"{v:.2f}",
          _ref_publica=lambda db,s:"token-do-contrato",
          _link_absoluto=lambda req,rota,slug,solicitacao_id:f"https://conect.humiat.com.br/e/{slug}/contrato/{solicitacao_id}",
          agora_utc=lambda:datetime(2026,12,12,12),
          JSONResponse=lambda content,headers=None:content,RedirectResponse=lambda url,status_code: url)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),"app.py","exec"),ns)
    return ns
class ComunicacaoTest(unittest.TestCase):
    def setUp(self):self.db=DB();self.f=carregar();self.req=NS(session={"acesso_total":True,"usuario_nome":"Operador"},headers={"accept":"application/json"})
    def call(self,name,emp,req=None):return self.f[name](7,req or self.req,self.db,self.db.empresas[emp])
    def test_saldo_ambas_as_empresas_e_sentidos(self):
        for dono,executor,slug in [(1,2,"karaokerj"),(2,1,"vivioke")]:
            self.db.ag.empresa_id=self.db.sol.empresa_id=self.db.sol.cliente.empresa_id=dono
            self.db.ag.empresa_parceira_id=executor
            antes=vars(self.db.sol).copy()
            for logada in (dono,executor):
                r=self.call("solicitar_saldo_operacao_parceria",logada)
                self.assertIn(f"/e/{slug}/contrato/token-do-contrato?pagamento=1",r["mensagem"])
                self.assertIn("550.00",r["mensagem"])
                self.assertEqual(r["telefone"],"5521999998888")
            self.assertEqual(vars(self.db.sol),antes)
        self.assertEqual(self.db.commits,0)
    def test_saldo_quitado_e_terceiro(self):
        with self.assertRaises(HTTPException) as exc:self.call("solicitar_saldo_operacao_parceria",3)
        self.assertEqual(exc.exception.status_code,404)
        self.db.sol.valor_pago=750
        for i in (1,2):
            with self.assertRaises(HTTPException) as exc:self.call("solicitar_saldo_operacao_parceria",i)
            self.assertEqual(exc.exception.status_code,409)
    def test_restrito_ou_parceria_desativada(self):
        req=NS(session={"acessos":{"operacao":True}},headers={})
        with self.assertRaises(HTTPException):self.call("solicitar_saldo_operacao_parceria",2,req)
        self.db.ag.equipe_parceira_id=8;self.db.ag.roteiro_parceira_salvo=True
        self.assertTrue(self.call("solicitar_saldo_operacao_parceria",2,req)["ok"])
        self.db.pares[0].ativa=False
        with self.assertRaises(HTTPException):self.call("solicitar_saldo_operacao_parceria",2,req)
    def test_status_compartilhado_e_idempotente(self):
        for i in (1,2):
            r=self.call("iniciar_operacao_parceira",i)
            self.assertEqual(r["status"],"a_caminho")
        self.assertEqual(self.db.commits,1)
        self.assertIn("Karaokê RJ",self.db.ag.observacoes_operacionais)
        self.call("voltar_pendente_operacao_parceira",2)
        self.assertEqual(self.db.ag.status_operacional,"pendente")
        self.call("iniciar_operacao_parceira",2)
        self.assertIn("Viviokê",self.db.ag.observacoes_operacionais)
        self.db.ag.status_operacional="concluido"
        with self.assertRaises(HTTPException):self.call("iniciar_operacao_parceira",1)
    def test_checkout_vincula_conta_da_empresa_do_slug(self):
        n=next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=="infinitepay_criar_checkout")
        s=ast.unparse(n)
        self.assertIn("filter_by(slug=slug, ativa=True)",s)
        self.assertIn("'handle': _infinitepay_handle(empresa)",s)
        self.assertIn("empresa_id=empresa.id, solicitacao_id=item.id",s)
    def test_botoes_e_saldo_ausente(self):
        base=AgendaOperacaoVisualTest();base.setUp()
        d=dados_teste()
        for enviado in (True,False):
            html=base.render("preparar",itens=[],itens_timeline=[{"tipo_linha":"parceria","dados":d,"enviado":enviado}])
            self.assertIn('data-parceria-saldo-url="/painel/reservas/parceria/123/solicitar-saldo"',html)
            self.assertIn('data-parceria-acao="a-caminho"',html)
            self.assertIn("Falta receber: R$ 432099.0",html)
            self.assertNotIn("TOKEN_SECRETO",html)
            self.assertNotIn("987654",html)
        d["saldo_pendente"]=False
        d["status"]="concluido"
        html=base.render("preparar",itens=[],itens_timeline=[{"tipo_linha":"parceria","dados":d,"enviado":False}])
        self.assertNotIn('data-parceria-saldo-url="/painel/reservas/parceria/123/solicitar-saldo"',html)
        self.assertNotIn('data-parceria-acao="a-caminho"',html)
if __name__=="__main__":unittest.main()
