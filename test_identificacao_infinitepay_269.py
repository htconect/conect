"""Identificação no assunto do e-mail via order_nsu, sem mudar a cobrança."""
import ast
import unittest
import uuid
from datetime import datetime
from pathlib import Path

TREE = ast.parse(Path(__file__).with_name("app.py").read_text())
FUNCS = {n.name: n for n in TREE.body if isinstance(n, ast.FunctionDef)}
ns = {"datetime": datetime, "uuid": uuid}
exec(compile(ast.Module(body=[FUNCS["_identificacao_checkout_contrato"]], type_ignores=[]),
             "app.py", "exec"), ns)
identificar = ns["_identificacao_checkout_contrato"]


class IdentificacaoCheckoutTest(unittest.TestCase):
    def test_tres_tipos(self):
        for tipo, marcador, descricao in (
            ("sinal", "SINAL", "Pagamento de sinal"),
            ("integral", "INTEGRAL", "Pagamento integral"),
            ("restante", "COMPLEMENTO", "Complemento de pagamento (saldo restante)"),
        ):
            with self.subTest(tipo=tipo):
                codigo, titulo = identificar(1, 305, tipo)
                self.assertRegex(codigo, rf"^CONECT-1-305-{marcador}-\d{{14}}-[A-F0-9]{{8}}$")
                self.assertEqual(titulo, descricao)
                self.assertLessEqual(len(codigo), 120)

    def test_unicidade_e_empresas_separadas(self):
        codigos = {identificar(1, 305, "restante")[0] for _ in range(50)}
        self.assertEqual(len(codigos), 50)
        self.assertTrue(identificar(2, 305, "restante")[0].startswith("CONECT-2-305-COMPLEMENTO-"))

    def test_checkout_usa_mesmo_codigo_em_payload_e_banco(self):
        codigo = ast.unparse(FUNCS["infinitepay_criar_checkout"])
        self.assertIn("tipo_registro = 'restante' if ja_pagou else tipo", codigo)
        self.assertIn("_identificacao_checkout_contrato(empresa.id, item.id, tipo_registro)", codigo)
        self.assertIn("order_nsu=order_nsu", codigo)
        self.assertIn("'order_nsu': order_nsu", codigo)
        self.assertIn("tipo_pagamento=tipo_registro", codigo)
        self.assertIn("'description': descricao", codigo)
        self.assertLess(codigo.index("if pendente:"), codigo.index("_identificacao_checkout_contrato("))
        self.assertIn("valor = saldo if ja_pagou or tipo == 'integral' else sinal_restante", codigo)


if __name__ == "__main__":
    unittest.main()
