"""Idempotência por NSU, recuperação conservadora e regressões da concorrência."""
import ast
import unittest
from datetime import date, datetime, time
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock

TREE = ast.parse(Path(__file__).with_name("app.py").read_text())
FUNCS = {n.name:n for n in TREE.body if isinstance(n,ast.FunctionDef)}
def extrair(nome, **ns):
    func=ast.parse(ast.unparse(FUNCS[nome])).body[0]
    func.decorator_list=[]
    ns={"Session":object,"InfinitePayCobranca":object,**ns}
    exec(compile(ast.Module(body=[func],type_ignores=[]),"app.py","exec"),ns)
    return ns[nome]


class InfinitePayIdempotenciaTest(unittest.TestCase):
    def fixture(self):
        cobranca=NS(id=12,empresa_id=1,solicitacao_id=306,status="PAGO",
            pagamento_id=10,transaction_nsu="trans-1",order_nsu="CONECT-1-306-pedido",
            valor_centavos=23285,tipo_pagamento="restante")
        dados=dict(empresa_id=1,solicitacao_id=306,observacoes="InfinitePay • restante • CONECT-1-306-pedido",
            usuario_registro="InfinitePay",infinitepay_order_nsu=None,valor=232.85,
            data_pagamento=date(2026,12,12),forma_pagamento="pix",comprovante_no_nome_cliente=True,nome_comprovante="Cliente")
        return cobranca,NS(id=10,**dados),NS(id=11,**dados)

    def test_mesma_cobranca_nao_apenas_mesmo_valor(self):
        f=extrair("_duplicado_infinitepay_exato")
        c,a,b=self.fixture()
        self.assertTrue(f(c,a,b))
        for campo,valor in (("observacoes","InfinitePay • restante • OUTRO-NSU"),
                ("empresa_id",2),("solicitacao_id",999),("valor",100),("usuario_registro","Manual"),
                ("data_pagamento",date(2026,12,13)),("infinitepay_order_nsu","outro")):
            _,_,outro=self.fixture()
            setattr(outro,campo,valor)
            self.assertFalse(f(c,a,outro),campo)
        self.assertFalse(f(c,a,a))
        c.transaction_nsu=None
        self.assertFalse(f(c,a,b))

    def test_callback_com_objeto_desatualizado_rele_banco_e_nao_insere(self):
        c,_,_=self.fixture()
        c.status="AGUARDANDO_PAGAMENTO"; c.pagamento_id=None; c.transaction_nsu=None
        item=NS(id=306,empresa_id=1)
        db=Mock()
        db.get.return_value=item
        def refresh(obj, *, with_for_update):
            self.assertTrue(with_for_update)
            if obj is c:
                c.status="PAGO"; c.pagamento_id=10; c.transaction_nsu="trans-1"
        db.refresh.side_effect=refresh
        f=extrair("_registrar_pagamento_infinitepay",Solicitacao=object,logger=Mock())
        self.assertTrue(f(db,c,"trans-1"))
        self.assertEqual(db.refresh.call_count,2)
        db.add.assert_not_called()
        db.commit.assert_called_once()
        self.assertFalse(f(db,c,"outra-transacao"))
        db.rollback.assert_called_once()

    def test_migracao_sqlite_real_com_legados_e_indice_unico(self):
        import sqlite3
        from contextlib import contextmanager
        conn=sqlite3.connect(":memory:")
        self.addCleanup(conn.close)
        conn.execute("CREATE TABLE pagamentos (id INTEGER PRIMARY KEY, valor FLOAT)")
        conn.executemany("INSERT INTO pagamentos (valor) VALUES (?)",[(232.85,),(232.85,)])
        class Bind:
            dialect=NS(name="sqlite")
            @contextmanager
            def begin(self):
                with conn:
                    yield conn
        def inspect(c):
            return NS(get_columns=lambda tabela:[{"name":r[1]} for r in c.execute("PRAGMA table_info("+tabela+")")])
        f=extrair("_garantir_schema_idempotencia_infinitepay",text=lambda sql:sql,inspect=inspect)
        f(Bind()); f(Bind())
        self.assertEqual(conn.execute("SELECT count(*) FROM pagamentos").fetchone()[0],2)
        conn.execute("INSERT INTO pagamentos (valor,infinitepay_order_nsu) VALUES (232.85,'nsu-1')")
        conn.execute("INSERT INTO pagamentos (valor,infinitepay_order_nsu) VALUES (232.85,'nsu-2')")
        with self.assertRaises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO pagamentos (valor,infinitepay_order_nsu) VALUES (232.85,'nsu-1')")
        self.assertEqual(conn.execute("SELECT count(*) FROM pagamentos").fetchone()[0],4)
        self.assertIsNotNone(conn.execute("SELECT name FROM sqlite_master WHERE name='auditoria_pagamentos_infinitepay_duplicados'").fetchone())

    def test_barreira_e_migracao_startup_leve(self):
        cod=ast.unparse(FUNCS["_registrar_pagamento_infinitepay"])
        self.assertLess(cod.index("db.refresh(cobranca, with_for_update=True)"),cod.index("if cobranca.status == 'PAGO'"))
        self.assertIn("infinitepay_order_nsu=cobranca.order_nsu",cod)
        schema=ast.unparse(FUNCS["_garantir_schema_idempotencia_infinitepay"])
        self.assertIn("CREATE UNIQUE INDEX IF NOT EXISTS uq_pagamentos_infinitepay_order_nsu",schema)
        startup=ast.unparse(FUNCS["startup"])
        for f in ("_garantir_schema_idempotencia_infinitepay(engine)","_iniciar_correcao_infinitepay_duplicados_em_background()"):
            self.assertLess(startup.index(f),startup.index("if not _startup_manutencao_habilitada()"))
        repair=ast.unparse(FUNCS["_corrigir_duplicado_infinitepay"])
        self.assertIn("auditoria_pagamentos_infinitepay_duplicados",repair)
        self.assertIn("recalcular_pagamento_solicitacao(db, item)",repair)
        self.assertNotIn("db.delete(b)",repair)


