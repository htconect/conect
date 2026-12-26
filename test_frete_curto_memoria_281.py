"""Testes offline das funções reais, sem banco, Google ou dependências de produção."""
import ast
import asyncio
import json
import logging
import math
import os
import re
import threading
import types
import unicodedata
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.request import Request as UrlRequest

ROOT = Path(__file__).parent
TREE = ast.parse((ROOT / "app.py").read_text())
FUNCS = {n.name: n for n in TREE.body if isinstance(n, ast.FunctionDef)}
CEP = "21031670"
# Coordenadas de teste; diferença de aproximadamente 9,9km, não uma consulta real.
CHEGADA = (-22.86, -43.25)
REF_ERRADA = (-22.95, -43.25)
DADOS = {"logradouro":"Rua Araguari","bairro":"Ramos","cidade":"Rio de Janeiro","estado":"RJ"}
EMPRESA = types.SimpleNamespace(id=1, frete_tipo="km", frete_cep_origem="21031000",
    frete_endereco_origem="Rua João Romariz, 313, Ramos, Rio de Janeiro, RJ", frete_valor_km=5)


class Resposta:
    def __init__(self, dados): self.dados = dados
    def __enter__(self): return self
    def __exit__(self, *args): pass
    def read(self, *args): return json.dumps(self.dados).encode()


def rota(metros=170, parcial=False, chegada=CHEGADA, origem_parcial=False, tipo="street_address"):
    return {"routes":[{"distanceMeters":metros, "legs":[{"endLocation":{"latLng":{
        "latitude":chegada[0], "longitude":chegada[1]}}}]}],
        "geocodingResults":{"origin":{"placeId":"loja","partialMatch":origem_parcial},
            "destination":{"placeId":"destino","partialMatch":parcial,"type":[tipo]}}}


def postal(provedor, coords):
    lat, lon = coords
    if provedor == "brasilapi":
        return {"cep":CEP,"state":"RJ","city":"Rio de Janeiro","location":{"coordinates":{"latitude":lat,"longitude":lon}}}
    return {"cep":CEP,"state":"RJ","city":"Rio de Janeiro","lat":lat,"lng":lon}


def ambiente():
    ns = dict(os=os, re=re, math=math, json=json, unicodedata=unicodedata,
        UrlRequest=UrlRequest, HTTPError=HTTPError, URLError=URLError,
        Empresa=object, geo_logger=logging.getLogger("test.frete281"),
        _CEP_GEO_REFERENCIA_CACHE={}, _dados_cep_brasil=lambda c:DADOS,
        _RATE_LIMIT_BUCKETS={}, _RATE_LIMIT_LOCK=threading.Lock(),
        _RATE_LIMIT_ULTIMA_LIMPEZA=0, _RATE_LIMIT_MAX_CHAVES=3)
    nomes = ["_cep_limpo","_coordenadas_validas_brasil","_coordenadas_cep_referencia",
        "_rotas_parciais_conferidas_por_cep","_calcular_rota_google_km","_calcular_frete_vitrine","_rate_limit_consumir"]
    exec(compile(ast.Module(body=[FUNCS[n] for n in nomes],type_ignores=[]),"app.py","exec"),ns)
    return ns


