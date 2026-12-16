"""Testes do modo financeiro: lógica, controle de rotas, integração opcional e renderização."""
import ast
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from datetime import date
from calendar import monthrange

APP = Path(__file__).with_name("app.py")
TREE = ast.parse(APP.read_text())

class HTTPException(Exception):
    def __init__(self, status_code, detail=None, headers=None):
        self.status_code, self.detail, self.headers = status_code, detail, headers

def extrair(nome, **kwargs):
    node = next(x for x in TREE.body if isinstance(x, ast.FunctionDef) and x.name == nome)
    node = ast.parse(ast.unparse(node)).body[0]
    node.decorator_list = []
    ns = dict(globals(), **kwargs)
    exec(compile(ast.Module(body=[node], type_ignores=[]), "app.py", "exec"), ns)
    return ns[nome]

class FinanceiroSimplificadoTest(unittest.TestCase):
    def test_intervalo_e_mes_atual(self):
        f = extrair("_periodo_recebimentos_contratos")
        self.assertEqual(f("", "", date(2026, 12, 10)), (date(2026,12,1), date(2026,12,31)))
        self.assertEqual(f("", "", date(2024,2,10)), (date(2024,2,1), date(2024,2,29)))
        self.assertEqual(f("2026-12-10", "2026-12-09", date.today()), (date(2026,12,10),)*2)
        with self.assertRaises(HTTPException):
            f("data invalida", "", date.today())

    def test_todas_as_rotas_financeiras_antigas_protegidas(self):
        f = extrair("_rota_financeiro_completo")
        count = 0
        for n in TREE.body:
            if not isinstance(n, (ast.FunctionDef,ast.AsyncFunctionDef)):
                continue
            for d in n.decorator_list:
                if not isinstance(d, ast.Call) or not d.args or not isinstance(d.args[0], ast.Constant):
                    continue
                path = d.args[0].value
                if not isinstance(path,str) or not isinstance(d.func,ast.Attribute):
                    continue
                method = d.func.attr.upper()
                if path.startswith(("/painel/financeiro", "/painel/evolucao-financeira", "/painel/relatorios/financeiro", "/painel/relatorios/evolucao-vendas")) or path.endswith("/conciliar"):
                    self.assertEqual(f(path,method), path not in {"/painel/financeiro", "/painel/financeiro/caixinha", "/painel/financeiro/caixinha/repasse"})
                    self.assertIn("Depends(empresa_logada)", ast.unparse(n.args))
                    count += 1
        self.assertGreaterEqual(count, 35)
        for p in ("/painel/solicitacao/1/pagamento","/painel/pagamento/1/editar","/painel/pagamento/1/excluir"):
            self.assertFalse(f(p,"POST"))
        self.assertFalse(f("/painel/financeiro","GET"))

    def test_bloqueio_empresa_e_modos(self):
        f = extrair("empresa_logada", Request=object, Session=object, Empresa=object,
                    Depends=lambda v: None, get_db=lambda:None,
                    _rota_financeiro_completo=extrair("_rota_financeiro_completo"),
                    _empresa_cache_obter=lambda db,i:None, empresa_cache_invalidar=lambda i:None,
                    empresa_cache_salvar=lambda emp:None)
        for modo in (False,True):
            emp=NS(id=2,financeiro_simplificado=modo)
            db=NS(get=lambda cls,i:emp)
            for method,path in (("GET","/painel/financeiro"),("GET","/painel/evolucao-financeira"),("POST","/painel/financeiro/importar"),("POST","/painel/pagamento/9/conciliar"),("POST","/painel/solicitacao/1/pagamento")):
                req=NS(method=method,url=NS(path=path),session={"empresa_id":2})
                bloqueado=modo and path not in ("/painel/financeiro","/painel/solicitacao/1/pagamento")
                if bloqueado:
                    with self.assertRaises(HTTPException) as exc: f(req,db)
                    self.assertEqual(exc.exception.status_code,303 if method=="GET" else 403)
                else:
                    self.assertIs(f(req,db),emp)

    def test_relatorio_isolado_de_bancos(self):
        f=next(x for x in TREE.body if isinstance(x,ast.FunctionDef) and x.name=="_dados_recebimentos_contratos")
        code=ast.unparse(f)
        self.assertIn("Pagamento.empresa_id == empresa_id",code)
        self.assertIn("Solicitacao.empresa_id == empresa_id",code)
        self.assertIn("_filtro_contratos_ativos_agenda()",code)
        self.assertIn("Pagamento.data_pagamento.between(inicio, fim)",code)
        self.assertIn("Solicitacao.data_evento.between(inicio, fim)",code)
        self.assertNotIn("LancamentoBanco",code)
        self.assertNotIn("conciliado_em",code)

    def test_schema_migracao_obrigatoria(self):
        startup=next(x for x in TREE.body if isinstance(x,ast.FunctionDef) and x.name=="startup")
        code=ast.unparse(startup)
        self.assertLess(code.index("_garantir_schema_financeiro_simplificado(engine)"),code.index("if not _startup_manutencao_habilitada()"))
        self.assertIn("DEFAULT false",ast.unparse(next(x for x in TREE.body if isinstance(x,ast.FunctionDef) and x.name=="_garantir_schema_financeiro_simplificado")))