class InfinitePayIntegracaoSQLTest(unittest.TestCase):
    def setUp(self):
        try:
            from sqlalchemy import create_engine, text
            from sqlalchemy.orm import Session
        except ImportError:
            self.skipTest("SQLAlchemy indisponível neste ambiente")
        import app
        from database import Base
        from models import Empresa, Cliente, Solicitacao, Pagamento, InfinitePayCobranca, LancamentoManualFinanceiro, ContaFinanceira, LancamentoBanco
        self.app=app; self.text=text; self.S=Session
        self.Empresa=Empresa; self.Cliente=Cliente; self.Solicitacao=Solicitacao
        self.Pagamento=Pagamento; self.Cobranca=InfinitePayCobranca; self.Mov=LancamentoManualFinanceiro
        self.Conta=ContaFinanceira; self.Banco=LancamentoBanco
        self.engine=create_engine("sqlite://")
        Base.metadata.create_all(self.engine)
        app._garantir_schema_idempotencia_infinitepay(self.engine)
        self.addCleanup(self.engine.dispose)

    def test_limpa_pagamento_e_movimento_sem_apagar_extrato(self):
        d=date(2026,12,12)
        with self.S(self.engine,autoflush=False) as db:
            emp=self.Empresa(nome="KRJ",slug="idempotencia266")
            db.add(emp);db.flush()
            cli=self.Cliente(empresa_id=emp.id,nome="Cliente",identificador="123")
            conta=self.Conta(empresa_id=emp.id,nome="InfinitePay",tipo="cartao")
            banco=self.Conta(empresa_id=emp.id,nome="Banco Principal",tipo="banco")
            db.add_all([cli,conta,banco]); db.flush()
            item=self.Solicitacao(empresa_id=emp.id,cliente_id=cli.id,valor=800,valor_pago=698.55,status="reserva_confirmada",data_evento=d)
            db.add(item);db.flush()
            def pago(nsu):
                p=self.Pagamento(empresa_id=emp.id,solicitacao_id=item.id,data_pagamento=d,valor=232.85,
                    forma_pagamento="pix",observacoes=f"InfinitePay • restante • {nsu}",nome_comprovante="Cliente",
                    comprovante_no_nome_cliente=True,usuario_registro="InfinitePay",conciliado_por="InfinitePay",conciliado_em=datetime.now())
                db.add(p);db.flush()
                db.add(self.Mov(empresa_id=emp.id,conta_id=conta.id,pagamento_id=p.id,data=d,valor=p.valor,
                    descricao=f"Cliente - InfinitePay - contrato #{item.id}",tipo="real",categoria="aluguel",recebido=True))
                return p
            original=pago("nsu-original"); duplicado=pago("nsu-original"); outro=pago("nsu-real-distinto")
            for p,nsu in [(original,"nsu-original"),(outro,"nsu-real-distinto")]:
                db.add(self.Cobranca(empresa_id=emp.id,solicitacao_id=item.id,pagamento_id=p.id,order_nsu=nsu,
                    transaction_nsu="trans-"+nsu,status="PAGO",valor_centavos=23285,tipo_pagamento="restante"))
            extrato=self.Banco(empresa_id=emp.id,conta_id=banco.id,pagamento_id=duplicado.id,data=d,
                historico="PIX",valor=232.85)
            db.add(extrato);db.commit()
            ids=(original.id,duplicado.id,outro.id,item.id,extrato.id)
            self.assertEqual(self.app._corrigir_pagamentos_infinitepay_duplicados(db),1)
            self.assertEqual(self.app._corrigir_pagamentos_infinitepay_duplicados(db),0)
            self.assertEqual({p.id for p in db.query(self.Pagamento).all()},{ids[0],ids[2]})
            self.assertEqual(db.query(self.Mov).count(),2)
            self.assertEqual(db.get(self.Banco,ids[4]).pagamento_id,ids[0])
            self.assertAlmostEqual(db.get(self.Solicitacao,ids[3]).valor_pago,465.70)
            self.assertEqual(db.execute(self.text("SELECT count(*) FROM auditoria_pagamentos_infinitepay_duplicados")).scalar(),1)

    def test_indice_unico_permite_manual_e_bloqueia_mesmo_nsu(self):
        from sqlalchemy.exc import IntegrityError
        with self.S(self.engine) as db:
            def p(nsu):
                return self.Pagamento(empresa_id=1,solicitacao_id=1,data_pagamento=date(2026,12,12),
                    valor=232.85,infinitepay_order_nsu=nsu)
            db.add_all([p(None),p(None),p("nsu-a"),p("nsu-b")]); db.commit()
            db.add(p("nsu-a"))
            with self.assertRaises(IntegrityError): db.commit()
            db.rollback()
            self.assertEqual(db.query(self.Pagamento).count(),4)

if __name__=="__main__": unittest.main()
