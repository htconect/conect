"""Saldo visível no resumo de entregas/retiradas próprias e parcerias."""
import re
import unittest
from pathlib import Path
from test_agenda_operacao_visual_243 import AgendaOperacaoVisualTest
from test_parceria_operacional_visual_245 import dados_teste

class SaldoCardTest(unittest.TestCase):
    def setUp(self):
        self.base=AgendaOperacaoVisualTest()
        self.base.setUp()
        self.base.env.filters["moeda_br"]=lambda v:f"{float(v):.2f}".replace(".",",")
    def resumo(self,html,id):
        return re.search(r'id="operacao-'+str(id)+r'".*?<summary>(.*?)</summary>',html,re.S).group(1)
    def test_cards_proprios_e_parcerias_pendentes(self):
        for tipo in ("entrega","retirada"):
            self.base.agenda.tipo_evento=tipo
            self.base.sol.valor=500
            self.base.sol.valor_pago=120
            d=dados_teste(valor=420,valor_pago=90)
            d["tipo"]=tipo
            for enviado in (False,True):
                html=self.base.render("preparar",itens=[self.base.agenda],itens_timeline=[
                    {"tipo_linha":"agenda","agenda":self.base.agenda},
                    {"tipo_linha":"parceria","dados":d,"enviado":enviado}])
                for id,valor in ((self.base.agenda.id,"380,00"),(d["id"],"330,00")):
                    s=self.resumo(html,id)
                    self.assertIn('saldo-operacao-resumo saldo-pendente',s)
                    self.assertIn("Falta receber: R$ "+valor,s)
    def test_quitado_proprio_sem_saldo_negativo(self):
        for pago in (500,650):
            self.base.sol.valor=500
            self.base.sol.valor_pago=pago
            html=self.base.render("preparar",itens=[self.base.agenda],itens_timeline=[{"tipo_linha":"agenda","agenda":self.base.agenda}])
            s=self.resumo(html,self.base.agenda.id)
            self.assertIn("saldo-operacao-resumo saldo-quitado",s)
            self.assertIn("Quitado",s)
            self.assertIn("R$ 0,00",html)
            self.assertNotIn("R$ -150,00",html)
    def test_cor_tem_especificidade_suficiente_para_superar_tema(self):
        s=Path(__file__).with_name("templates").joinpath("admin/preparar.html").read_text()
        self.assertIn("#listaRoteirizacao .linha-operacao .saldo-operacao-resumo.saldo-pendente,",s)
        self.assertIn("b{color:#b91c1c!important}",s)
if __name__=="__main__":unittest.main()