class FinanceiroSimplificadoVisualTest(unittest.TestCase):
    def setUp(self):
        from jinja2 import Environment, FileSystemLoader
        self.env=Environment(loader=FileSystemLoader(Path(__file__).parent/"templates"))
        self.env.filters["moeda_br"]=lambda value:f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
        self.env.globals.update(APP_VERSION="1.0.247")
    def ctx(self,modo):
        return dict(empresa=NS(nome="Viviokê",tema="azul",financeiro_simplificado=modo),request=NS(session={"empresa_id":2,"acesso_total":True},url=NS(path="/painel/financeiro"),query_params={}),pode_financeiro=True)
    def test_menu_independente_empresa(self):
        for modo in (True,False):
            html=self.env.get_template("admin/relatorios.html").render(**self.ctx(modo))
            if modo:
                self.assertIn("Contratos e recebimentos",html)
                self.assertIn("<span>Recebimentos</span>",html)
                self.assertNotIn("Financeiro mensal por categoria",html)
                self.assertNotIn('href="/painel/evolucao-financeira"',html)
            else:
                self.assertIn("Financeiro mensal por categoria",html)
                self.assertIn("Evolução de aluguéis",html)
                self.assertIn("<span>Financeiro</span>",html)
    def test_render_relatorio(self):
        html=self.env.get_template("admin/recebimentos_contratos.html").render(**self.ctx(True),
            inicio=date(2026,12,1),fim=date(2026,12,31),total_contratos=3,total_confirmados=2,total_pendentes=1,valor_contratado=900,total_recebido=450,a_receber=500,recebido_cancelados=100,
            formas=[{"forma":"PIX","quantidade":2,"valor":450}])
        for fragment in ("Contratos na agenda","2 confirmados · 1 pendentes","R$ 900,00","R$ 450,00","R$ 500,00","PIX","Data do pagamento","Recebido de contratos cancelados: R$ 100,00","data_inicial=2026-12-01&amp;data_final=2026-12-31&amp;ativos=1"):
            self.assertIn(fragment,html)
        self.assertNotIn("Importar extrato",html)
    def test_relatorio_sem_pagamentos(self):
        html=self.env.get_template("admin/recebimentos_contratos.html").render(**self.ctx(True),
            inicio=date(2026,12,1),fim=date(2026,12,31),total_contratos=0,valor_contratado=0,total_recebido=0,a_receber=0,formas=[])
        self.assertIn("Nenhum pagamento registrado",html)

