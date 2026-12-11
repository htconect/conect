"""Regressões de calendário, seleção de preço e configuração isolada por empresa."""
import ast
import json
import re
import unittest
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace as NS
from test_recursos_parceria_249 import extrair, TREE

ROOT = Path(__file__).parent

class TestCombos252(unittest.TestCase):
    def setUp(self):
        self.ns = dict(date=date, timedelta=timedelta, json=json, re=re)
        constante = next(n for n in TREE.body if isinstance(n, ast.Assign) and
                         any(isinstance(t, ast.Name) and t.id == "COMBOS_PERIODOS" for t in n.targets))
        exec(compile(ast.Module(body=[constante], type_ignores=[]), "app.py", "exec"), self.ns)
        for n in ("_item_elegivel_combo_periodo", "_precos_iniciais_combo_periodo",
                  "_config_inicial_combos_periodo", "_combos_periodo_empresa", "_oferta_combo_data",
                  "_aplicar_combo_catalogo", "_oferta_combo_valida"):
            extrair(n, self.ns)
        self.produtos = [
            NS(id=1,nome="The Voice Básico",vitrine_categoria="",tipo_cadastro="principal"),
            NS(id=2,nome="Karaokê Portátil JBL",vitrine_categoria="",tipo_cadastro="combo"),
            NS(id=3,nome="The Voice iPhone Azul JBL",vitrine_categoria="",tipo_cadastro="combo"),
            NS(id=4,nome="Heineken JBL",vitrine_categoria="",tipo_cadastro="principal"),
            NS(id=5,nome="Fliperama Retrô",vitrine_categoria="",tipo_cadastro="principal"),
            NS(id=6,nome="Just Dance",vitrine_categoria="",tipo_cadastro="principal"),
            NS(id=7,nome="Jukebox PRO",vitrine_categoria="",tipo_cadastro="combo"),
            NS(id=8,nome="Caixa JBL",vitrine_categoria="Individuais",tipo_cadastro="principal"),
            NS(id=9,nome="TV",vitrine_categoria="",tipo_cadastro="opcional"),
            NS(id=10,nome="Outro equipamento",vitrine_categoria="",tipo_cadastro="principal"),
        ]
        self.cfg = self.ns["_config_inicial_combos_periodo"](self.produtos)
        self.emp = NS(vitrine_combos_periodo_json=json.dumps(self.cfg))
        self.oferta = self.ns["_oferta_combo_data"]
    def test_precos_da_arte_e_exclusoes(self):
        for campanha in self.cfg.values():
            p = campanha["precos"]
            self.assertEqual(set(p),{"1","2","3","4","5","6","10"})
            esperado = {"1":(750,950),"2":(850,1050),"3":(850,1050),"4":(850,1050),
                        "5":(750,950),"6":(1100,1300),"10":(750,950)}
            for pid,(res,emp) in esperado.items():
                self.assertEqual(p[pid],{"residencial":res,"empresa":emp})
    def test_dois_dias_e_virada_de_ano(self):
        for data, ini, fim in [(date(2026,12,24),"2026-12-24","2026-12-26"),
                               (date(2026,12,25),"2026-12-24","2026-12-26"),
                               (date(2026,12,31),"2026-12-31","2027-01-02"),
                               (date(2027,1,1),"2026-12-31","2027-01-02")]:
            oferta=self.oferta(self.emp,data)
            self.assertEqual((oferta["inicio"],oferta["retirada_data"],oferta["dias"]),(ini,fim,2))
        for data in [date(2026,12,23),date(2026,12,26),date(2027,1,2)]:
            self.assertIsNone(self.oferta(self.emp,data))
        self.assertIsNone(self.oferta(NS(vitrine_combos_periodo_json=None), date(2026,12,24)))
    def test_catalogo_nao_altera_estoque_e_seleciona_tipo(self):
        dt=date(2026,12,24)
        for tipo,preco in [("residencial",850),("empresa",1050)]:
            oferta=self.oferta(self.emp,dt,tipo)
            itens=[{"produto":p,"disponiveis":0 if p.id==2 else 3,"preco":100,"sob_consulta":True}
                   for p in self.produtos]
            catalogo=self.ns["_aplicar_combo_catalogo"](itens,oferta)
            self.assertEqual([r["produto"].id for r in catalogo],[1,2,3,4,5,6,10])
            reg=catalogo[1]
            self.assertEqual(reg["preco"],preco)
            self.assertEqual(reg["disponiveis"],0)
            self.assertFalse(reg["sob_consulta"])
    def test_sessao_rejeita_preco_antigo_e_item_fora_da_campanha(self):
        dt=date(2026,12,24)
        oferta=self.oferta(self.emp,dt,"empresa")
        validar=self.ns["_oferta_combo_valida"]
        self.assertTrue(validar(self.emp,dt,oferta,[{"produto_id":2}],"empresa"))
        self.assertFalse(validar(self.emp,dt,oferta,[{"produto_id":2}],"residencial"))
        self.assertFalse(validar(self.emp,dt,oferta,[{"produto_id":7}],"empresa"))
        self.cfg["natal"]["precos"]["2"]["empresa"]=1200
        self.emp.vitrine_combos_periodo_json=json.dumps(self.cfg)
        self.assertFalse(validar(self.emp,dt,oferta,[{"produto_id":2}],"empresa"))
    def test_migracao_seed_duas_empresas_e_idempotencia(self):
        import sqlite3
        from collections import namedtuple
        from contextlib import contextmanager
        db=sqlite3.connect(":memory:")
        db.executescript("""CREATE TABLE empresas(id INTEGER,slug TEXT,nome TEXT);
            CREATE TABLE produtos_servicos(id INTEGER,empresa_id INTEGER,nome TEXT,vitrine_categoria TEXT,
                tipo_cadastro TEXT, ativo BOOLEAN,vitrine_ativo BOOLEAN);
            INSERT INTO empresas VALUES(1,'karaokerj','Karaokê RJ'),(2,'vivioke','Viviokê'),(3,'outra','Outra');
            INSERT INTO produtos_servicos VALUES
                (11,1,'Portátil JBL','','principal',1,1),
                (12,1,'Jukebox PRO','','combo',1,1),
                (21,2,'Just Dance','','principal',1,1),
                (31,3,'Fliperama','','principal',1,1);
        """)
        class Conn:
            def execute(self, comando, params=None):
                cursor=db.execute(comando,params or {})
                cols=[c[0] for c in cursor.description or []]
                row=namedtuple("Row",cols) if cols else None
                return NS(all=lambda:[row(*r) for r in cursor.fetchall()] if row else [])
        @contextmanager
        def begin():
            with db: yield Conn()
        engine=NS(begin=begin,dialect=NS(name="sqlite"))
        self.ns.update(text=lambda x:x, inspect=lambda c:NS(get_columns=lambda t:[
            {"name":r[1]} for r in db.execute("PRAGMA table_info("+t+")")]))
        migrar=extrair("_garantir_schema_combos_periodo",self.ns)
        migrar(engine)
        dados=dict(db.execute("SELECT id,vitrine_combos_periodo_json FROM empresas"))
        self.assertEqual(json.loads(dados[1])["natal"]["precos"],{"11":{"residencial":850,"empresa":1050}})
        self.assertEqual(json.loads(dados[2])["ano_novo"]["precos"],{"21":{"residencial":1100,"empresa":1300}})
        self.assertIsNone(dados[3])
        db.execute("UPDATE empresas SET vitrine_combos_periodo_json='{}' WHERE id=1")
        db.commit()
        migrar(engine)
        self.assertEqual(db.execute("SELECT vitrine_combos_periodo_json FROM empresas WHERE id=1").fetchone()[0],"{}")
        db.close()
    def test_configuracao_produto_e_lista_sem_resumo_diario(self):
        f=(ROOT/"templates/admin/produto_form.html").read_text()
        self.assertIn("/combos-periodo",f)
        self.assertIn('name="{{ chave }}_valor_empresa"',f)
        self.assertNotIn('aria-label="Resumo diário"',(ROOT/"templates/admin/solicitacoes.html").read_text())

if __name__=="__main__": unittest.main()
