"""Regressão de renderização Jinja: resumo único e pausa sem contrato."""
import unittest
from datetime import date, time
from pathlib import Path
from types import SimpleNamespace as NS

from jinja2 import Environment, FileSystemLoader


class AgendaOperacaoVisualTest(unittest.TestCase):
    def setUp(self):
        self.env = Environment(loader=FileSystemLoader(Path(__file__).parent / "templates"))
        self.env.filters["moeda_br"] = lambda value: str(value)
        self.env.globals.update(
            APP_VERSION="1.0.243",
            classe_alerta_contrato=lambda status: "",
            ajustar_hora_texto=lambda hora, delta: hora,
            endereco_rota_solicitacao=lambda sol: "Endereço teste",
            dados_endereco_solicitacao=lambda sol: NS(endereco="Rua teste", numero="1"),
            composicao_valores_contrato=lambda sol: NS(equipamentos=100, cupom_codigo="", frete=0, total=100),
        )
        self.dia = date(2026, 12, 10)
        self.equipe = NS(id=1, nome="Equipe teste")
        self.pausa = NS(id=7, data=self.dia, hora_inicio=time(12), equipe_id=1, equipe=self.equipe, status="pendente")
        self.sol = NS(id=10, data_evento=self.dia, hora_inicio=time(14), retirada_obrigatoria=False,
                      retirada_data=None, status="aceito", itens=[NS(nome="Portátil", quantidade=2)],
                      cliente=NS(nome="Cliente teste", telefone="21999999999", observacoes=""),
                      produto=NS(nome="Portátil"), bairro="Centro", valor=100, valor_pago=100,
                      analise_estoque_view=None, pagamentos=[], observacoes="")
        self.agenda = NS(id=9, solicitacao_id=10, solicitacao=self.sol, tipo_evento="entrega",
                         data=self.dia, hora_inicio=time(13), previsao_entrega="13:00",
                         equipe_id=1, equipe=self.equipe, roteirizado=True, status_operacional="pendente")
        self.ctx = dict(
            request=NS(query_params={}, session={"empresa_id": 1}, url=NS(path="/painel/reservas")),
            empresa=NS(nome="Teste", tema="azul", google_calendar_ativo=False, logo_url="", logo_idb_url=""),
            equipes=[self.equipe], equipe_id=1, hoje_iso=self.dia.isoformat(), data_inicial=self.dia.isoformat(),
            data_final=self.dia.isoformat(), situacao_rota="todos", mostrar_entregas=True,
            mostrar_retiradas=True, mostrar_concluidas=False, endereco_loja_operacao="Loja teste",
            url_maps_loja="/maps", url_waze_loja="/waze", mensagens={"preparacao": "", "a_caminho": ""},
            operacoes_vinculadas={}, rotas_por_solicitacao={}, total_itens=1, total_contratos=1,
            total_ativos_agenda=1, total_equipamentos=2, mapa_equipamentos={10: 2},
            resumo_dias={self.dia: {"equipamentos": 2, "contratos": 1}},
            itens=[self.sol], filtro_ativos=True,
        )

    def render(self, name, **kwargs):
        return self.env.get_template("admin/" + name + ".html").render(**(self.ctx | kwargs))

    def test_pausa_sem_contratos(self):
        html = self.render("preparar", itens=[], total_contratos=0, total_equipamentos=0,
                           itens_timeline=[{"tipo_linha":"pausa", "pausa":self.pausa}])
        self.assertIn("0 equipamentos no período · 0 contratos", html)
        self.assertIn('<b>Parada na loja</b>', html)
        self.assertIn("/painel/reservas/pausa-loja/7/concluir", html)
        self.assertIn("/painel/reservas/pausa-loja/7/excluir", html)
        self.assertNotIn("equipamento(s)", html)

    def test_pausa_com_entrega_retirada(self):
        retirada = NS(**(vars(self.agenda) | {"id": 11, "tipo_evento": "retirada"}))
        for entradas in ([{"tipo_linha":"pausa","pausa":self.pausa},
                          {"tipo_linha":"agenda","agenda":self.agenda},
                          {"tipo_linha":"agenda","agenda":retirada}],
                         [{"tipo_linha":"agenda","agenda":self.agenda},
                          {"tipo_linha":"pausa","pausa":self.pausa}]):
            with self.subTest(entradas=len(entradas)):
                html = self.render("preparar", itens=[self.agenda, retirada], itens_timeline=entradas)
                self.assertEqual(html.count("2 equipamentos no período · 1 contratos"), 1)
                self.assertIn('<b>Parada na loja</b>', html)
                self.assertIn("2x Portátil", html)
                self.assertNotIn("equipamento(s)", html)
                self.assertNotIn("10/12: 2 equip.", html)

    def test_agenda_detalhada(self):
        html = self.render("agenda")
        self.assertEqual(html.count("2 equipamentos no período · 1 contratos"), 1)
        self.assertNotIn("Resumo diário", html)
        self.assertNotIn("· 2 equip.", html)
        self.assertIn("2x Portátil", html)

    def test_agenda_aberta_pelo_calendario(self):
        html = self.render("solicitacoes", modo_agenda=True)
        self.assertEqual(html.count("2 equipamentos no período · 1 contratos"), 1)
        self.assertNotIn("Resumo diário", html)
        self.assertNotIn("· 2 equip.", html)
        self.assertIn("2x Portátil", html)

    def test_historico_geral_sem_resumo_diario(self):
        html = self.render("solicitacoes", modo_agenda=False)
        self.assertNotIn("Resumo diário", html)
        self.assertIn("· 2 equip.", html)
        self.assertNotIn("equipamentos no período", html)


if __name__ == "__main__":
    unittest.main()
