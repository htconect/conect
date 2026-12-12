"""Regressões da redução de consultas da versão 1.0.253 (sem banco externo)."""
import ast
import unittest
from types import SimpleNamespace as NS
from datetime import date, timedelta
from test_recursos_parceria_249 import extrair, TREE

class TestDesempenho253(unittest.TestCase):
    def test_tokens_nao_expiram_objetos_sem_alteracoes(self):
        usuario = NS(pre_contrato_token="existente")
        commits = []
        db = NS(query=lambda *a:NS(filter_by=lambda **k:NS(all=lambda:[usuario])),
                commit=lambda:commits.append(1))
        ns = dict(Session=object, Empresa=object, UsuarioEmpresa=object,
                  _novo_token_pre_contrato=lambda db:"novo")
        f = extrair("_garantir_tokens_responsaveis_vitrine",ns)
        empresa = NS(id=1,pre_contrato_token="existente")
        f(db,empresa)
        self.assertEqual(commits,[])
        usuario.pre_contrato_token = None
        f(db,empresa)
        self.assertEqual(commits,[1])
        self.assertEqual(usuario.pre_contrato_token,"novo")
        f(db,empresa)
        self.assertEqual(commits,[1])

    def test_contagem_carregada_sem_duplicar_contrato(self):
        f = extrair("_mapa_equipamentos_carregados",{})
        a = NS(id=1,empresa_id=1,produto_id=5,itens=[NS(empresa_id=1,quantidade=2),NS(empresa_id=1,quantidade=0),NS(empresa_id=2,quantidade=10)])
        b = NS(id=2,empresa_id=1,produto_id=9,itens=[])
        c = NS(id=3,empresa_id=1,produto_id=None,itens=[])
        self.assertEqual(f([a,a,b,c,None]),{1:3,2:1,3:0})

    def test_snapshot_disponibilidade_carrega_clientes_e_bloqueios(self):
        class Col:
            def __eq__(self,other): return self
            def __ne__(self,other): return self
            def __le__(self,other): return self
            def __ge__(self,other): return self
            def __gt__(self,other): return self
            def in_(self,other): return self
            def is_(self,other): return self
            def asc(self): return self
        col=Col()
        fields="id empresa_id produto_id item_estoque_id tipo data_evento retirada_data status itens opcionais_contrato cliente solicitacao_id ativo quantidade data_inicio data_fim".split()
        def model():return NS(**{k:col for k in fields})
        R,P,S,A,B=[model() for _ in range(5)]
        d=date(2026,12,24)
        reserva=NS(id=1,empresa_id=1,data_evento=d,retirada_data=d+timedelta(days=2),itens=[],produto_id=2,opcionais_contrato=[])
        bloqueio=NS(id=1,empresa_id=1,produto_id=2,quantidade=None,data_inicio=d,data_fim=d+timedelta(days=2))
        parcial=NS(id=2,empresa_id=1,produto_id=2,quantidade=1,data_inicio=d,data_fim=d)
        vinculo=NS(empresa_id=1,produto_id=2,item_estoque_id=3,quantidade_por_unidade=1)
        queries=[]; options=[]
        class DB:
            def query(self,m):
                queries.append(m)
                return Q(next(v for k,v in [(R,[vinculo]),(S,[reserva]),(A,[]),(B,[bloqueio,parcial])] if k is m))
        class Q:
            def __init__(self,rows):self.rows=rows
            def join(self,*a):return self
            def filter(self,*a):return self
            def options(self,*a):options.extend(a);return self
            def order_by(self,*a):return self
            def all(self):return self.rows
        ns=dict(Session=object,ProdutoServicoRecurso=R,ProdutoServico=P,ItemProdutoServicoEstoque=model(),Solicitacao=S,
                SolicitacaoRecurso=A,BloqueioProduto=B,selectinload=lambda x:"selectin",joinedload=lambda x:"joined",
                or_=lambda *x:True,STATUS_ESTOQUE_RESERVANTES=[],_filtro_reserva_fisica=lambda:True,
                _requisitos_solicitacao_padrao=lambda r,mp:{3:1},_quantidades_produtos_reservas=lambda r:{2:1},timedelta=timedelta)
        f=extrair("_consumos_recursos_periodo_lote",ns)
        ctx={"carregar_clientes":True,"catalogos":{1:{2:NS(id=2,eh_combo=True)}}}
        totais,contratos,bloqueios=f(DB(),[1],[d,d+timedelta(days=1),d+timedelta(days=2)],ctx)
        self.assertEqual(len(queries),4)
        self.assertIn("joined",options)
        self.assertEqual(ctx["reservas"],[reserva])
        self.assertEqual(ctx["bloqueios_integrais"][1,d][2],bloqueio)
        self.assertEqual(ctx["parciais"][1,d],{2:1})
        self.assertEqual(bloqueios[1,d],{3:1})
        self.assertEqual(totais[1,d],{3:1})
        self.assertNotIn((1,d+timedelta(days=2)),contratos)

    def test_financeiro_um_select_para_titulos_abertos(self):
        f=next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=="financeiro")
        fonte=ast.unparse(f)
        self.assertIn("case((and_(*filtros_titulos_periodo), True), else_=False)",fonte)
        self.assertNotIn("q_receber",fonte)
        self.assertNotIn("q_pagar",fonte)
        self.assertIn("saldo_titulo(titulo) <= 0.01",fonte)

if __name__=="__main__": unittest.main()
