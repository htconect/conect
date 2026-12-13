"""Integração com SQLAlchemy/SQLite: executar em ambiente com requirements.txt."""
import unittest
from datetime import date, time
from types import SimpleNamespace as NS
from unittest.mock import patch
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import Session
from fastapi import HTTPException
from database import Base
from models import Empresa, Cliente, ProdutoServico, Solicitacao, ReservaItem, SolicitacaoOpcional, Agenda, Equipe
import app


class ParceriaSQLTest(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.db = Session(self.engine, autoflush=False)
        self.dia = date(2026,12,11)
        self.a = Empresa(nome="KRJ",slug="krj")
        self.b = Empresa(nome="Viviokê",slug="vivi")
        self.c = Empresa(nome="Outra",slug="outra")
        self.db.add_all([self.a,self.b,self.c]); self.db.flush()
        self.sol,self.ag = self.novo_contrato(self.a,"Item exclusivo KRJ")
        self.db.commit()
        app.admin_parceria_operacional(self.a.id,self.b.id,"1",db=self.db,ok=True)
        self.req = NS(session={"acesso_total": True, "usuario_nome":"Teste"},headers={},
                      query_params={"mostrar_entregas":"1","mostrar_concluidas":"1"})
    def tearDown(self):
        self.db.close(); self.engine.dispose()
    def novo_contrato(self,emp,nome):
        cl=Cliente(empresa_id=emp.id,nome="Cliente",identificador=nome,telefone="21999998888")
        p=ProdutoServico(empresa_id=emp.id,nome=nome,quantidade_disponivel=5,ativo=True)
        self.db.add_all([cl,p]);self.db.flush()
        sol=Solicitacao(empresa_id=emp.id,cliente_id=cl.id,produto_id=p.id,data_evento=self.dia,
                        hora_inicio=time(18),hora_fim=time(23),status="reserva_confirmada",
                        valor=500,valor_pago=100,local="Rua Teste",bairro="Centro")
        self.db.add(sol);self.db.flush()
        self.db.add_all([ReservaItem(empresa_id=emp.id,solicitacao_id=sol.id,produto_id=p.id,nome=nome,quantidade=1),
                        SolicitacaoOpcional(empresa_id=emp.id,solicitacao_id=sol.id,nome="Pedestal",quantidade=2,valor_total=50)])
        ag=Agenda(empresa_id=emp.id,solicitacao_id=sol.id,data=self.dia,hora_inicio=time(15),
                  titulo=nome,tipo_evento="entrega",status_operacional="pendente")
        self.db.add(ag);self.db.flush()
        return sol,ag
    def atribuir(self,ag,origem,destino):
        return app.atualizar_roteiro(request=self.req,agenda_id=ag.id,direcao="",previsao_entrega="15:00",
                data_evento="",data_operacao=self.dia.isoformat(),status_operacional="pendente",
                equipe_id=f"empresa:{destino.id}",link_localizacao="",instrucoes_parceira="Montar na sala",
                db=self.db,empresa=origem)
    def lista(self,emp,mostrar_parcerias=True):
        params=dict(self.req.query_params)
        if not mostrar_parcerias:
            params["filtro_parcerias_aplicado"]="1"
        req=NS(session=self.req.session,headers=self.req.headers,query_params=params)
        with patch.object(app.templates,"TemplateResponse",side_effect=lambda nome,ctx,**kw:ctx), patch.object(app,"_anexar_analise_estoque",side_effect=lambda db,itens:itens):
            ctx=app.preparar_reservas(req,data_inicial=self.dia.isoformat(),
                                      data_final=self.dia.isoformat(),db=self.db,empresa=emp)
        return [l for l in ctx["itens_timeline"] if l["tipo_linha"]=="parceria"]
    def test_bilateral_sem_catalogo_sem_copia_e_sem_valores(self):
        self.assertEqual(self.db.query(ProdutoServico).filter_by(empresa_id=self.b.id).count(),0)
        self.assertEqual(self.atribuir(self.ag,self.a,self.b).status_code,303)
        self.assertEqual(self.ag.empresa_id,self.a.id)
        self.assertEqual(self.ag.empresa_parceira_id,self.b.id)
        self.assertEqual(self.db.query(Solicitacao).count(),1)
        self.assertEqual(self.sol.valor,500)
        self.assertEqual(self.sol.valor_pago,100)
        self.assertTrue(self.lista(self.a)[0]["enviado"])
        recebida=self.lista(self.b)[0]
        self.assertFalse(recebida["enviado"])
        self.assertEqual(recebida["dados"]["opcionais"],[{"nome":"Pedestal","quantidade":2}])
        self.assertNotIn("valor",recebida["dados"])
        self.assertEqual(self.lista(self.c),[])
        self.assertEqual(self.lista(self.a,mostrar_parcerias=False),[])
        self.assertEqual(self.lista(self.b,mostrar_parcerias=False),[])
        self.assertEqual(self.ag.empresa_parceira_id,self.b.id)
        self.assertTrue(self.lista(self.a)[0]["enviado"])
        with self.assertRaises(HTTPException):
            app._agenda_parceira_autorizada(self.db,self.req,self.c,self.ag.id)
        app.concluir_operacao_parceira(self.ag.id,self.req,db=self.db,empresa=self.b)
        self.assertEqual(self.ag.status_operacional,"concluido")
        retirada=self.db.query(Agenda).filter_by(solicitacao_id=self.sol.id,tipo_evento="retirada").one()
        self.assertEqual(retirada.empresa_id,self.a.id)
        self.assertIsNone(retirada.empresa_parceira_id)
        retirada.empresa_parceira_id=self.b.id
        self.db.commit()
        r=app.concluir_operacao_parceira(retirada.id,self.req,db=self.db,empresa=self.b)
        self.assertIn("op_erro",r.headers["location"])
        self.assertEqual(retirada.status_operacional,"pendente")
        self.sol.valor_pago=self.sol.valor
        self.db.commit()
        app.concluir_operacao_parceira(retirada.id,self.req,db=self.db,empresa=self.b)
        self.assertEqual(retirada.status_operacional,"concluido")
        self.assertEqual(self.ag.empresa_parceira_id,self.b.id)
        sol2,ag2=self.novo_contrato(self.b,"Item exclusivo Viviokê");self.db.commit()
        self.atribuir(ag2,self.b,self.a)
        self.assertEqual(ag2.empresa_parceira_id,self.a.id)
        self.assertEqual(self.db.query(Solicitacao).count(),2)
    def test_roteiro_parceira_independente(self):
        self.b.modulo_equipes_ativo=True
        eq=Equipe(empresa_id=self.b.id,nome="Equipe Vivi",ativa=True)
        errada=Equipe(empresa_id=self.a.id,nome="Equipe KRJ",ativa=True)
        self.db.add_all([eq,errada]);self.db.commit()
        self.atribuir(self.ag,self.a,self.b)
        with self.assertRaises(HTTPException):
            app.roteirizar_operacao_parceira(self.ag.id,self.req,self.dia.isoformat(),"12:00",errada.id,db=self.db,empresa=self.b)
        resposta=app.roteirizar_operacao_parceira(self.ag.id,self.req,self.dia.isoformat(),"18:01",eq.id,db=self.db,empresa=self.b)
        self.assertIn("op_erro",resposta.headers["location"])
        self.assertFalse(self.ag.roteiro_parceira_salvo)
        app.roteirizar_operacao_parceira(self.ag.id,self.req,self.dia.isoformat(),"12:00",eq.id,db=self.db,empresa=self.b)
        self.assertEqual(self.ag.equipe_parceira_id,eq.id)
        self.assertIsNone(self.ag.equipe_id)
        self.assertEqual(self.sol.hora_inicio,time(18))
        self.assertEqual(self.ag.hora_inicio,time(12))
        for emp in (self.a,self.b):
            self.assertEqual(self.lista(emp)[0]["dados"]["hora"],time(12))
            self.assertEqual(self.lista(emp)[0]["dados"]["equipe_parceira_nome"],eq.nome)

    def test_migracao_idempotente(self):
        app._garantir_schema_parceria_operacional(self.engine)
        app._garantir_schema_parceria_operacional(self.engine)
        self.assertTrue({"empresa_parceira_id","instrucoes_parceira","equipe_parceira_id","roteiro_parceira_salvo"} <= {x["name"] for x in inspect(self.engine).get_columns("agenda")})
        old=create_engine("sqlite:///:memory:")
        with old.begin() as conn:
            conn.execute(text("CREATE TABLE empresas (id INTEGER PRIMARY KEY)"))
            conn.execute(text("CREATE TABLE equipes (id INTEGER PRIMARY KEY)"))
            conn.execute(text("CREATE TABLE agenda (id INTEGER PRIMARY KEY, empresa_id INTEGER)"))
            conn.execute(text("INSERT INTO agenda (id,empresa_id) VALUES (1,1)"))
        app._garantir_schema_parceria_operacional(old)
        app._garantir_schema_parceria_operacional(old)
        with old.connect() as conn:
            self.assertIsNone(conn.execute(text("SELECT empresa_parceira_id FROM agenda")).scalar())
        old.dispose()


if __name__ == "__main__":
    unittest.main()
