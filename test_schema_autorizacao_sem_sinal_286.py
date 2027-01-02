"""Regressões da migração obrigatória no startup leve do Render."""
import ast
import sqlite3
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock, MagicMock

TREE = ast.parse(Path(__file__).with_name("app.py").read_text())
FUNCS = {n.name:n for n in TREE.body if isinstance(n,ast.FunctionDef)}

def carregar(nome, ns):
    f = ast.parse(ast.unparse(FUNCS[nome])).body[0]
    f.decorator_list = []
    exec(compile(ast.Module(body=[f],type_ignores=[]),"app.py","exec"),ns)
    return ns[nome]

class SQLiteBind:
    dialect = NS(name="sqlite")
    def __init__(self, db):
        self.db = db
    @contextmanager
    def begin(self):
        self.db.execute("BEGIN")
        try:
            yield self.db
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

def sqlite_inspect(conn):
    return NS(get_columns=lambda tabela:
              [{"name":row[1]} for row in conn.execute(f"PRAGMA table_info({tabela})")])

class TestSchemaSemSinal(unittest.TestCase):
    def test_banco_legado_migrado_sem_alterar_financeiro_e_idempotente(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
          CREATE TABLE solicitacoes(id INTEGER PRIMARY KEY, sinal REAL, valor REAL, valor_pago REAL);
          INSERT INTO solicitacoes VALUES (21,100,350,0),(22,100,500,100);
        """)
        migrar = carregar("_garantir_schema_autorizacao_sem_sinal",
                          dict(text=lambda x:x, inspect=sqlite_inspect,logger=Mock()))
        bind = SQLiteBind(db)
        migrar(bind)
        self.assertEqual(db.execute("SELECT * FROM solicitacoes ORDER BY id").fetchall(),
                         [(21,100,350,0,None,None),(22,100,500,100,None,None)])
        db.execute("UPDATE solicitacoes SET sinal_dispensado_em='2026-12-30 12:00:00', sinal_dispensado_por='Junior' WHERE id=21")
        db.commit()
        migrar(bind)
        self.assertEqual(db.execute("SELECT * FROM solicitacoes WHERE id=21").fetchone(),
                         (21,100,350,0,"2026-12-30 12:00:00","Junior"))

    def test_postgresql_aplica_so_coluna_faltante_com_lock_e_commit(self):
        conn=Mock()
        bind=MagicMock()
        bind.dialect.name="postgresql"
        bind.begin.return_value.__enter__.return_value=conn
        insp=Mock(return_value=NS(get_columns=lambda t:[{"name":"sinal_dispensado_em"}]))
        migrar=carregar("_garantir_schema_autorizacao_sem_sinal",dict(text=lambda x:x, inspect=insp,logger=Mock()))
        migrar(bind)
        sql=[args[0] for args,kwargs in conn.execute.call_args_list]
        self.assertEqual(sql,["SET LOCAL lock_timeout = '2s'",
                              "SELECT pg_advisory_xact_lock(812285)",
                              "ALTER TABLE solicitacoes ADD COLUMN IF NOT EXISTS sinal_dispensado_por VARCHAR(120)"])
        bind.begin.return_value.__exit__.assert_called_once_with(None,None,None)

    def startup_fixture(self):
        chamadas=[]
        def registrar(nome):
            return Mock(side_effect=lambda *a,**kw:chamadas.append(nome))
        ns=dict(engine=Mock(), logger=Mock(), time_module=Mock(),
                BloqueioProduto=NS(__table__=NS(create=registrar("criar_bloqueio"))))
        nomes=["_garantir_schema_autorizacao_sem_sinal","_garantir_schema_prorrogacao","_garantir_coluna_bloqueio_quantidade",
               "_garantir_schema_contagem_equipamentos_232","_garantir_colunas_v113_criticas",
               "_garantir_schema_parceria_operacional","_garantir_schema_financeiro_simplificado",
               "_garantir_schema_idempotencia_infinitepay","_garantir_schema_avaliacao_caixinha",
               "_garantir_schema_pagamento_quitacao","_garantir_schema_recursos_compartilhados",
               "_garantir_schema_combos_periodo","_iniciar_migracao_duracoes_v116_em_background",
               "_iniciar_migracao_precos_v106_em_background","_iniciar_recuperacao_buscas_em_background",
               "_iniciar_correcao_infinitepay_duplicados_em_background"]
        ns.update({nome:registrar(nome) for nome in nomes})
        ns["_startup_manutencao_habilitada"]=Mock(return_value=False)
        ns["garantir_colunas_novas"]=Mock()
        return carregar("startup",ns),ns,chamadas

    def test_startup_leve_migra_antes_de_qualquer_background(self):
        startup,ns,chamadas=self.startup_fixture()
        startup()
        self.assertEqual(chamadas[0],"_garantir_schema_autorizacao_sem_sinal")
        ns["_garantir_schema_autorizacao_sem_sinal"].assert_called_once_with(ns["engine"])
        ns["_iniciar_recuperacao_buscas_em_background"].assert_called_once()
        ns["garantir_colunas_novas"].assert_not_called()

    def test_startup_nao_abre_se_migracao_falhar(self):
        startup,ns,_=self.startup_fixture()
        ns["_garantir_schema_autorizacao_sem_sinal"].side_effect=RuntimeError("DDL falhou")
        with self.assertRaisesRegex(RuntimeError,"DDL falhou"):
            startup()
        ns["_iniciar_recuperacao_buscas_em_background"].assert_not_called()

    def test_startup_repete_conflito_de_lock(self):
        startup,ns,_=self.startup_fixture()
        erro=RuntimeError("lock timeout")
        erro.orig=NS(pgcode="55P03")
        ns["_garantir_schema_autorizacao_sem_sinal"].side_effect=[erro,None]
        startup()
        self.assertEqual(ns["_garantir_schema_autorizacao_sem_sinal"].call_count,2)
        ns["time_module"].sleep.assert_called_once_with(0.5)
        ns["_iniciar_recuperacao_buscas_em_background"].assert_called_once()

if __name__=="__main__":
    unittest.main()
