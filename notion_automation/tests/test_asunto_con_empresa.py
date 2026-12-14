"""Asunto con el nombre de la empresa (pedido del 14-dic-2026).

Hay personas que reciben correos de VARIAS empresas en la misma casilla. Gmail
y Outlook agrupan en una sola conversación los correos del mismo remitente con
el mismo asunto: con 'Resumen impuestos Noviembre' para todas, el cliente veía
solo el último. Con el nombre de la empresa en el asunto, cada uno llega aparte.
"""
from unittest.mock import patch
import email_sender as es
import notion_client as nc
import handlers.rrhh as rrhh
from tests.test_handlers import _page_rrhh


class TestAsuntoF29:
    def test_incluye_mes_y_empresa(self):
        assert (es.asunto_f29("Noviembre 2026", "CONSTRUCTORA DEMO SPA")
                == "Resumen impuestos Noviembre - CONSTRUCTORA DEMO SPA")

    def test_empresas_distintas_dan_asuntos_distintos(self):
        assert es.asunto_f29("Noviembre 2026", "EMPRESA A") != es.asunto_f29("Noviembre 2026", "EMPRESA B")

    def test_sin_nombre_queda_como_antes(self):
        assert es.asunto_f29("Noviembre 2026", "") == "Resumen impuestos Noviembre"

    def test_sin_mes_igual_lleva_empresa(self):
        assert es.asunto_f29("", "EMPRESA A") == "Resumen impuestos - EMPRESA A"

    def test_enviar_f29_usa_el_asunto_con_empresa(self, monkeypatch):
        monkeypatch.setenv("SENDGRID_API_KEY", "fake")
        with patch.object(es, "_enviar_via_sendgrid") as m:
            es.enviar(destinatario="cliente@example.com", nombre="CONSTRUCTORA DEMO SPA",
                      mes="Noviembre 2026", monto="1000")
        assert m.call_args.args[4] == "Resumen impuestos Noviembre - CONSTRUCTORA DEMO SPA"


class TestAsuntoRRHH:
    def test_formato_con_separador_espaciado(self):
        with patch.object(nc, "get_page", return_value=_page_rrhh(nombre="EMPRESA A")), \
             patch.object(nc, "derivar_month_desde_base", return_value="Noviembre 2026"), \
             patch.object(nc, "update_props"), \
             patch.object(es, "enviar", return_value="seba@x.com") as env:
            assert rrhh.procesar("p1")["ok"] is True
        assert env.call_args.kwargs["asunto"] == "Imposiciones Noviembre 2026 - EMPRESA A"
