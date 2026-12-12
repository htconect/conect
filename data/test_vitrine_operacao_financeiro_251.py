import unittest
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace as NS
from test_recursos_parceria_249 import extrair

ROOT = Path(__file__).parent

class TestVitrine251(unittest.TestCase):
    def test_estoque_minimo_periodo_e_bloqueios(self):
        d = date(2026, 12, 15)
        dias = [d + timedelta(days=i) for i in range(3)]
        p = NS(id=1, ativo=True, eh_combo=False, tipo_cadastro="principal", quantidade_disponivel=5)
        recurso = NS(id=10, ativo=True, quantidade_estoque=3, nome="JBL", tipo="acessorio")
        chamadas = []
        def lote(db, ids, datas, ctx):
            chamadas.append((ids, datas))
            ctx.update(mapa={1:{1:{10:1}}}, produtos={(1,dias[1]):{1:2}},
                       parciais={(1,dias[2]):{1:1}}, bloqueados={})
            return {(1,dias[1]):{10:2}}, {}, {(1,dias[2]):{10:1}}
        ns = dict(_empresa_modulo_ativo=lambda e,m:True,
                  _vinculos_recursos_compartilhados=lambda db,e:[],
                  _consumos_recursos_periodo_lote=lote,
                  _itens_estoque_empresa=lambda *a,**k:[recurso],
                  ProdutoServico=object, ItemProdutoServicoEstoque=object)
        for nome in ("_comprometido_principais","_estoque_compartilhado_produto","_limite_recursos_produto"):
            extrair(nome, ns)
        estoque = extrair("_estoque_vitrine_lote",ns)
        disp, mapa, saldos, limites = estoque(None, NS(id=1), dias, [p], {1:p}, {1:{1:1}}, True)
        self.assertEqual(disp, {1:1})
        self.assertEqual(saldos, {10:1})
        self.assertEqual(limites, {1:dias[1]})
        self.assertEqual(len(chamadas),1)
    def test_pendencias_link_aplica_tipo_e_equipe(self):
        from jinja2 import Environment
        from urllib.parse import urlsplit, parse_qs
        from html import unescape
        fonte = (ROOT/"templates/admin/painel.html").read_text()
        link = fonte.split('{% for a in pendencias_operacao %}',1)[1].split('href="',1)[1].split('"',1)[0]
        for tipo, chave in [('entrega','mostrar_entregas'),('retirada','mostrar_retiradas')]:
            a=NS(id=22, data=date(2026,12,11), tipo_evento=tipo, equipe_id=3, empresa_parceira_id=None)
            url=urlsplit(unescape(Environment().from_string(link).render(a=a)))
            qs=parse_qs(url.query)
            self.assertEqual(qs[chave],['1'])
            self.assertEqual(qs['data_inicial'],['2026-12-11'])
            self.assertEqual(qs['data_final'],['2026-12-11'])
            self.assertEqual(qs['equipe_id'],['3'])
            self.assertNotIn('mostrar_concluidas',qs)
            self.assertEqual(url.fragment,'operacao-22')
    def test_data_manual_e_galeria(self):
        fin=(ROOT/"templates/admin/financeiro.html").read_text()
        self.assertEqual(fin.count('name="data" value="{{ hoje.isoformat() }}" required'),3)
        vit=(ROOT/"templates/publico/vitrine.html").read_text()
        self.assertIn('<span data-src="{{ foto }}"></span>',vit)
        self.assertIn("'.source-fotos [data-src]'",vit)
        self.assertIn('loading="lazy"',vit)

if __name__ == "__main__":
    unittest.main()
