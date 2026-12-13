"""Executa as funções reais de autorização e transição em persistência simulada."""
import ast
import unittest
from datetime import date, datetime
from pathlib import Path
from types import SimpleNamespace as NS
from urllib.parse import urlencode, unquote
from fastapi import Depends, Form, HTTPException
from fastapi.responses import RedirectResponse


class Column:
    def __init__(self, name):
        self.name = name
    def __eq__(self, other):
        return lambda item: getattr(item, self.name) == other


class Agenda:
    id = Column("id")
    empresa_parceira_id = Column("empresa_parceira_id")


class Empresa:
    pass


class ParceriaOperacional:
    ativa = Column("ativa")
    empresa_a_id = Column("empresa_a_id")
    empresa_b_id = Column("empresa_b_id")


class Query:
    def __init__(self, rows):
        self.rows = list(rows)
    def filter(self, *pred):
        self.rows = [r for r in self.rows if all(p(r) for p in pred)]
        return self
    def filter_by(self, **kwargs):
        return self.filter(lambda r: all(getattr(r,k)==v for k,v in kwargs.items()))
    def with_for_update(self):
        return self
    def first(self):
        return self.rows[0] if self.rows else None
    def all(self):
        return self.rows


class Session:
    def __init__(self):
        self.empresas = {i:NS(id=i,nome=n,ativa=True) for i,n in enumerate(("KRJ","Viviokê","Terceira"),1)}
        self.pares = [NS(empresa_a_id=1,empresa_b_id=2,ativa=True)]
        self.sol = NS(id=10,empresa_id=1,valor=1234,valor_pago=100,aprovado=True,cliente=NS(empresa_id=1))
        self.agenda = NS(id=9,empresa_id=1,empresa_parceira_id=2,solicitacao_id=10,
                         solicitacao=self.sol,data=date(2026,12,11),status_operacional="pendente",
                         tipo_evento="entrega",observacoes_operacionais="",instrucoes_parceira="Montagem",equipe_id=None,roteirizado=True)
        self.agendas = [self.agenda]
        self.commits = 0
        self.retiradas_criadas = []
    def query(self, modelo):
        return Query(self.agendas if modelo is Agenda else self.pares)
    def get(self, modelo, id):
        return self.empresas.get(id)
    def commit(self):
        self.commits += 1


