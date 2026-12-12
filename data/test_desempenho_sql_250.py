"""Integração opcional: instalar requirements.txt para executar."""
import unittest
from datetime import timedelta
from sqlalchemy import event
from test_recursos_parceria_sql_249 import TestRecursosParceriaSQL
import app

class TestDesempenhoSQL250(TestRecursosParceriaSQL):
    def test_lote_muitas_datas_sem_n_mais_um(self):
        a=self.pedido(self.a,self.pa,1)
        b=self.pedido(self.b,self.pb,1)
        self.confirmar(self.a,a)
        self.confirmar(self.b,b)
        vinculos=app._vinculos_recursos_compartilhados(self.db,self.a.id)
        datas=[self.dia+timedelta(days=i) for i in range(12)]
        alvos=[(a.id,self.dia)] + [(10000+i,dia) for i,dia in enumerate(datas)]
        consultas=[]
        def contar(*args): consultas.append(1)
        event.listen(self.engine,"before_cursor_execute",contar)
        try:
            lote=app._saldos_parceria_lote(self.db,self.a.id,alvos,vinculos)
        finally:
            event.remove(self.engine,"before_cursor_execute",contar)
        self.assertLessEqual(len(consultas),10)
        for sid,dia in alvos:
            individual=app._comprometimento_recursos_data(self.db,self.a.id,dia,sid)
            self.assertEqual(lote[sid].get(self.jbl.id,0),individual.get(self.jbl.id,0))
        # Recebedora: cota, origem e exclusão de consumo do próprio contrato.
        alvos_b=[(b.id,self.dia),(999,self.dia)]
        lote_b=app._saldos_parceria_lote(self.db,self.b.id,alvos_b,
            app._vinculos_recursos_compartilhados(self.db,self.b.id))
        for sid,dia in alvos_b:
            individual=app._comprometimento_recursos_data(self.db,self.b.id,dia,sid)
            self.assertEqual(lote_b[sid].get(self.proxy.id,0),individual.get(self.proxy.id,0))

if __name__=='__main__': unittest.main()