class FreteCurto(unittest.TestCase):
    def setUp(self):
        self.ns = ambiente()
        self.env = patch.dict(os.environ, {"GOOGLE_MAPS_API_KEY":"test-only"})
        self.env.start()
        self.addCleanup(self.env.stop)

    def calcular(self, google):
        self.ns["urlopen"] = google
        return self.ns["_calcular_frete_vitrine"](EMPRESA,CEP,"69")

    def test_170_metros_endereco_exato_uma_unica_consulta(self):
        chamadas=[]
        def google(req, timeout=10):
            chamadas.append(req.full_url)
            return Resposta(rota())
        r=self.calcular(google)
        self.assertEqual(r["tipo"],"km")
        self.assertEqual(r["distancia_ida_km"],0.17)
        self.assertEqual(r["quantidade_km"],0.34)
        self.assertEqual(r["valor"],1.70)
        self.assertFalse(r.get("consultar",False))
        self.assertEqual(len(chamadas),1)

    def test_metros_minimos_sem_arredondar_para_zero(self):
        r=self.calcular(lambda *a,**k:Resposta(rota(1)))
        self.assertEqual(r["distancia_ida_km"],0.001)
        self.assertEqual(r["quantidade_km"],0.002)
        self.assertEqual(r["valor"],0.01)

    def test_distancias_falsas_continuam_bloqueadas(self):
        for metros in (0,-1,None,True,float("nan"),float("inf"),20000001):
            with self.subTest(metros=metros):
                r=self.calcular(lambda *a,**k:Resposta(rota(metros)))
                self.assertTrue(r["consultar"])
                self.assertEqual(r["valor"],0)

    def test_referencia_9_9_km_errada_consulta_segunda_fonte(self):
        chamadas=[]
        def google(req, timeout=10):
            url=req.full_url; chamadas.append(url)
            if "brasilapi" in url: return Resposta(postal("brasilapi",REF_ERRADA))
            if "awesomeapi" in url: return Resposta(postal("awesomeapi",CHEGADA))
            return Resposta(rota(parcial=True,tipo="route"))
        r=self.calcular(google)
        self.assertEqual(r["tipo"],"km")
        self.assertAlmostEqual(r["valor"],1.7)
        self.assertTrue(r["frete_estimado_cep"])
        self.assertEqual(self.ns["_CEP_GEO_REFERENCIA_CACHE"][CEP][2],"awesomeapi")
        self.assertEqual(len(chamadas),3)

    def test_duas_referencias_distantes_mantem_aprovacao_manual(self):
        def google(req, timeout=10):
            url=req.full_url
            if "brasilapi" in url: return Resposta(postal("brasilapi",REF_ERRADA))
            if "awesomeapi" in url: return Resposta(postal("awesomeapi",REF_ERRADA))
            return Resposta(rota(parcial=True,tipo="route"))
        r=self.calcular(google)
        self.assertTrue(r["consultar"])
        self.assertEqual(r["valor"],0)
        self.assertEqual(self.ns["_CEP_GEO_REFERENCIA_CACHE"][CEP][2],"brasilapi")

    def test_segunda_fonte_de_outro_municipio_nao_valida(self):
        def google(req, timeout=10):
            url=req.full_url
            if "brasilapi" in url: return Resposta(postal("brasilapi",REF_ERRADA))
            if "awesomeapi" in url: return Resposta({**postal("awesomeapi",CHEGADA),"city":"Niterói"})
            return Resposta(rota(parcial=True,tipo="route"))
        self.assertTrue(self.calcular(google)["consultar"])

    def test_segunda_consulta_mantem_bairro_sem_cep(self):
        destinos=[]
        def google(req, timeout=10):
            if "brasilapi" in req.full_url: return Resposta(postal("brasilapi",REF_ERRADA))
            if "awesomeapi" in req.full_url: return Resposta(postal("awesomeapi",REF_ERRADA))
            endereco=json.loads(req.data)["destination"]["address"]
            destinos.append(endereco)
            return Resposta(rota(parcial="CEP" in endereco,tipo="route" if "CEP" in endereco else "street_address"))
        r=self.calcular(google)
        self.assertEqual(r["distancia_ida_km"],0.17)
        self.assertIn("Ramos",destinos[1])
        self.assertNotIn("CEP",destinos[1])
        self.assertFalse(r["frete_estimado_cep"])
        self.assertEqual(len(destinos),2)

    def test_rota_fallback_por_cep_menor_200m(self):
        def google(req, timeout=10):
            if "brasilapi" in req.full_url: return Resposta(postal("brasilapi",CHEGADA))
            if "awesomeapi" in req.full_url: return Resposta(postal("awesomeapi",CHEGADA))
            endereco=json.loads(req.data)["destination"]["address"]
            if "69" in endereco: return Resposta({"routes":[]})
            return Resposta(rota(170,tipo="postal_code"))
        r=self.calcular(google)
        self.assertEqual(r["fonte"],"google_routes_cep")
        self.assertEqual(r["valor"],1.7)
        self.assertTrue(r["frete_estimado_cep"])

    def test_origem_parcial_nunca_aprovada(self):
        r=self.calcular(lambda *a,**k:Resposta(rota(origem_parcial=True)))
        self.assertTrue(r["consultar"])

    def test_valor_normal_e_fixo_nao_mudaram(self):
        r=self.calcular(lambda *a,**k:Resposta(rota(10100)))
        self.assertEqual((r["distancia_ida_km"],r["quantidade_km"],r["valor"]),(10.1,20.2,101.0))
        emp=types.SimpleNamespace(id=1,frete_tipo="fixo",frete_valor_fixo=25)
        self.assertEqual(self.ns["_calcular_frete_vitrine"](emp,CEP,"69")["valor"],25)


