"""Regressões dos cards financeiros e baixa em lote de repasses."""
import ast
import hashlib
import json
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock

BASE = Path(__file__).parent
TREE = ast.parse((BASE / "app.py").read_text())
FUNCS = {n.name: n for n in TREE.body if isinstance(n, ast.FunctionDef)}
names = (
    "_saldo_cliente_card", "_valores_repasse_card", "_linhas_conferencia_cards",
    "_filtrar_linhas_conferencia", "_totais_conferencia_cards", "_repasse_lote_snapshot",
)
ns = {"hashlib": hashlib, "json": json}
exec(compile(ast.Module(body=[FUNCS[n] for n in names], type_ignores=[]), "app.py", "exec"), ns)

def contrato(i, destino=None, repasse=0, valor=500, pago=100):
    return NS(id=i, empresa_id=1, data_evento=date(2026,12,11),
              empresa_transferida_id=destino, valor_repasse=repasse,
              valor=valor, valor_pago=pago)

class ConferenciaFinanceiraTest(unittest.TestCase):
    def fixture(self):
        contratos = [contrato(i, 2 if i <= 5 else None, 100.06 if i <= 5 else 0) for i in range(1,26)]
        mapa = {c.id: 1 for c in contratos}
        mapa[10] = 2
        # Quatro repasses totais validados - não geram saldo de cliente na origem.
        fisicos = {c.id for c in contratos if c.id > 4}
        return ns["_linhas_conferencia_cards"](contratos,mapa,fisicos,{})

    def test_todos_os_cards_conferem(self):
        linhas = self.fixture()
        filtrar = ns["_filtrar_linhas_conferencia"]
        totais = ns["_totais_conferencia_cards"]
        todos = totais(filtrar(linhas,"contratos"))
        self.assertEqual((todos["contratos"],todos["equipamentos"]), (25,26))
        self.assertEqual(todos["valor"],12500)
        repasses = totais(filtrar(linhas,"repasse"))
        self.assertEqual(repasses["contratos"],5)
        self.assertEqual(repasses["saldo_repasse"],Decimal("500.30"))
        receber = totais(filtrar(linhas,"receber"))
        self.assertEqual(receber["contratos"],21)
        self.assertEqual(receber["saldo_cliente"],todos["saldo_cliente"])
        self.assertEqual(totais(filtrar(linhas,"contratos",origem="proprios"))["contratos"],20)

    def test_repasse_parcial_quitado_e_um_centavo(self):
        contratos = [contrato(1,2,100),contrato(2,2,150),contrato(3,2,200.30),contrato(4,3,50),contrato(5,2,0)]
        linhas = ns["_linhas_conferencia_cards"](contratos,{},set(),{1:100,2:149.99,3:30.10})
        filtrar = ns["_filtrar_linhas_conferencia"]; totais=ns["_totais_conferencia_cards"]
        r = totais(filtrar(linhas,"repasse",2,"abertos"))
        self.assertEqual(r["contratos"],2)
        self.assertEqual(r["saldo_repasse"],Decimal("170.21"))
        self.assertEqual(totais(filtrar(linhas,"repasse",2,"pago"))["contratos"],1)
        self.assertEqual(totais(filtrar(linhas,"repasse",2,"sem_valor"))["contratos"],1)
        self.assertEqual(totais(filtrar(linhas,"repasse",3))["saldo_repasse"],Decimal("50.00"))

    def test_confirmacao_vinculada_aos_ids_saldos_e_conta(self):
        linhas = ns["_filtrar_linhas_conferencia"](self.fixture(),"repasse")
        f = ns["_repasse_lote_snapshot"]; i=date(2026,12,7); fim=date(2026,12,13)
        a=f(1,3,i,fim,2,"abertos",linhas)
        self.assertEqual(a,f(1,3,i,fim,2,"abertos",list(reversed(linhas))))
        self.assertNotEqual(a,f(1,4,i,fim,2,"abertos",linhas))
        self.assertNotEqual(a,f(2,3,i,fim,2,"abertos",linhas))
        self.assertNotEqual(a,f(1,3,i,fim,0,"abertos",linhas))
        linhas[0]["saldo_repasse"] -= Decimal("0.01")
        self.assertNotEqual(a,f(1,3,i,fim,2,"abertos",linhas))

    def test_rotas_e_filtros_compartilhados(self):
        painel = ast.unparse(FUNCS["financeiro"])
        consulta = ast.unparse(FUNCS["financeiro_conferencia_contratos"])
        filtros = ast.unparse(FUNCS["_consulta_contratos_cards"])
        for texto in (painel,consulta):
            self.assertIn("_consulta_contratos_cards(db, empresa.id,",texto)
            self.assertIn("_ids_cards_recebiveis(db, empresa.id,",texto)
        for expr in ("Solicitacao.empresa_id == empresa_id","Solicitacao.cancelado_em.is_(None)","Solicitacao.status.in_(STATUS_CONTRATO_APROVADO)","Solicitacao.data_evento.between(inicio, fim)"):
            self.assertIn(expr,filtros)
        self.assertNotIn("_filtro_agenda_empresa_executora",filtros)
        html=(BASE/"templates/admin/financeiro.html").read_text()
        self.assertEqual(html.count("conferencia_url(semana_cards_inicio, semana_cards_fim, 'contratos')"),2)
        self.assertIn("conferencia_url(semana_cards_inicio, semana_cards_fim, 'receber')",html)
        self.assertIn("conferencia_url(semana_cards_inicio, semana_cards_fim, 'repasse')",html)
        self.assertNotIn('href="/painel/agenda?data_inicial={{ semana_cards_inicio',html)

    def test_integridade_lote_registro_unico_e_baixa(self):
        f=ast.unparse(FUNCS["financeiro_pagar_repasses_lote"])
        for trech in ("usuario_pode_financeiro", "with_for_update()", "secrets.compare_digest(atual, snapshot)",
                      "valor=-float(total)", "categoria='repasse'", "valor=float(l['saldo_repasse'])",
                      "lancamento_banco_id=lanc.id", "c.repasse_pago_em = agora_utc()", "if not linhas:",
                      "if len(destinos) != 1:"):
            self.assertIn(trech,f)
        self.assertEqual(f.count("LancamentoBanco("),1)
        self.assertEqual(f.count("db.commit()"),1)
        self.assertLess(f.index("secrets.compare_digest"), f.index("LancamentoBanco("))
        self.assertLess(f.index("VinculoRepasseBanco("),f.index("db.commit()"))
        # Categoria só muda localmente, sem chamada à InfinitePay ou à rede.
        self.assertNotIn("_infinitepay_post",f)
        self.assertNotIn("urlopen",f)
        imp=ast.unparse(FUNCS["financeiro_importar_extrato"])
        self.assertIn("LancamentoBanco.documento == r['documento']",imp)
        self.assertIn("manual_repasse.origem_importacao = arquivo.filename",imp)

    def test_rota_lote_grava_um_movimento_e_cinco_vinculos(self):
        from datetime import datetime
        from urllib.parse import urlencode
        import secrets
        # Executa a função real com uma sessão de teste e sem rede.
        class Campo:
            def __eq__(self, outro): return self
            def is_(self, outro): return self
            def isnot(self, outro): return self
        class Conta:
            id=Campo(); empresa_id=Campo(); ativa=Campo()
        class Sol:
            id=Campo(); empresa_transferida_id=Campo()
        class Banco:
            id=Campo(); ordem=Campo(); data=Campo(); documento=Campo(); empresa_id=Campo(); conta_id=Campo()
            def __init__(self, **dados): self.__dict__.update(dados); self.id=99
        class Vinculo:
            def __init__(self, **dados): self.__dict__.update(dados)
        conta=NS(id=3,empresa_id=1,nome="InfinitePay",ativa=True)
        contratos=[contrato(i,2,100.06) for i in range(1,6)]
        pagos={}
        class Query:
            def __init__(self, result=None): self.result=result
            def filter(self,*a): return self
            def filter_by(self,**kw): return self
            def with_for_update(self): return self
            def order_by(self,*a): return self
            def first(self): return self.result
            def all(self): return self.result
            def scalar(self): return 0
        class DB:
            def __init__(self): self.adds=[]; self.commits=0
            def query(self, modelo): return Query(conta if modelo is Conta else None)
            def get(self,*a): return NS(nome="Viviokê")
            def add(self,obj): self.adds.append(obj)
            def flush(self): pass
            def commit(self):
                self.commits+=1
                for v in self.adds:
                    if isinstance(v,Vinculo): pagos[v.solicitacao_id]=v.valor
        class Erro(Exception):
            def __init__(self,status,detail): self.status=status; self.detail=detail
        fnode=ast.parse(ast.unparse(FUNCS["financeiro_pagar_repasses_lote"])).body[0]
        fnode.decorator_list=[]
        fnode.args.defaults=[]
        for arg in fnode.args.args: arg.annotation=None
        exec_ns={**ns, "date":date, "secrets":secrets, "urlencode":urlencode,
            "usuario_pode_financeiro":lambda *a:True, "HTTPException":Erro,
            "_periodo_recebimentos_contratos":lambda a,b,c:(date.fromisoformat(a),date.fromisoformat(b)),
            "hoje_financeiro_brasil":lambda:date(2026,12,13),
            "ContaFinanceira":Conta,"Solicitacao":Sol,"LancamentoBanco":Banco,
            "VinculoRepasseBanco":Vinculo,"Empresa":object,
            "_consulta_contratos_cards":lambda *a:Query(contratos),
            "_vinculos_repasses_cards":lambda *a:pagos,
            "_saidas_livres_para_repasse":lambda *a:Query(),
            "func":Mock(), "agora_utc":lambda:datetime(2026,12,13),
            "RedirectResponse":lambda url,status_code:NS(url=url,status_code=status_code)}
        exec(compile(ast.Module(body=[fnode],type_ignores=[]),"app.py","exec"),exec_ns)
        linhas=ns["_linhas_conferencia_cards"](contratos,{},set(),pagos)
        snap=ns["_repasse_lote_snapshot"](1,3,date(2026,12,7),date(2026,12,13),0,"abertos",linhas)
        db=DB()
        args=dict(request=NS(session={"usuario_nome":"Junior"}),data_inicial="2026-12-07",
                  data_final="2026-12-13",conta_id=3,parceiro_id=0,status_repasse="abertos",snapshot=snap,
                  data_pagamento="2026-12-13",saida_id=0,documento="",confirmado="1",
                  mes_cards="2026-12",semana_numero=2,db=db,empresa=NS(id=1))
        f=exec_ns["financeiro_pagar_repasses_lote"]
        result=f(**args)
        self.assertEqual(result.status_code,303)
        self.assertEqual(db.commits,1)
        self.assertEqual(len(db.adds),6)
        movimento=db.adds[0]
        self.assertEqual((movimento.valor,movimento.categoria,movimento.conta_id),(-500.3,"repasse",3))
        for v in db.adds[1:]: self.assertEqual((v.valor,v.lancamento_banco_id),(100.06,99))
        # Reenvio do POST não baixa nem cria outra saída.
        with self.assertRaises(Erro) as ctx: f(**args)
        self.assertEqual(ctx.exception.status,409)
        self.assertEqual(len(db.adds),6)
        self.assertEqual(db.commits,1)

    def test_render_relatorio_e_baixa(self):
        try:
            from jinja2 import Environment, DictLoader
        except ImportError:
            self.skipTest("Jinja2 indisponível")
        tpl=(BASE/"templates/admin/financeiro_conferencia_contratos.html").read_text()
        env=Environment(loader=DictLoader({"base.html":"{% block head_extra %}{% endblock %}{% block conteudo %}{% endblock %}","relatorio":tpl}),autoescape=True)
        env.filters["moeda_br"]=lambda v:f"{float(v):.2f}".replace(".",",")
        c=contrato(1,2,500.30);c.cliente=NS(nome="Cliente");c.produto=NS(nome="Jukebox");c.empresa_transferida=NS(nome="Viviokê");c.transferencia_origem_id=None
        linhas=ns["_linhas_conferencia_cards"]([c],{1:1},set(),{})
        t=ns["_totais_conferencia_cards"](linhas)
        html=env.get_template("relatorio").render(
            request=NS(query_params={}),empresa=NS(nome="Karaokê RJ"),
            inicio=date(2026,12,7),fim=date(2026,12,13), tipo="repasse", parceiro_id=0,
            parceiros=[(2,"Viviokê")],status_repasse="abertos",origem="todos",
            linhas=linhas,totais=t,por_empresa=[{"nome":"Viviokê",**t}],
            mes_cards="2026-12",semana_numero=2,conta_id=3,voltar="/painel/financeiro",
            conta_lote=NS(id=3,nome="InfinitePay"),pendentes_lote=linhas,destinos_lote={2},
            total_lote=Decimal("500.30"),snapshot_lote="abc",saidas_livres=[],
            hoje_lote=date(2026,12,13),destino_lote_nome="Viviokê",
        )
        for substring in ("R$ 500,30","InfinitePay","Categoria: Repasse","/painel/financeiro/repasses/pagar-lote","/painel/solicitacao/1"):
            self.assertIn(substring,html)
        self.assertNotIn("R$ 500,29",html)

if __name__ == "__main__":
    unittest.main()