class ParceriaAcessoTest(unittest.TestCase):
    def setUp(self):
        self.db = Session()
        source = ast.parse(Path(__file__).with_name("app.py").read_text())
        names = {"_pode_operar_parceria","_ids_parceiras_operacionais","_agenda_parceira_autorizada",
                 "_retorno_operacao_parceria","_agenda_parceria_comunicacao_autorizada","iniciar_operacao_parceira","voltar_pendente_operacao_parceira",
                 "concluir_operacao_parceira","recolher_operacao_parceira","_erro_encerramento_operacao","moeda_br"}
        nodes = [n for n in source.body if isinstance(n,ast.FunctionDef) and n.name in names]
        for node in nodes:
            node.decorator_list=[]
        self.ns = dict(globals(), Request=object, get_db=lambda:self.db, empresa_logada=lambda: None,
            or_=lambda *p:lambda item:any(f(item) for f in p),
            usuario_pode_ver_nao_roteirizados=lambda req,db:False,
            contrato_aprovado_para_operacao=lambda sol:sol.aprovado,
            agora_utc=lambda:datetime(2026,12,10,12), valor_falta=lambda sol:sol.valor-sol.valor_pago,
            criar_retirada_apos_entrega=lambda db,item:db.retiradas_criadas.append(item.solicitacao_id))
        exec(compile(ast.Module(body=nodes,type_ignores=[]),"app.py","exec"), self.ns)
        self.request = NS(session={"acesso_total":True,"usuario_nome":"Operador"})
    def call(self,name,empresa_id=2,request=None):
        return self.ns[name](agenda_id=9,request=request or self.request,empresa=self.db.empresas[empresa_id],db=self.db)
    def test_bilateral(self):
        self.assertEqual(self.ns["_ids_parceiras_operacionais"](self.db,1),{2})
        self.assertEqual(self.ns["_ids_parceiras_operacionais"](self.db,2),{1})
        self.assertEqual(self.ns["_ids_parceiras_operacionais"](self.db,3),set())
    def test_terceira_empresa_e_origem_nao_executam_pela_rota_parceira(self):
        for eid in (1,3):
            with self.assertRaises(HTTPException) as ctx:
                self.call("concluir_operacao_parceira",eid)
            self.assertEqual(ctx.exception.status_code,404)
        self.assertEqual(self.db.agenda.status_operacional,"pendente")
    def test_usuario_restrito_bloqueado(self):
        req=NS(session={"acessos":{"operacao":True}})
        with self.assertRaises(HTTPException) as ctx:
            self.call("concluir_operacao_parceira",request=req)
        self.assertEqual(ctx.exception.status_code,403)
    def test_restrito_somente_equipe_parceira_atribuida(self):
        req=NS(session={"acessos":{"operacao":True}})
        self.db.agenda.equipe_parceira_id=17
        self.db.agenda.roteiro_parceira_salvo=True
        self.ns["equipes_visiveis_usuario"]=lambda req,db,eid:[NS(id=18)]
        with self.assertRaises(HTTPException) as ctx:
            self.call("concluir_operacao_parceira",request=req)
        self.assertEqual(ctx.exception.status_code,403)
        self.ns["equipes_visiveis_usuario"]=lambda req,db,eid:[NS(id=17)]
        self.call("iniciar_operacao_parceira",request=req)
        self.assertEqual(self.db.agenda.status_operacional,"a_caminho")

    def test_parceria_desativada_ou_contrato_cancelado(self):
        self.db.pares[0].ativa=False
        with self.assertRaises(HTTPException):
            self.call("concluir_operacao_parceira")
        self.db.pares[0].ativa=True
        self.db.sol.aprovado=False
        with self.assertRaises(HTTPException):
            self.call("concluir_operacao_parceira")
    def test_conclusao_mesmo_card_sem_copia_ou_financeiro(self):
        self.call("iniciar_operacao_parceira")
        self.assertEqual(self.db.agenda.status_operacional,"a_caminho")
        self.call("voltar_pendente_operacao_parceira")
        self.assertEqual(self.db.agenda.status_operacional,"pendente")
        self.call("concluir_operacao_parceira")
        self.call("concluir_operacao_parceira")
        self.assertEqual(self.db.agenda.status_operacional,"concluido")
        self.assertEqual(self.db.agenda.empresa_id,1)
        self.assertEqual(self.db.sol.empresa_id,1)
        self.assertEqual(self.db.sol.valor,1234)
        self.assertEqual(self.db.sol.valor_pago,100)
        self.assertEqual(self.db.retiradas_criadas,[10])
    def test_recolher_somente_origem_pendente(self):
        with self.assertRaises(HTTPException):
            self.call("recolher_operacao_parceira")
        self.call("iniciar_operacao_parceira")
        self.call("recolher_operacao_parceira",1)
        self.assertEqual(self.db.agenda.empresa_parceira_id,2)
        self.call("voltar_pendente_operacao_parceira")
        self.call("recolher_operacao_parceira",1)
        self.assertIsNone(self.db.agenda.empresa_parceira_id)
        self.assertFalse(self.db.agenda.roteirizado)
        with self.assertRaises(HTTPException):
            self.call("concluir_operacao_parceira")
    def test_retirada_com_pendencia_sem_expor_total(self):
        for origem, parceira in ((1,2),(2,1)):
            self.db.sol.empresa_id = self.db.agenda.empresa_id = self.db.sol.cliente.empresa_id = origem
            self.db.agenda.empresa_parceira_id = parceira
            for tipo in ("retirada",):
                self.db.agenda.tipo_evento=tipo
                for status in ("pendente","a_caminho"):
                    self.db.agenda.status_operacional=status
                    response=self.call("concluir_operacao_parceira",parceira)
                    msg=unquote(response.headers["location"])
                    self.assertIn("falta+receber",msg)
                    self.assertNotIn("1234",msg)
                    self.assertIn("1.134,00",msg)
                    self.assertEqual(self.db.agenda.status_operacional,status)
        self.assertEqual(self.db.commits,0)
        self.assertEqual(self.db.retiradas_criadas,[])

    def test_entrega_com_saldo_nos_dois_sentidos(self):
        for origem, parceira in ((1,2),(2,1)):
            self.db.sol.empresa_id = self.db.agenda.empresa_id = self.db.sol.cliente.empresa_id = origem
            self.db.agenda.empresa_parceira_id = parceira
            self.db.agenda.tipo_evento = "entrega"
            self.db.agenda.status_operacional = "pendente"
            self.call("concluir_operacao_parceira",parceira)
            self.assertEqual(self.db.agenda.status_operacional,"concluido")
            self.assertEqual(self.db.sol.valor_pago,100)
        self.assertEqual(self.db.commits,2)

    def test_retirada_quitada_precisa_entrega_concluida(self):
        self.db.sol.valor_pago = self.db.sol.valor
        self.db.agenda.tipo_evento="retirada"
        r=self.call("concluir_operacao_parceira")
        self.assertIn("antes",unquote(r.headers["location"]))
        self.assertEqual(self.db.agenda.status_operacional,"pendente")
        entrega=NS(**(vars(self.db.agenda)|{"id":8,"tipo_evento":"entrega","status_operacional":"pendente"}))
        self.db.agendas.append(entrega)
        self.call("concluir_operacao_parceira")
        self.assertEqual(self.db.agenda.status_operacional,"pendente")
        entrega.status_operacional="concluido"
        self.call("concluir_operacao_parceira")
        self.assertEqual(self.db.agenda.status_operacional,"concluido")


if __name__ == "__main__":
    unittest.main()
