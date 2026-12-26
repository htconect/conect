"""Regressões locais (sem acessar Render, Postgres ou clientes reais)."""
import ast
import unittest
from datetime import date, time, timedelta, datetime
from types import SimpleNamespace as NS
from test_recursos_parceria_249 import extrair, TREE

def fonte(nome):
    return ast.unparse(next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == nome))

class TestRemarcacaoObrigatoria282(unittest.TestCase):
    def setUp(self):
        self.dia = date(2026, 12, 24)
        self.novo = date(2027, 1, 5)
        ns = dict(Solicitacao=NS, Empresa=NS, date=date, time=time, timedelta=timedelta,
                  datetime=datetime, retirada_obrigatoria_ativa=lambda item: item.retirada_obrigatoria)
        ns["_campos_retirada_edicao"] = extrair("_campos_retirada_edicao", ns)
        self.ajustar = extrair("_data_retirada_reagendada", ns)
        self.preservar = extrair("_horarios_obrigatorios_preservados", ns)
        self.item = NS(retirada_obrigatoria=True, data_evento=self.dia,
                       retirada_data=self.dia+timedelta(days=2), retirada_hora=time(10),
                       hora_inicio=time(12), hora_fim=time(18), duracao_contratada_minutos=360,
                       horas_adicionais=0)
    def test_combo_desloca_periodo_para_frente_e_para_tras(self):
        for novo in [self.novo, date(2026,11,10)]:
            resultado=self.ajustar(self.item, novo, "2026-12-26")
            self.assertEqual(resultado, (novo+timedelta(days=2)).isoformat())
    def test_data_explicita_mantida(self):
        self.assertEqual(self.ajustar(self.item, date(2026,12,20), "2026-12-26", True), "2026-12-26")
        self.assertEqual(self.ajustar(self.item, self.novo, "2027-01-09"), "2027-01-09")
    def test_horario_legado_nao_impede_remarcacao_simples(self):
        self.item.retirada_data=self.dia
        self.item.retirada_hora=time(23)
        self.item.hora_fim=time(23)
        self.item.hora_inicio=time(17)
        p=self.preservar(self.item,time(17),self.novo,360,0,True,"","")
        self.assertEqual(p["hora"],time(23))
        self.assertEqual(p["data"],self.novo)
        self.assertEqual(p["fim"],time(23))
        self.assertTrue(p["obrigatoria"])
        # Alterações de hora ou duração voltam à validação padrão.
        self.assertIsNone(self.preservar(self.item,time(18),self.novo,360,0,True,"",""))
        self.assertIsNone(self.preservar(self.item,time(17),self.novo,360,1,True,"",""))
        self.assertIsNone(self.preservar(self.item,time(17),self.novo,360,0,True,"","21:00"))
    def test_periodo_e_hora_preservados(self):
        p=self.preservar(self.item,time(12),self.novo,360,0,False,"2027-01-07","10:00")
        self.assertEqual(p["data"],date(2027,1,7))
        self.assertEqual(p["hora"],time(10))
        self.assertIsNone(self.preservar(self.item,time(12),self.novo,360,0,False,"2027-01-10","10:00"))
    def test_edicao_nao_reinterpreta_datas_ja_validadas(self):
        f=fonte("salvar_solicitacao_completa")
        self.assertIn("retirada_definida_no_contrato=True", f)
        self.assertIn("periodo_alterado and item.status in STATUS_ESTOQUE_RESERVANTES", f)
        self.assertIn("_validar_estoque_antes_de_confirmar", f)

class TestConsultas282(unittest.TestCase):
    def test_snapshot_parceria_reaproveita_apenas_mesmo_escopo(self):
        class Campo:
            def in_(self, ids): return ids
        R=NS(id=Campo()); E=NS(id=Campo())
        origem=NS(id=10,empresa_id=1)
        empresas=[NS(id=1),NS(id=2)]
        class DB:
            def query(self, modelo):
                return NS(filter=lambda *a:NS(all=lambda:[origem] if modelo is R else empresas))
        consultas=[]
        def consumir(db, ids, dias):
            consultas.append((frozenset(ids),frozenset(dias)))
            return ({}, {}, {})
        ns=dict(Session=object, ItemProdutoServicoEstoque=R, Empresa=E,
                _ids_parceiras_operacionais=lambda db,eid:{1,2}-{eid},
                _consumos_recursos_periodo_lote=consumir,
                _calcular_saldos_parceria_lote=lambda *a:{"empresa":a[0]})
        f=extrair("_saldos_parceria_lote",ns)
        dia=date(2026,12,26)
        vinculos=[NS(id=20,recurso_origem_id=10,empresa_id=2)]
        snap={}
        self.assertEqual(f(DB(),1,[(1,dia)],vinculos,snap),{"empresa":1})
        self.assertEqual(f(DB(),2,[(2,dia)],vinculos,snap),{"empresa":2})
        self.assertEqual(len(consultas),1)
        f(DB(),2,[(2,dia+timedelta(days=1))],vinculos,snap)
        self.assertEqual(len(consultas),2)
        f(DB(),2,[(2,dia)],vinculos,{})
        self.assertEqual(len(consultas),3)
    def test_operacao_reutiliza_so_relacoes_carregadas(self):
        f=fonte("_analises_estoque_lote")
        self.assertIn("'itens' not in inspect(sol).unloaded",f)
        self.assertIn("'opcionais_contrato' not in inspect(sol).unloaded",f)
        self.assertIn("ids_relevantes - itens_carregados.keys()",f)
        self.assertIn("ids_relevantes - opcionais_carregados.keys()",f)
        self.assertIn("reaproveitar_relacoes=True",fonte("preparar_reservas"))
    def test_financeiro_filtros_e_custodia(self):
        f=fonte("financeiro")
        self.assertIn("or_(filtro_pagamentos_mes, Pagamento.conciliado_em.is_(None))",f)
        self.assertIn("if no_periodo",f)
        self.assertIn("inicio == mes_cards_inicio and fim == mes_cards_fim and (not categoria) and (not busca)",f)
        self.assertIn("contratos_receber if not busca else",f)
        self.assertIn("caixinha_custodia, caixinha_em_conta = _saldos_caixinha_custodia",f)
        f=fonte("_saldos_caixinha_custodia")
        self.assertEqual(f.count("db.query("),2)
        self.assertIn("case((em_conta, Pagamento.caixinha_centavos), else_=0)",f)
    def test_vitrine_nao_busca_fotos_ao_gravar_pedido(self):
        f=fonte("vitrine_publica_reservar")
        self.assertIn("_pedido_vitrine_sessao(request, db, empresa, carregar_fotos=False)",f)
        f=fonte("_itens_vitrine_publica")
        self.assertIn("_garantir_categorias_vitrine_existentes(db, empresa, produtos_todos)",f)
        self.assertIn("categorias_cadastradas =",f)
        self.assertIn("_estoque_vitrine_lote",f)

if __name__ == "__main__":
    unittest.main()
