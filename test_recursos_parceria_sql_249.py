"""Integração de estoque compartilhado com as dependências de requirements.txt."""
import unittest
from datetime import date, timedelta, time
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from fastapi import HTTPException
from database import Base
from models import (Empresa, Cliente, ProdutoServico, ProdutoServicoRecurso,
                    ItemProdutoServicoEstoque, Solicitacao, ReservaItem)
import app

class TestRecursosParceriaSQL(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.db = Session(self.engine, autoflush=False)
        self.a = Empresa(nome="Karaokê RJ", slug="krj", modulo_recursos_ativo=True)
        self.b = Empresa(nome="Viviokê", slug="vivi", modulo_recursos_ativo=True)
        self.db.add_all([self.a, self.b]); self.db.flush()
        self.jbl = ItemProdutoServicoEstoque(empresa_id=self.a.id, nome="JBL", quantidade_estoque=3, tipo="acessorio")
        self.mic = ItemProdutoServicoEstoque(empresa_id=self.b.id, nome="Microfone", quantidade_estoque=5, tipo="acessorio")
        self.db.add_all([self.jbl, self.mic]); self.db.commit()
        app.admin_parceria_operacional(self.a.id,self.b.id,"1",db=self.db,ok=True)
        app.admin_compartilhar_recurso(self.a.id,self.jbl.id,self.b.id,1,db=self.db,ok=True)
        self.proxy = self.db.query(ItemProdutoServicoEstoque).filter_by(empresa_id=self.b.id,recurso_origem_id=self.jbl.id).one()
        self.pa = ProdutoServico(empresa_id=self.a.id,nome="Portátil RJ",quantidade_disponivel=5,ativo=True,vitrine_ativo=True)
        self.pb = ProdutoServico(empresa_id=self.b.id,nome="Portátil Vivi",quantidade_disponivel=5,ativo=True,vitrine_ativo=True)
        self.db.add_all([self.pa,self.pb]); self.db.flush()
        for p, r in [(self.pa,self.jbl),(self.pb,self.proxy),(self.pb,self.mic)]:
            self.db.add(ProdutoServicoRecurso(empresa_id=p.empresa_id,produto_id=p.id,item_estoque_id=r.id,quantidade_por_unidade=1))
        self.db.commit()
        self.dia=date.today()+timedelta(days=3)
    def tearDown(self):
        self.db.close(); self.engine.dispose()
    def pedido(self, emp, p, qtd):
        cli=Cliente(empresa_id=emp.id,nome="Teste",identificador=f"c{self.db.query(Cliente).count()}")
        self.db.add(cli); self.db.flush()
        sol=Solicitacao(empresa_id=emp.id,cliente_id=cli.id,produto_id=p.id,data_evento=self.dia,
                         retirada_data=self.dia+timedelta(days=2),hora_inicio=time(18),status="aguardando_aceite")
        self.db.add(sol);self.db.flush()
        self.db.add(ReservaItem(empresa_id=emp.id,solicitacao_id=sol.id,produto_id=p.id,nome=p.nome,quantidade=qtd))
        self.db.commit()
        return sol
    def confirmar(self,emp,pedido):
        app._validar_estoque_antes_de_confirmar(self.db,emp,pedido)
        pedido.status="aceito";self.db.commit()
    def livre(self,emp,recurso,dia=None):
        return max(0,recurso.quantidade_estoque-app._comprometimento_recursos_data(self.db,emp.id,dia or self.dia).get(recurso.id,0))
    def test_primeiro_aceite_e_limite(self):
        self.assertEqual(self.livre(self.a,self.jbl),3)
        self.assertEqual(self.livre(self.b,self.proxy),1)
        vivi=self.pedido(self.b,self.pb,1)
        self.confirmar(self.b,vivi)
        self.assertEqual(self.livre(self.a,self.jbl),2)
        self.assertEqual(self.livre(self.b,self.mic),4)
        self.assertEqual(self.livre(self.b,self.proxy),0)
        a=self.pedido(self.a,self.pa,3)
        with self.assertRaises(HTTPException): self.confirmar(self.a,a)
        self.db.rollback()
        self.assertEqual(self.livre(self.a,self.jbl,self.dia+timedelta(days=1)),2)
        self.assertEqual(self.livre(self.a,self.jbl,self.dia+timedelta(days=2)),3)
        app.admin_compartilhar_recurso(self.a.id,self.jbl.id,self.b.id,0,db=self.db,ok=True)
        self.assertEqual(self.livre(self.a,self.jbl),2)
        vivi.status="cancelada";self.db.commit()
        self.assertEqual(self.livre(self.a,self.jbl),3)
    def test_dona_esgota_estoque(self):
        self.confirmar(self.a,self.pedido(self.a,self.pa,3))
        self.assertEqual(self.livre(self.b,self.proxy),0)
        with self.assertRaises(HTTPException): self.confirmar(self.b,self.pedido(self.b,self.pb,1))
        self.db.rollback()

if __name__=="__main__": unittest.main()
