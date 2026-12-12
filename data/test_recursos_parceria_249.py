"""Regressões do saldo cruzado. Executável sem dependências externas."""
import ast
import unittest
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace as NS

TREE = ast.parse(Path(__file__).with_name("app.py").read_text())
def extrair(nome, ns):
    no = next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == nome)
    exec(compile(ast.Module(body=[no], type_ignores=[]), "app.py", "exec"), ns)
    return ns[nome]

class Col:
    def in_(self, ids): return set(ids)
class FakeDB:
    def __init__(self, origens, empresas): self.origens, self.empresas = origens, empresas
    def query(self, model):
        itens = self.origens if model is R else self.empresas
        return NS(filter=lambda ids: NS(all=lambda: [i for i in itens if i.id in ids]))
R = NS(id=Col())
E = NS(id=Col())

class TestRecursosParceria(unittest.TestCase):
    def setUp(self):
        self.r = NS(id=10, empresa_id=1, quantidade_estoque=3, ativo=True, tipo="acessorio")
        self.v = NS(id=20, empresa_id=2, recurso_origem_id=10, quantidade_estoque=1, ativo=True)
        self.w = NS(id=30, empresa_id=3, recurso_origem_id=10, quantidade_estoque=2, ativo=True)
        self.empresas = [NS(id=i, ativa=True, modulo_recursos_ativo=True) for i in [1,2,3]]
        self.db = FakeDB([self.r], self.empresas)
        self.dia = date(2026,12,24)
        self.uso = {}
        self.bloqueios = {}
        self.parceiros = {2:{1},3:{1}}
        def local(db,eid,dia,excluir_solicitacao_id=None,reservas=None,mapa_produtos=None,incluir_bloqueios=True):
            base = {}
            for sid, (id_emp, d0, d1, recursos) in self.uso.items():
                if id_emp == eid and d0 <= dia < d1 and sid != excluir_solicitacao_id:
                    for rid,qtd in recursos.items(): base[rid] = base.get(rid,0)+qtd
            if incluir_bloqueios:
                for rid,qtd in self.bloqueios.get(eid,{}).items(): base[rid] = base.get(rid,0)+qtd
            return base
        ns = dict(Session=object, Solicitacao=object, date=date, ItemProdutoServicoEstoque=R, Empresa=E,
                  _comprometimento_recursos_local=local, _vinculos_recursos_compartilhados=lambda db,eid:[self.v,self.w],
                  _ids_parceiras_operacionais=lambda db,eid:self.parceiros.get(eid,set()))
        extrair("_saldo_recurso_compartilhado",ns)
        self.saldo = extrair("_comprometimento_recursos_data",ns)
    def reservar(self,sid,emp,rid,qtd,periodo=2):
        self.uso[sid] = (emp,self.dia,self.dia+timedelta(days=periodo),{rid:qtd})
    def livre(self,eid,r,dia=None,excluir=None):
        return max(0,r.quantidade_estoque-self.saldo(self.db,eid,dia or self.dia,excluir).get(r.id,0))
    def test_limite_nao_reserva_antecipado(self):
        self.assertEqual(self.livre(1,self.r),3)
        self.assertEqual(self.livre(2,self.v),1)
        self.assertEqual(self.livre(3,self.w),2)
    def test_dono_aluga_todas(self):
        self.reservar(1,1,10,3)
        self.assertEqual(self.livre(2,self.v),0)
        self.assertEqual(self.livre(3,self.w),0)
    def test_vivi_confirma_primeiro_e_outros_consumos(self):
        self.reservar(1,2,20,1)
        self.assertEqual(self.livre(1,self.r),2)
        self.assertEqual(self.livre(2,self.v),0)
        self.assertEqual(self.livre(3,self.w),2)
        self.reservar(2,3,30,2)
        self.assertEqual(self.livre(1,self.r),0)
        self.assertEqual(self.livre(2,self.v,excluir=1),1)
        self.assertEqual(self.livre(1,self.r,self.dia+timedelta(days=1)),0)
        self.assertEqual(self.livre(1,self.r,self.dia+timedelta(days=2)),3)
        del self.uso[1]
        self.assertEqual(self.livre(2,self.v),1)
    def test_suspensao_preserva_compromissos(self):
        self.reservar(1,2,20,1)
        self.v.quantidade_estoque=0
        self.parceiros[2]=set()
        self.assertEqual(self.livre(1,self.r),2)
        self.assertEqual(self.livre(2,self.v),0)
        self.v.quantidade_estoque=1
        self.assertEqual(self.livre(2,self.v,excluir=1),0)
    def test_bloqueio_comercial_na_parceira_nao_consume_fisico(self):
        self.bloqueios[2]={20:1}
        self.assertEqual(self.livre(1,self.r),3)
        self.assertEqual(self.livre(2,self.v),0)
        self.bloqueios[1]={10:3}
        self.assertEqual(self.livre(3,self.w),0)
    def test_recurso_fisico_inativo(self):
        self.r.ativo=False
        self.assertEqual(self.livre(2,self.v),0)
    def test_concorrencia_usa_mesma_linha_fisica(self):
        fonte=ast.unparse(next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=='_bloquear_estoque_antes_de_reservar'))
        self.assertIn('R.id.in_(origens)',fonte)
        self.assertIn('with_for_update()',fonte)

if __name__ == '__main__':
    unittest.main()
