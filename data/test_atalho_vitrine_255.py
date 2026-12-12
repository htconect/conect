"""Regressão do atalho fixo da Vitrine, para empresas com ou sem Inteligência."""
import re
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from jinja2 import Environment,FileSystemLoader

class TestAtalhoVitrine(unittest.TestCase):
    def render(self, ativo, path, logado=True):
        env=Environment(loader=FileSystemLoader(Path(__file__).parent/"templates"))
        return env.get_template("base.html").render(
            APP_VERSION="1.0.255",
            request=NS(url=NS(path=path),session={"empresa_id":1,"acesso_total":True} if logado else {}),
            empresa=NS(nome="Teste",tema="azul",inteligencia_ativa=ativo,financeiro_simplificado=False))
    def test_vitrine_fixa_no_sexto_atalho(self):
        for ativo in (True,False):
            html=self.render(ativo,"/painel/vitrine")
            nav=html.split('<nav class="nav-inferior nav-fluxo"',1)[1].split("</nav>",1)[0]
            self.assertEqual(re.findall(r'href="([^"]+)"',nav),[
                "/painel","/painel/disponibilidade","/painel/agenda","/painel/reservas","/painel/financeiro","/painel/vitrine"])
            self.assertIn('class="nav-item ativo" href="/painel/vitrine"',nav)
            self.assertIn('bi-shop',nav)
            self.assertNotIn("Inteligência",nav)
            menu=html.split('<div class="menu-topo-card">',1)[1].split('</div>',1)[0]
            self.assertEqual('/painel/inteligencia-logistica' in menu,ativo)
    def test_outro_modulo_nao_marca_vitrine(self):
        html=self.render(True,"/painel/reservas")
        self.assertIn('class="nav-item " href="/painel/vitrine"',html)
    def test_publico_sem_menu_inferior(self):
        self.assertNotIn('<nav class="nav-inferior nav-fluxo"',self.render(False,"/",False))

if __name__=="__main__":unittest.main()
