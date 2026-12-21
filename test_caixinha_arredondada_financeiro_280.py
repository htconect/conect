"""Regressões de arredondamento voluntário e indicadores financeiros da 1.0.280."""
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

from jinja2 import Environment, DictLoader
from test_infinitepay_idempotencia_266 import extrair

ROOT = Path(__file__).parent
opcoes = extrair("_opcoes_caixinha_arredondada")
moeda = lambda valor: f"{float(valor):,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


class CaixinhaArredondadaTest(unittest.TestCase):
    def test_exemplo(self):
        valores = opcoes(32011)
        self.assertEqual([a["total_centavos"] for a in valores], [32100, 32300, 32500])
        self.assertEqual([a["caixinha_centavos"] for a in valores], [89,289,489])
        self.assertEqual([a["arredondado"] for a in valores], [False,False,True])

    def test_ja_quitado_e_limites(self):
        self.assertEqual([a["caixinha_centavos"] for a in opcoes(0)], [500,1000,2000])
        self.assertEqual(opcoes(32500)[-1]["total_centavos"], 33000)
        self.assertEqual(opcoes(32499), [{"total_centavos":32500,"caixinha_centavos":1,"arredondado":True}])

    def test_centavos_sem_duplicacao(self):
        for saldo in range(1, 10001):
            valores = opcoes(saldo)
            totais = [a["total_centavos"] for a in valores]
            self.assertEqual(totais, sorted(set(totais)))
            self.assertLessEqual(len(totais), 3)
            self.assertEqual(totais[-1], (saldo // 500 + 1) * 500)
            self.assertTrue(all(a["caixinha_centavos"] > 0 and saldo + a["caixinha_centavos"] == a["total_centavos"] for a in valores))

    def render(self, **alteracoes):
        fonte = (ROOT/"templates/publico/avaliacao_caixinha.html").read_text()
        env = Environment(loader=DictLoader({"base.html":"{% block conteudo %}{% endblock %}", "avaliacao":fonte}))
        env.filters["moeda_br"] = moeda
        dados = dict(request=NS(query_params={}),empresa=NS(slug="krj"),item=NS(public_token="abc"),
                     pagina="/e/krj/contrato/abc",saldo=320.11,saldo_centavos=32011,
                     opcoes_caixinha=opcoes(32011),mostrar_avaliacao=False,avaliacao=None,
                     habilitada=True,caixa_paga=False,pendente=None)
        dados.update(alteracoes)
        return env.get_template("avaliacao").render(**dados)

    def test_tela_valor_original_sem_caixinha_preselecionada(self):
        html = self.render()
        self.assertIn("R$ 325,00", html)
        self.assertIn("+ R$ 4,89 de caixinha", html)
        self.assertIn('data-caixinha-valor="4.89"', html)
        self.assertIn('aria-pressed="true" data-caixinha-valor="0"', html)
        self.assertIn('name="saldo_exibido_centavos" value="32011"',html)
        self.assertIn("Sem caixinha · R$ 320,11",html)
        self.assertIn('id="totalCaixinha">R$ 320,11',html)
        self.assertIn('inputmode="decimal" value="0"',html)

    def test_nao_oferece_nova_caixinha_se_ja_paga_ou_pendente(self):
        self.assertNotIn('data-caixinha-valor="4.89"',self.render(caixa_paga=True))
        self.assertNotIn('data-caixinha-valor="4.89"',self.render(pendente=True,saldo_pendente=320.11,caixinha_pendente=4.89))
        self.assertIn("Confira as novas opções",self.render(request=NS(query_params={"saldo_atualizado":"1"})))

    def test_financeiro_oito_cards(self):
        fonte = (ROOT/"templates/admin/financeiro.html").read_text()
        topo = fonte.split('<div class="financeiro-filtros-card">')[0]
        self.assertEqual(topo.count('class="indicador-card '), 8)
        self.assertIn('caixinha-valor-topo">R$ {{ caixinha_custodia|moeda_br }}', topo)
        self.assertIn("Saldo projetado",topo)
        self.assertIn("saldo_projetado_posicao|moeda_br",topo)
        self.assertNotIn("Caixinha reservada</small>",topo)
        app = (ROOT/"app.py").read_text()
        self.assertIn("saldo_projetado_posicao = saldo_todos - caixinha_em_conta + total_receber_posicao - total_pagar_posicao",app)


if __name__ == "__main__":
    unittest.main()
