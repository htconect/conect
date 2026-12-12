"""Regressões do relatório mensal e do filtro de consulta."""
import unittest
from datetime import date
from urllib.parse import urlparse, parse_qs
from html import unescape
import re
from test_financeiro_simplificado_247 import TREE, FinanceiroSimplificadoVisualTest, extrair
from test_agenda_operacao_visual_243 import AgendaOperacaoVisualTest
import ast

class RecebimentosAgendaTest(unittest.TestCase):
    def test_mesma_regra_agenda_lista_relatorio(self):
        funcs = {n.name: ast.unparse(n) for n in TREE.body if isinstance(n,ast.FunctionDef)}
        for nome in ('_dados_recebimentos_contratos', 'solicitacoes'):
            self.assertIn('_filtro_contratos_ativos_agenda()',funcs[nome])
        self.assertIn('_filtro_agenda_empresa_executora()',funcs['_filtro_contratos_ativos_agenda'])
        self.assertIn('STATUS_AGENDA_NAO_CONTABILIZAVEIS',funcs['_filtro_contratos_ativos_agenda'])
        self.assertIn('STATUS_AGENDA_NAO_CONTABILIZAVEIS',funcs['_agenda_resumo_mensal'])
        self.assertIn('Solicitacao.data_evento.between(inicio, fim)',funcs['_dados_recebimentos_contratos'])
        self.assertIn('modo_agenda and (not modo_relatorio_recebimentos)',funcs['solicitacoes'])
        self.assertIn('Solicitacao.data_evento >= inicio',funcs['solicitacoes'])
        self.assertIn('Solicitacao.data_evento <= fim',funcs['solicitacoes'])

    def test_periodo_link_e_filtros(self):
        base=FinanceiroSimplificadoVisualTest()
        base.setUp()
        inicio,fim=date(2026,12,1),date(2026,12,31)
        html=base.env.get_template('admin/recebimentos_contratos.html').render(**base.ctx(True),
            inicio=inicio,fim=fim,total_contratos=10,total_confirmados=9,total_pendentes=1,
            valor_contratado=5000,total_recebido=1500,a_receber=3800,recebido_cancelados=100,formas=[])
        link=unescape(re.search(r'href="([^"]+)">Consultar contratos</a>',html).group(1))
        self.assertEqual(urlparse(link).path,'/painel/solicitacoes')
        self.assertEqual(parse_qs(urlparse(link).query),{'locacao':['1'],'recebimentos':['1'],
            'data_inicial':['2026-12-01'],'data_final':['2026-12-31'],'ativos':['1']})
        self.assertIn('10</strong>',html)
        self.assertIn('9 confirmados · 1 pendentes',html)
        self.assertIn('Recebido de contratos cancelados: R$ 100,00',html)
        b=AgendaOperacaoVisualTest()
        b.setUp()
        lista=b.render('solicitacoes',modo_agenda=True,modo_relatorio_recebimentos=True,
            data_inicial=inicio.isoformat(),data_final=fim.isoformat(),total_ativos_agenda=10)
        self.assertIn('name="recebimentos" value="1"',lista)
        self.assertIn('name="data_inicial" value="2026-12-01"',lista)
        self.assertIn('name="data_final" value="2026-12-31"',lista)
        self.assertIn('href="/painel/financeiro?data_inicial=2026-12-01&amp;data_final=2026-12-31"',lista)
        self.assertIn('name="cancelados" value="1"',lista)
        self.assertIn('10 contratos',lista)

    def test_total_e_cancelados_nao_duplicados(self):
        # Testa a composição do resultado com o retorno das duas consultas.
        # O teste SQLAlchemy em test_financeiro_simplificado_247 valida os filtros SQL.
        class Expr:
            def __getattr__(self, n): return self
            def __call__(self,*a,**k): return self
            def __sub__(self, o): return self
            def __gt__(self,o): return self
            def __eq__(self,o): return self
        x=Expr()
        class Query:
            def __init__(self, resultado): self.resultado=resultado
            def filter(self,*a): return self
            def join(self,*a): return self
            def group_by(self,*a): return self
            def one(self): return self.resultado
            def all(self): return self.resultado
        class DB:
            def __init__(self):
                self.respostas=iter([(10,9,5000,3800), [('pix',3,1000,100),('cartão',1,300,0),('cartao',1,200,0)]])
            def query(self,*a): return Query(next(self.respostas))
        f=extrair('_dados_recebimentos_contratos', Session=object, Solicitacao=x, Pagamento=x,
            func=x, case=x, or_=x, STATUS_CONTRATO_APROVADO={'aceito'}, _filtro_contratos_ativos_agenda=lambda:x)
        dados=f(DB(),2,date(2026,12,1),date(2026,12,31))
        self.assertEqual((dados['total_contratos'],dados['total_confirmados'],dados['total_pendentes']), (10,9,1))
        self.assertEqual((dados['valor_contratado'],dados['a_receber'],dados['total_recebido'],dados['recebido_cancelados']),(5000,3800,1500,100))
        self.assertEqual(dados['formas'],[{'forma':'PIX','quantidade':3,'valor':1000.0},{'forma':'Cartão','quantidade':2,'valor':500.0}])

if __name__=='__main__':
    unittest.main()
