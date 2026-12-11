"""Regressões do estoque em lote: equivalência matemática e número de consultas."""
import ast
import random
import unittest
from datetime import timedelta
import test_recursos_parceria_249 as anterior
from test_recursos_parceria_249 import extrair, TREE

class TestLote250(unittest.TestCase):
    def test_saldo_lote_igual_individual(self):
        rng=random.Random(250)
        ctx=anterior.TestRecursosParceria(methodName='test_limite_nao_reserva_antecipado')
        ctx.setUp()
        ns={}
        extrair('_saldo_recurso_compartilhado',ns)
        novo=extrair('_calcular_saldos_parceria_lote',ns)
        for _ in range(100):
            ctx.uso={}
            ctx.bloqueios={}
            ctx.r.quantidade_estoque=rng.randint(0,5)
            ctx.r.ativo=rng.choice([True,True,False])
            ctx.v.quantidade_estoque=rng.randint(0,3)
            ctx.w.quantidade_estoque=rng.randint(0,3)
            ctx.parceiros={2:rng.choice([{1},set()]),3:{1}}
            for sid in range(1,10):
                emp=rng.choice([1,2,3]); rid=emp*10
                ini=ctx.dia+timedelta(days=rng.randint(0,2))
                ctx.uso[sid]=(emp,ini,ini+timedelta(days=rng.randint(1,3)),{rid:rng.randint(1,3)})
            for eid in range(1,4):
                ctx.bloqueios[eid]={eid*10:rng.randint(0,2)}
            datas=[ctx.dia+timedelta(days=i) for i in range(5)]
            totais={}; por_contrato={}; bloqueios={}
            for dia in datas:
                for eid in range(1,4):
                    bloqueios[eid,dia]=ctx.bloqueios[eid]
                for sid,(eid,ini,fim,rec) in ctx.uso.items():
                    if ini<=dia<fim:
                        por_contrato[sid,dia]=rec
                        mapa=totais.setdefault((eid,dia),{})
                        for rid,qtd in rec.items(): mapa[rid]=mapa.get(rid,0)+qtd
            for eid in range(1,4):
                # Contracts active/pending and arbitrary dates. IDs globally unique.
                alvos=[(sid,datas[(sid-1)%5]) for sid,v in ctx.uso.items() if v[0]==eid]
                alvos.append((999,datas[2]))
                lotes=novo(eid,alvos,[ctx.v,ctx.w],{10:ctx.r},{e.id:e for e in ctx.empresas},
                    ctx.parceiros.get(eid,set()),totais,por_contrato,bloqueios)
                for sid,dia in alvos:
                    antigo=ctx.saldo(ctx.db,eid,dia,sid)
                    rid=eid*10
                    self.assertEqual(lotes[sid].get(rid,0),antigo.get(rid,0))
    def test_lote_nao_consulta_por_contrato(self):
        fun=next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=='_analises_estoque_lote')
        calls=[n for n in ast.walk(fun) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)]
        self.assertFalse(any(n.func.id=='_comprometimento_recursos_data' for n in calls))
        self.assertEqual(sum(n.func.id=='_saldos_parceria_lote' for n in calls),1)
        calc=next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=='_calcular_saldos_parceria_lote')
        self.assertFalse(any(isinstance(n,ast.Attribute) and n.attr=='query' for n in ast.walk(calc)))
    def test_financeiro_reutiliza_mapa_e_pagamentos(self):
        fun=next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=='financeiro')
        fonte=ast.unparse(fun)
        self.assertIn('mapa_periodo = mapa_cards',fonte)
        self.assertIn('p.conciliado_em is not None',fonte)
        self.assertIn('p.conciliado_em is None',fonte)

if __name__=='__main__': unittest.main()
