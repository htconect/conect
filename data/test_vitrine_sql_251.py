"""Integração em SQLite, executável com as dependências do projeto instaladas."""
from datetime import timedelta
from sqlalchemy import event
import app
from models import BloqueioProduto
from test_recursos_parceria_sql_249 import TestRecursosParceriaSQL

class TestVitrineSQL251(TestRecursosParceriaSQL):
    def saldo(self, empresa, produto, inicio, fim=None):
        return next(r for r in app._itens_vitrine_publica(
            self.db, empresa, inicio, apenas_disponibilidade=True, fim_exclusivo=fim
        ) if r["produto"].id == produto.id)

    def test_estoque_compartilhado_periodo(self):
        self.confirmar(self.a, self.pedido(self.a,self.pa,3))
        antes = self.dia-timedelta(days=1)
        self.assertEqual(self.saldo(self.b,self.pb,antes)["disponiveis"],1)
        saldo = self.saldo(self.b,self.pb,antes,self.dia+timedelta(days=3))
        self.assertEqual(saldo["disponiveis"],0)
        self.assertEqual(saldo["dia_limite"], self.dia)
        self.assertEqual(self.saldo(self.b,self.pb,self.dia+timedelta(days=2))["disponiveis"],1)

    def test_bloqueio_parcial_e_total(self):
        segundo = self.dia+timedelta(days=1)
        self.db.add(BloqueioProduto(empresa_id=self.a.id, produto_id=self.pa.id,
                    data_inicio=segundo,data_fim=segundo,quantidade=1,ativo=True))
        self.db.commit()
        # A máquina física tem cinco unidades; JBL restringe a três.
        self.assertEqual(self.saldo(self.a,self.pa,self.dia,segundo+timedelta(days=1))["disponiveis"],3)
        self.db.add(BloqueioProduto(empresa_id=self.a.id, produto_id=self.pa.id,
                    data_inicio=segundo,data_fim=segundo,quantidade=None,ativo=True))
        self.db.commit()
        reg = self.saldo(self.a,self.pa,self.dia,segundo+timedelta(days=1))
        self.assertEqual(reg["disponiveis"],0)
        self.assertEqual(reg["dia_limite"],segundo)

    def test_consultas_nao_crescem_por_dia(self):
        self.confirmar(self.b, self.pedido(self.b,self.pb,1))
        contagem=[]
        def medir(*args): contagem.append(1)
        event.listen(self.engine, "before_cursor_execute", medir)
        try:
            app._itens_vitrine_publica(self.db,self.b,self.dia,apenas_disponibilidade=True,ignorar_bloqueio=True)
            n=len(contagem); contagem.clear()
            app._itens_vitrine_publica(self.db,self.b,self.dia,apenas_disponibilidade=True,
                ignorar_bloqueio=True,fim_exclusivo=self.dia+timedelta(days=12))
            self.assertLessEqual(len(contagem),n+1)
        finally:
            event.remove(self.engine,"before_cursor_execute",medir)
