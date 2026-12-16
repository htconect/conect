"""Só entregas pendentes com previsão salva entram na fila do filtro atual."""
import unittest
from types import SimpleNamespace as NS
from test_agenda_operacao_visual_243 import AgendaOperacaoVisualTest
from test_parceria_operacional_visual_245 import dados_teste


class FilaPrevisoesVisualTest(unittest.TestCase):
    def setUp(self):
        self.base = AgendaOperacaoVisualTest()
        self.base.setUp()

    def test_proprias_filtradas(self):
        original = vars(self.base.agenda)
        excluidas = [
            NS(**(original | {"id": 10, "tipo_evento": "retirada"})),
            NS(**(original | {"id": 11, "status_operacional": "concluido"})),
            NS(**(original | {"id": 12, "roteirizado": False})),
            NS(**(original | {"id": 13, "previsao_entrega": ""})),
            NS(**(original | {"id": 14, "status_operacional": "a_caminho"})),
        ]
        itens = [self.base.agenda] + excluidas
        html = self.base.render("preparar", itens=itens, itens_timeline=[
            {"tipo_linha": "agenda", "agenda": a} for a in itens
        ] + [{"tipo_linha": "pausa", "pausa": self.base.pausa}])
        self.assertEqual(html.count('data-fila-previsao="1"'), 1)
        self.assertIn('data-fila-id="9"', html)
        self.assertIn('data-fila-hora="13:00"', html)
        self.assertIn('data-previsao-hora="13:00"', html)
        self.assertIn('data-previsao-evento-data="10/12/2026"', html)
        self.assertIn('data-previsao-evento-hora="14:00"', html)
        self.assertIn('data-previsao-entrega="1"', html)
        self.assertIn('data-previsao-empresa=', html)
        self.assertIn('data-fila-tel="21999999999"', html)
        self.assertIn('id="iniciarFilaPrevisoes"', html)
        self.assertIn('Enviei · Próximo', html)
        self.assertIn('/static/js/fila-previsoes.js?v=', html)

    def test_parceiras_recebidas_e_enviadas_se_visiveis(self):
        dados = dados_teste()
        dados.update(roteiro_parceira_salvo=True)
        for enviado in (False, True):
            with self.subTest(enviado=enviado):
                html = self.base.render("preparar", itens=[], itens_timeline=[
                    {"tipo_linha": "parceria", "dados": dados, "enviado": enviado}
                ])
                self.assertEqual(html.count('data-fila-previsao="1"'), 1)
                self.assertIn('data-fila-id="123"', html)
                self.assertIn('data-fila-hora="15:00"', html)
                self.assertIn('data-previsao-hora="15:00"', html)
                self.assertIn('data-previsao-evento-data="11/12/2026"', html)
                self.assertIn('data-previsao-evento-hora="18:00"', html)
                self.assertIn('data-previsao-entrega="1"', html)
        dados["roteiro_parceira_salvo"] = False
        html = self.base.render("preparar", itens=[], itens_timeline=[
            {"tipo_linha": "parceria", "dados": dados, "enviado": False}
        ])
        self.assertNotIn('data-fila-previsao="1"', html)


if __name__ == "__main__":
    unittest.main()
