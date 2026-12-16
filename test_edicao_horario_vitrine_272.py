"""Regressões do horário na edição completa de contratos da Vitrine."""
import ast
from datetime import date, datetime, time, timedelta
from pathlib import Path
from types import SimpleNamespace as NS
import unittest

ROOT = Path(__file__).resolve().parent
TREE = ast.parse((ROOT / "app.py").read_text())
NOMES = {
    "retirada_obrigatoria_ativa", "_hora_maxima_retirada_empresa",
    "_data_retirada_manual", "_validar_hora_retirada_obrigatoria",
    "_campos_retirada_edicao", "_projetar_horarios_edicao_completa",
}
UTILS = ast.parse((ROOT / "utils.py").read_text())
funcoes = [n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name in NOMES]
funcoes += [n for n in UTILS.body if isinstance(n, ast.FunctionDef) and n.name == "somar_minutos"]
ns = dict(date=date, datetime=datetime, time=time, timedelta=timedelta, Empresa=NS, Solicitacao=NS)
exec(compile(ast.Module(body=funcoes, type_ignores=[]), "<funcoes>", "exec"), ns)


class EdicaoHorarioVitrineTest(unittest.TestCase):
    def setUp(self):
        self.dia = date(2026, 12, 17)
        self.empresa = NS(retirada_cortesia_proximo_dia=True, retirada_hora_maxima="22:00")
        self.projetar = ns["_projetar_horarios_edicao_completa"]
        self.campos = ns["_campos_retirada_edicao"]

    def test_cortesia_nao_valida_fim_tardio_ou_hora_oculta(self):
        item = NS(retirada_obrigatoria=False, retirada_data=None, data_evento=self.dia,
                  retirada_hora=None, hora_fim=time(23))
        campos = self.campos(item)
        self.assertEqual(campos["retirada_hora"], "")
        self.assertEqual(campos["retirada_data"], "")
        p = self.projetar(self.empresa, time(17), self.dia, 360, 0, False, "", "23:00")
        self.assertEqual(p["fim"], time(23))
        self.assertTrue(p["cortesia"])
        self.assertFalse(p["obrigatoria"])
        self.assertIsNone(p["data"])
        self.assertIsNone(p["hora"])

    def test_recalcula_horario_original_da_vitrine(self):
        item = NS(retirada_obrigatoria=True, retirada_data=self.dia, data_evento=self.dia,
                  retirada_hora=time(20), hora_fim=time(20))
        campos = self.campos(item)
        self.assertEqual(campos["retirada_hora"], "")
        for inicio, fim in [(time(15), time(20)), (time(17), time(22)), (time(14), time(19))]:
            p = self.projetar(self.empresa, inicio, self.dia, 300, 0, True, "", campos["retirada_hora"])
            self.assertEqual(p["fim"], fim)
            self.assertEqual(p["hora"], fim)
            self.assertEqual(p["data"], self.dia)
            self.assertTrue(p["obrigatoria"])

    def test_horario_definido_manual_e_limites(self):
        item = NS(retirada_obrigatoria=True, retirada_data=self.dia, data_evento=self.dia,
                  retirada_hora=time(22), hora_fim=time(20))
        self.assertEqual(self.campos(item)["retirada_hora"], "22:00")
        p = self.projetar(self.empresa, time(16), self.dia, 300, 0, True, "", "22:00")
        self.assertEqual(p["fim"], time(21))
        self.assertEqual(p["hora"], time(22))
        for inicio, hora in [(time(16), "20:00"), (time(16), "23:00"), (time(18), ""), (time(19), "")]:
            with self.assertRaises(ValueError):
                self.projetar(self.empresa, inicio, self.dia, 300, 0, True, "", hora)

    def test_empresa_sem_cortesia_continua_obrigatoria(self):
        self.empresa.retirada_cortesia_proximo_dia = False
        p = self.projetar(self.empresa, time(17), self.dia, 300, 0, False, "", "")
        self.assertEqual(p["hora"], time(22))
        with self.assertRaises(ValueError):
            self.projetar(self.empresa, time(18), self.dia, 300, 0, False, "", "")

    def test_periodo_preserva_data_e_hora_nao_definida(self):
        dia = date(2026, 12, 24)
        item = NS(retirada_obrigatoria=True, retirada_data=date(2026,12,26), data_evento=dia,
                  retirada_hora=None, hora_fim=time(23))
        campos = self.campos(item)
        self.assertEqual(campos["retirada_data"], "2026-12-26")
        self.assertEqual(campos["retirada_hora"], "")
        p = self.projetar(self.empresa, time(18), dia, 300, 0, False, campos["retirada_data"], "")
        self.assertEqual(p["data"], item.retirada_data)
        self.assertTrue(p["obrigatoria"])
        self.assertFalse(p["cortesia"])
        self.assertIsNone(p["hora"])
        self.assertEqual(self.projetar(self.empresa, time(18), dia, 300, 0, False, campos["retirada_data"], "09:00")["hora"], time(9))

    def test_template_e_salvamento_conectados(self):
        template = (ROOT / "templates/admin/contrato_novo.html").read_text()
        self.assertIn('retirada-obrigatoria-box{% if not modo_edicao %} etapa-manual{% endif %}', template)
        self.assertIn('campoHora.disabled=!ativo || !(mesmoDia || periodo)', template)
        salvar = next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == "salvar_solicitacao_completa")
        code = ast.unparse(salvar)
        self.assertIn("_projetar_horarios_edicao_completa(", code)
        self.assertIn("duracao_base = duracao_salva", code)
        self.assertIn("marcadores_vitrine", code)


if __name__ == "__main__":
    unittest.main()