class MemoriaTest(unittest.TestCase):
    def test_limitador_expira_chaves_sem_liberar_ativas(self):
        ns=ambiente()
        f=ns["_rate_limit_consumir"]
        self.assertTrue(f("antiga",1000,600,1))
        self.assertTrue(f("ativa",1500,600,1))
        self.assertTrue(f("ativa2",1500,600,1))
        self.assertFalse(f("nova",1501,600,1))
        self.assertFalse(f("ativa",1501,600,1))
        self.assertTrue(f("nova",1620,600,1))
        self.assertNotIn("antiga",ns["_RATE_LIMIT_BUCKETS"])
        self.assertIn("ativa",ns["_RATE_LIMIT_BUCKETS"])
        self.assertFalse(f("ativa",1620,600,1))

    def test_detalhe_limitado_e_memoria_processo(self):
        # O módulo só precisa importar event; SQLAlchemy não é necessário
        # para testar o limite e o middleware de diagnóstico.
        import sys
        from unittest.mock import Mock
        sqlalchemy=types.ModuleType("sqlalchemy")
        sqlalchemy.event=Mock()
        ns={}
        with patch.dict(sys.modules, {"sqlalchemy":sqlalchemy}):
            exec(compile((ROOT/"performance_monitor.py").read_text(),"performance_monitor.py","exec"),ns)
        ns["PERFORMANCE_MAX_DETAILS"]=20
        dados={}
        for i in range(1000): ns["_adicionar_detalhe"](dados,"slow_sql",{"ms":i})
        self.assertEqual(len(dados["slow_sql"]),20)
        self.assertEqual(dados["slow_sql_omitidos"],980)
        memoria=ns["_memoria_processo_mb"]()
        if Path("/proc/self/status").exists():
            self.assertGreater(memoria["rss_mb"],0)
        async def endpoint(scope, receive, send):
            self.assertEqual(ns["_ativas_monitoradas"],1)
            raise RuntimeError("simulado")
        async def testar():
            with self.assertRaises(RuntimeError):
                await ns["PerformanceMiddleware"](endpoint)({"type":"http","path":"/painel","method":"GET"},None,None)
        ns["PERFORMANCE_MONITORING"]=True
        ns["PERFORMANCE_ROUTES"]=["all"]
        asyncio.run(testar())
        self.assertEqual(ns["_ativas_monitoradas"],0)
        with self.assertLogs("conect.performance",level="INFO") as capturado:
            ns["_registrar_salto_memoria"](
                {"path":"/e/empresa/contrato/TOKEN-SECRETO",
                 "route":types.SimpleNamespace(path="/e/{slug}/contrato/{solicitacao_id}")},
                {"rss_mb":200.0},{"rss_mb":225.0},
                {"request_id":"teste","method":"GET","total_ms":100,"status":200})
        log=" ".join(capturado.output)
        self.assertIn("MEM_JUMP",log)
        self.assertIn("/e/{slug}/contrato/{solicitacao_id}",log)
        self.assertNotIn("TOKEN-SECRETO",log)

    def test_limpeza_midias_nao_carrega_imagem(self):
        src=ast.unparse(FUNCS["_limpar_midias_contexto"])
        self.assertIn("load_only(MidiaImagem.id)",src)
        self.assertIn("MidiaImagem.empresa_id == empresa_id",src)
        self.assertIn("midia.id not in manter_ids",src)


if __name__ == "__main__":
    unittest.main()
