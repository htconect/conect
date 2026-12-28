"""Regressões de contagem de equipamentos e valores separados de repasses."""
import ast
import unittest
from datetime import date
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parent
TREE = ast.parse((ROOT / 'app.py').read_text())
def funcao(nome):
    return next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name==nome)
def carregar(nome, ns):
    exec(compile(ast.Module(body=[funcao(nome)],type_ignores=[]), '<teste>', 'exec'), ns)
    return ns[nome]

class TestEvolucaoRepasses283(unittest.TestCase):
    def test_filtros_agenda_e_repasse_de_contrato(self):
        principal=ast.unparse(funcao('_dados_evolucao_financeira'))
        repasses=ast.unparse(funcao('_dados_evolucao_repasses'))
        self.assertIn('_filtro_contratos_ativos_agenda()', principal)
        self.assertIn('Solicitacao.empresa_transferida_id.is_(None)', principal)
        self.assertIn('func.sum(expressao_equipamentos())', principal)
        self.assertIn('func.sum(Solicitacao.valor)', principal)
        self.assertIn('func.sum(Solicitacao.valor)', repasses)
        self.assertIn('func.sum(Solicitacao.valor_repasse)', repasses)
        self.assertIn('Solicitacao.empresa_transferida_id.isnot(None)', repasses)
        self.assertIn('Solicitacao.transferencia_origem_id.is_(None)', repasses)
        self.assertIn('STATUS_AGENDA_NAO_CONTABILIZAVEIS', repasses)
        self.assertNotIn('Agenda.empresa_parceira_id', principal+repasses)
    def test_grafico_e_totais_valores_distintos(self):
        anos=[2024,2025,2026]
        meses=[str(i) for i in range(1,13)]
        campos=('quantidade','contratos','valor','valor_repasse','quantidade_na_agenda','contratos_na_agenda')
        dados={a:{m:dict.fromkeys(campos,0) for m in range(1,13)} for a in anos}
        dados[2026][12].update(quantidade=15,contratos=13,valor=9000,valor_repasse=1300)
        grafico=carregar('_grafico_evolucao_repasses',{})(dados,anos,meses)
        totais=carregar('_totais_evolucao_repasses',{})(dados,anos)
        self.assertEqual(grafico['series'][-1]['quantidades'][11],15)
        self.assertEqual(grafico['series'][-1]['valores'][11],9000)
        self.assertEqual(grafico['series'][-1]['valores_repasses'][11],1300)
        self.assertEqual(totais[2026]['valor'],9000)
        self.assertEqual(totais[2026]['quantidade'],15)
        self.assertEqual(totais[2026]['contratos'],13)
    def test_cabecalho_agenda_separa_legados_sem_alterar_operacao(self):
        fonte=ast.unparse(funcao('_agenda_resumo_mensal'))
        self.assertIn('item.empresa_transferida_id is not None',fonte)
        self.assertIn('equipamentos_repasse_inicio',fonte)
        self.assertIn('return (resumo, total_alugueis_mes)',fonte)
        tpl=(ROOT/'templates/admin/agenda_geral.html').read_text()
        self.assertIn('total_alugueis_mes - repasse_equip',tpl)
        self.assertIn('total_contratos_mes - repasse_contratos',tpl)
    def test_cards_financeiros_totais_e_subtotais_e_links(self):
        import re
        fonte=ast.unparse(funcao('financeiro'))
        for periodo in ('cards','semana'):
            for grupo in ('proprios','transferidos'):
                campo=f'equipamentos_{periodo}_{grupo}'
                self.assertIn(f"'{campo}': total_equipamentos(contratos_{periodo}_{grupo}, mapa_cards)",fonte)
        tpl=(ROOT/'templates/admin/financeiro.html').read_text()
        try:
            from jinja2 import Environment
        except ModuleNotFoundError:
            self.skipTest("Renderização requer Jinja2")
        env=Environment()
        env.filters['moeda_br']=lambda v: f"{v:,.2f}".replace(',','X').replace('.',',').replace('X','.')
        macros='\n'.join(re.findall(r'{% macro (?:conferencia_url|divisao_contratos)\(.*?{%[- ]+endmacro %}',tpl,re.S))
        macros=macros.replace('{%- endmacro %}','{% endmacro %}')
        html=env.from_string(macros+"""
{{ divisao_contratos(inicio,fim,40000,9408.01,true) }}
{{ divisao_contratos(inicio,fim,84,13) }}
""").render(inicio=date(2026,12,1),fim=date(2026,12,31),empresa=NS(nome='Karaokê RJ'),conta=None)
        self.assertIn('R$ 40.000,00',html)
        self.assertIn('R$ 9.408,01',html)
        self.assertIn('origem=proprios',html)
        self.assertIn('origem=transferidos',html)
        self.assertIn('>84<',html)
        self.assertIn('>13<',html)
        self.assertIn('valor_total_contratos_cards|moeda_br',tpl)
        self.assertIn('valor_total_contratos_semana|moeda_br',tpl)
    def test_graficos_independentes_e_historico_sem_inventar_repasses(self):
        tpl=(ROOT/'templates/admin/evolucao_financeira.html').read_text()
        self.assertIn("configurarGrafico('grafico-evolucao', dados, 'data-grafico-tipo')",tpl)
        self.assertIn("configurarGrafico('grafico-repasses', dadosRepasses, 'data-repasse-tipo')",tpl)
        self.assertIn('Valor integral dos contratos transferidos',tpl)
        self.assertIn('Sem histórico de repasses',tpl)
        self.assertIn("dado.origem == 'sem_dados'",tpl)

