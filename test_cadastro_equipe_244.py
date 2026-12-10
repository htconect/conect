"""Teste isolado da rota real, com formulário HTTP e persistência simulada."""
import ast
import unittest
from pathlib import Path
from typing import Optional
from fastapi import Depends, FastAPI, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.testclient import TestClient


class Empresa:
    def __init__(self, id):
        self.id = id


class Equipe:
    def __init__(self, empresa_id):
        self.empresa_id = empresa_id


class IntegrityError(Exception):
    pass


class Session:
    def __init__(self):
        self.empresas = {1: Empresa(1), 2: Empresa(2)}
        self.equipes = {}
        self.commits = 0

    def get(self, model, id):
        return (self.empresas if model is Empresa else self.equipes).get(id)

    def add(self, equipe):
        equipe.id = len(self.equipes) + 1
        self.equipes[equipe.id] = equipe

    def commit(self):
        self.commits += 1

    def rollback(self):
        pass


class CadastroEquipeTest(unittest.TestCase):
    def setUp(self):
        self.db = Session()
        app = FastAPI()
        source = Path(__file__).with_name("app.py").read_text()
        route = next(node for node in ast.parse(source).body
                     if isinstance(node, ast.FunctionDef) and node.name == "admin_salvar_equipe")
        namespace = dict(globals(), app=app, get_db=lambda: self.db,
                         admin_geral_logado=lambda: True, _empresa_modulo_ativo=lambda empresa, modulo: True)
        exec(compile(ast.Module(body=[route], type_ignores=[]), "app.py", "exec"), namespace)
        self.client = TestClient(app, follow_redirects=False)

    def post(self, **fields):
        return self.client.post("/admin/empresa/1/equipes", data=fields)

    def test_criar_campos_vazios(self):
        self.assertEqual(self.post(nome="Viviokê", equipe_id="", ordem="", ativo="1").status_code, 303)
        self.assertEqual(self.db.equipes[1].nome, "Viviokê")
        self.assertEqual(self.db.equipes[1].ordem, 0)
        self.assertTrue(self.db.equipes[1].ativa)

    def test_criar_zero(self):
        self.assertEqual(self.post(nome="Equipe 1", equipe_id="0", ordem="0", ativo="1").status_code, 303)
        self.assertEqual(self.db.equipes[1].empresa_id, 1)

    def test_editar_e_desativar(self):
        self.post(nome="Equipe 1", equipe_id="0", ordem="0", ativo="1")
        self.assertEqual(self.post(nome="Nova", equipe_id="1", ordem="5").status_code, 303)
        self.assertEqual(len(self.db.equipes), 1)
        self.assertEqual(self.db.equipes[1].nome, "Nova")
        self.assertEqual(self.db.equipes[1].ordem, 5)
        self.assertFalse(self.db.equipes[1].ativa)

    def test_rejeitar_id_ou_ordem_invalidos(self):
        self.assertEqual(self.post(nome="Equipe", equipe_id="abc", ordem="0").status_code, 400)
        self.assertEqual(self.post(nome="Equipe", equipe_id="0", ordem="abc").status_code, 400)
        self.assertEqual(self.post(nome="Equipe", equipe_id="999", ordem="0").status_code, 404)
        self.assertEqual(self.db.commits, 0)

    def test_nao_editar_equipe_de_outra_empresa(self):
        self.db.add(Equipe(2))
        self.assertEqual(self.post(nome="Equipe", equipe_id="1", ordem="0").status_code, 404)
        self.assertEqual(self.db.commits, 0)


if __name__ == "__main__":
    unittest.main()