class FinanceiroSimplificadoSQLTest(unittest.TestCase):
    def test_valores_reais_por_empresa_e_periodo(self):
        try:
            import sqlalchemy as sa
            from sqlalchemy.orm import Session, declarative_base
        except ImportError:
            self.skipTest("SQLAlchemy indisponível neste ambiente")
        Base=declarative_base()
        class Sol(Base):
            __tablename__="solicitacoes"
            id=sa.Column(sa.Integer,primary_key=True)
            empresa_id=sa.Column(sa.Integer)
            transferencia_origem_id=sa.Column(sa.Integer)
            transferencia_copia_id=sa.Column(sa.Integer)
            empresa_transferida_id=sa.Column(sa.Integer)
            humiat_status=sa.Column(sa.String)
            cancelado_em=sa.Column(sa.DateTime)
            status=sa.Column(sa.String)
            data_evento=sa.Column(sa.Date)
            valor=sa.Column(sa.Float)
            valor_pago=sa.Column(sa.Float)
        class Pag(Base):
            __tablename__="pagamentos"
            id=sa.Column(sa.Integer,primary_key=True)
            empresa_id=sa.Column(sa.Integer)
            solicitacao_id=sa.Column(sa.Integer)
            data_pagamento=sa.Column(sa.Date)
            valor=sa.Column(sa.Float)
            forma_pagamento=sa.Column(sa.String)
        engine=sa.create_engine("sqlite://")
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            d=date(2026,12,5)
            db.add_all([Sol(id=1,empresa_id=2,status="aceito",data_evento=d,valor=300,valor_pago=100),
                Sol(id=2,empresa_id=2,status="aceito",data_evento=date(2027,1,1),valor=500,valor_pago=150),
                Sol(id=3,empresa_id=2,status="aceito",data_evento=d,valor=600,valor_pago=300,transferencia_origem_id=4,humiat_status="transferencia_estoque_validado"),
                Sol(id=4,empresa_id=1,status="aceito",data_evento=d,valor=600,valor_pago=300,transferencia_copia_id=3,empresa_transferida_id=2),
                Sol(id=5,empresa_id=2,status="pre_reserva",data_evento=d,valor=50,valor_pago=0),
                Sol(id=6,empresa_id=2,status="cancelada",data_evento=d,valor=800,valor_pago=100),
                Sol(id=7,empresa_id=2,status="vitrine_pre_reserva",data_evento=d,valor=500,valor_pago=0),
                Sol(id=8,empresa_id=2,status="aguardando_nova_data",data_evento=d,valor=500,valor_pago=100),
                Sol(id=9,empresa_id=2,status="aceito",data_evento=d,valor=500,valor_pago=0,transferencia_origem_id=999),
                # Uma origem válida repassada para outra empresa não entra no total local.
                Sol(id=10,empresa_id=2,status="aceito",data_evento=d,valor=900,valor_pago=100,transferencia_copia_id=11,empresa_transferida_id=1),
                Sol(id=11,empresa_id=1,status="aceito",data_evento=d,valor=900,valor_pago=100,transferencia_origem_id=10,humiat_status="transferencia_estoque_validado")])
            db.add_all([Sol(id=i,empresa_id=2,status="aceito",data_evento=d,valor=100,valor_pago=0) for i in range(20,27)])
            db.add_all([Pag(empresa_id=2,solicitacao_id=1,data_pagamento=d,valor=100,forma_pagamento="pix"),
                Pag(empresa_id=2,solicitacao_id=2,data_pagamento=d,valor=150,forma_pagamento="cartão"),
                Pag(empresa_id=2,solicitacao_id=3,data_pagamento=d,valor=50,forma_pagamento="cartao"),
                Pag(empresa_id=1,solicitacao_id=4,data_pagamento=d,valor=300,forma_pagamento="pix"),
                Pag(empresa_id=2,solicitacao_id=4,data_pagamento=d,valor=900,forma_pagamento="pix"),
                Pag(empresa_id=2,solicitacao_id=1,data_pagamento=date(2026,11,5),valor=100,forma_pagamento="pix"),
                Pag(empresa_id=2,solicitacao_id=6,data_pagamento=d,valor=100,forma_pagamento="pix")])
            db.commit()
            ns=dict(Solicitacao=Sol,func=sa.func,and_=sa.and_,or_=sa.or_,select=sa.select,aliased=sa.orm.aliased,
                    STATUS_AGENDA_NAO_CONTABILIZAVEIS={"cancelada","cancelado_cliente","rejeitada","aguardando_nova_data","vitrine_pre_reserva"})
            ns["_filtro_reserva_fisica"]=extrair("_filtro_reserva_fisica",**ns)
            ns["_filtro_agenda_empresa_executora"]=extrair("_filtro_agenda_empresa_executora",**ns)
            ns["_filtro_contratos_ativos_agenda"]=extrair("_filtro_contratos_ativos_agenda",**ns)
            f=extrair("_dados_recebimentos_contratos",Session=Session,Pagamento=Pag,case=sa.case,STATUS_CONTRATO_APROVADO={"aceito"},**ns)
            dados=f(db,2,date(2026,12,1),date(2026,12,31))
            self.assertEqual((dados["total_contratos"],dados["valor_contratado"],dados["a_receber"],dados["total_recebido"]),(10,1650,1250,400))
            self.assertEqual((dados["total_confirmados"],dados["total_pendentes"],dados["recebido_cancelados"]),(9,1,100))
            self.assertIn({"forma":"Cartão","quantidade":2,"valor":200.0},dados["formas"])

if __name__=="__main__":
    unittest.main()
