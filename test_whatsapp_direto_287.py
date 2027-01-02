"""Atalho WhatsApp sem mensagem, inclusive em cards de parceria."""
import unittest
from test_agenda_operacao_visual_243 import AgendaOperacaoVisualTest
from test_parceria_operacional_visual_245 import dados_teste
import re

class WhatsAppDiretoTest(unittest.TestCase):
    def setUp(self):
        self.base = AgendaOperacaoVisualTest()
        self.base.setUp()

    def links(self, html):
        return re.findall(r'class="acao-whatsapp-direto" href="([^"]+)"', html)

    def test_normaliza_telefone_sem_texto(self):
        macro = self.base.env.get_template('admin/whatsapp_contato.html').module.contato_whatsapp
        for numero, esperado in (
            ('(21) 99999-9999','5521999999999'), ('+55 (21) 99999-9999','5521999999999'),
            ('55 99999-9999','5555999999999'), ('',None), ('123',None), ('abc',None)):
            with self.subTest(numero=numero):
                html = str(macro(numero,'Cliente'))
                self.assertEqual(self.links(html), ['https://wa.me/'+esperado] if esperado else [])
                self.assertNotIn('?text=',html)

    def test_agenda_contato_fora_do_link_do_contrato(self):
        html = self.base.render('agenda')
        self.assertEqual(self.links(html), ['https://wa.me/5521999999999'])
        self.assertRegex(html, r'(?s)class="agenda-abrir-contrato"[^>]*>.*?</a>\s*<a class="acao-whatsapp-direto"')
        self.assertIn('bi bi-whatsapp', html)

    def test_operacao_propria_e_pausa(self):
        html = self.base.render('preparar',itens_timeline=[
            {'tipo_linha':'pausa','pausa':self.base.pausa},
            {'tipo_linha':'agenda','agenda':self.base.agenda}])
        self.assertEqual(self.links(html), ['https://wa.me/5521999999999'])

    def test_operacao_parcerias_recebida_e_enviada(self):
        for enviado in (True,False):
            html = self.base.render('preparar',itens=[],itens_timeline=[
                {'tipo_linha':'parceria','dados':dados_teste(),'enviado':enviado}])
            self.assertEqual(self.links(html), ['https://wa.me/5521999998888'])

if __name__ == '__main__':
    unittest.main()