# Integração real do SQLAlchemy/SQLite, quando as dependências do Conect
# estiverem instaladas. Não acessa nenhum banco de produção.
try:
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from database import Base
    from models import Empresa, Cliente, ProdutoServico, Solicitacao, ReservaItem
    from datetime import time, datetime, timedelta
    import app
    SQL_DISPONIVEL=True
except ModuleNotFoundError:
    SQL_DISPONIVEL=False

@unittest.skipUnless(SQL_DISPONIVEL, 'Requer dependências do Conect (requirements.txt)')
class TestEvolucaoRepassesSQL283(unittest.TestCase):
    def test_agenda_valores_49000_menos_9000_e_equipamentos(self):
        engine=create_engine('sqlite:///:memory:')
        try:
            Base.metadata.create_all(engine)
            with Session(engine,autoflush=False) as db:
                a=Empresa(nome='Origem',slug='origem283')
                b=Empresa(nome='Destino',slug='destino283')
                db.add_all([a,b]);db.flush()
                ca=Cliente(empresa_id=a.id,nome='A',identificador='a')
                cb=Cliente(empresa_id=b.id,nome='B',identificador='b')
                pa=ProdutoServico(empresa_id=a.id,nome='A')
                pb=ProdutoServico(empresa_id=b.id,nome='B')
                db.add_all([ca,cb,pa,pb]);db.flush()
                dia=date(2026,12,24)
                def pedido(e,c,p,qtd,valor,**kw):
                    attrs=dict(empresa_id=e.id,cliente_id=c.id,produto_id=p.id,
                               data_evento=dia,hora_inicio=time(12),status='aceito',valor=valor)
                    attrs.update(kw)
                    x=Solicitacao(**attrs);db.add(x);db.flush()
                    db.add(ReservaItem(empresa_id=e.id,solicitacao_id=x.id,produto_id=p.id,nome=p.nome,quantidade=qtd))
                    db.flush()
                    return x
                pedido(a,ca,pa,4,30000,retirada_obrigatoria=True,retirada_data=dia+timedelta(days=2))
                pedido(a,ca,pa,2,10000,status='aguardando_aceite')
                origem=pedido(a,ca,pa,3,9000,empresa_transferida_id=b.id,valor_repasse=1000)
                copia=pedido(b,cb,pb,3,9000,transferencia_origem_id=origem.id,humiat_status='transferencia_estoque_validado')
                origem.transferencia_copia_id=copia.id
                pedido(a,ca,pa,5,5000,status='cancelada')
                pedido(a,ca,pa,6,6000,status='aguardando_nova_data')
                pedido(a,ca,pa,7,7000,status='vitrine_pre_reserva')
                db.commit()
                principal=app._dados_evolucao_financeira(db,a.id,[2026])[2026][12]
                repasse=app._dados_evolucao_repasses(db,a.id,[2026])[2026][12]
                resumo,agenda=app._agenda_resumo_mensal(db,a,date(2026,12,1),date(2026,12,31))
                self.assertEqual((principal['quantidade'],principal['contratos'],principal['valor']),(6,2,40000))
                self.assertEqual(agenda,6)
                self.assertEqual((repasse['quantidade'],repasse['valor'],repasse['valor_repasse']),(3,9000,1000))
                self.assertEqual(repasse['quantidade_na_agenda'],0)
                self.assertEqual(app._dados_evolucao_financeira(db,b.id,[2026])[2026][12]['quantidade'],3)
                self.assertEqual(app._dados_evolucao_repasses(db,b.id,[2026])[2026][12]['quantidade'],0)
                # Externo/legado ainda visível na agenda física: o cabeçalho
                # e o relatório excluem sem apagar o contrato ou mexer no estoque.
                pedido(a,ca,pa,2,500,empresa_transferida_id=b.id,valor_repasse=50)
                db.commit()
                repasse=app._dados_evolucao_repasses(db,a.id,[2026])[2026][12]
                resumo,agenda=app._agenda_resumo_mensal(db,a,date(2026,12,1),date(2026,12,31))
                self.assertEqual(agenda,8)
                self.assertEqual(sum(x.get('equipamentos_repasse_inicio',0) for x in resumo.values()),2)
                self.assertEqual(repasse['quantidade_na_agenda'],2)
                self.assertEqual(app._dados_evolucao_financeira(db,a.id,[2026])[2026][12]['valor'],40000)
        finally:
            engine.dispose()

if __name__=='__main__': unittest.main()
