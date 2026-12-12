"""Pruebas del caso 2; los servicios geográficos se simulan."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ["NEXO_DB_PATH"] = str(Path(tempfile.gettempdir()) / "nexo_turismo_tests.sqlite3")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import agentes
from models import TripRequest
from almacen import guardar_caso, obtener_caso, confirmar_accion, listar_casos, guardar_mensaje, obtener_mensajes
from inteligencia import indexar_documento, recuperar


class FlujoCasoDosTests(unittest.TestCase):
    def setUp(self):
        self.request = TripRequest(destination="Bogotá, Colombia", interests=["Cultura", "Historia"], budget_cop=150000, hours_available=3, starting_point="Centro de Bogotá")

    def test_solicitud_incompleta_pide_aclaracion_sin_consultar(self):
        with patch.object(agentes, "modo_ia", return_value=False), patch.object(agentes, "geocodificar") as geocode:
            result = agentes.orquestar(TripRequest(destination="Bogotá"))
        self.assertTrue(result["analysis"]["needs_clarification"])
        self.assertIn("interés", result["analysis"]["clarifying_question"])
        geocode.assert_not_called()

    def test_contradiccion_de_presupuesto_y_lujo_pide_aclaracion(self):
        request = self.request.model_copy(update={"interests": ["Experiencia de lujo"], "budget_cop": 10000})
        with patch.object(agentes, "modo_ia", return_value=False):
            result = agentes.orquestar(request)
        self.assertTrue(result["analysis"]["needs_clarification"])
        self.assertIn("contradicción", result["traza"][0]["razon_resumida"])

    def test_solicitud_ajena_al_caso_pide_aclaracion(self):
        request = self.request.model_copy(update={"description": "Necesito ayuda para restablecer mi contraseña de wifi."})
        with patch.object(agentes, "modo_ia", return_value=False):
            result = agentes.orquestar(request)
        self.assertTrue(result["analysis"]["needs_clarification"])
        self.assertIn("turísticos", result["analysis"]["clarifying_question"])

    def test_itinerario_valido_usa_candidatos_y_calcula_ruta(self):
        places = [
            {"id": "node:1", "name": "Museo de Historia", "category": "museum", "address": "Bogotá", "lat": 4.61, "lon": -74.07, "source": "OpenStreetMap Nominatim", "osm_url": "https://www.openstreetmap.org/node/1"},
            {"id": "node:2", "name": "Parque Central", "category": "park", "address": "Bogotá", "lat": 4.62, "lon": -74.08, "source": "OpenStreetMap Nominatim", "osm_url": "https://www.openstreetmap.org/node/2"},
        ]
        route = {"ok": True, "distance_m": 2200, "duration_s": 900, "source": "OSRM", "map_url": "https://example.test/route"}
        with patch.object(agentes, "modo_ia", return_value=False), patch.object(agentes, "recuperar", return_value=[]), patch.object(agentes, "geocodificar", return_value={"label": "Centro", "lat": 4.60, "lon": -74.07}), patch.object(agentes, "buscar_lugares", return_value=(places, [{"resultados": 2}])), patch.object(agentes, "calcular_ruta", return_value=route):
            result = agentes.orquestar(self.request)
        self.assertFalse(result["analysis"]["needs_clarification"])
        self.assertGreater(len(result["analysis"]["stops"]), 0)
        self.assertEqual(result["analysis"]["route"]["source"], "OSRM")
        self.assertIn("por verificar", result["analysis"]["budget_note"])
        serialized = json.loads(json.dumps(result, ensure_ascii=False))
        self.assertIn("analysis", serialized)
        self.assertIn("traza", serialized)

    def test_fallo_geografico_se_informa_sin_fingir_resultado(self):
        with patch.object(agentes, "modo_ia", return_value=False), patch.object(agentes, "recuperar", return_value=[]), patch.object(agentes, "geocodificar", side_effect=TimeoutError()), patch.object(agentes, "buscar_lugares", return_value=([], [])):
            result = agentes.orquestar(self.request)
        self.assertEqual(result["analysis"]["stops"], [])
        self.assertIn("No se obtuvieron lugares", result["warning"])

    def test_guardado_persiste_accion_confirmada(self):
        result = {"analysis": {"needs_clarification": False, "stops": [{"id": "node:1"}]}}
        case_id = guardar_caso({"destination": "Bogotá"}, result)
        saved = confirmar_accion(case_id, {"stops": result["analysis"]["stops"]})
        case = obtener_caso(case_id)
        self.assertEqual(saved["tipo"], "guardar_itinerario")
        self.assertEqual(case["estado"], "itinerario_guardado")
        self.assertIsNotNone(case["action"])

    def test_documento_propio_se_indexa_y_se_recupera(self):
        text = "Guía de Cali: los recorridos culturales del centro incluyen museos, plazas y arquitectura local."
        indexed = indexar_documento("guia_prueba.txt", text.encode("utf-8"))
        fragments = recuperar("Cali recorridos culturales museos arquitectura")
        self.assertGreater(indexed["fragmentos"], 0)
        self.assertTrue(any(item["fuente"] == "guia_prueba.txt" for item in fragments))

    def test_historial_y_chat_se_recuperan_de_sqlite(self):
        case_id = guardar_caso({"destination": "Cali", "interests": ["Cultura"]}, {"analysis": {"title": "Plan para Cali", "stops": []}})
        guardar_mensaje(case_id, "usuario", "¿Qué fuentes se usaron?")
        guardar_mensaje(case_id, "asistente", "La guía turística cargada.")
        history = listar_casos()
        messages = obtener_mensajes(case_id)
        self.assertTrue(any(item["id"] == case_id for item in history))
        self.assertEqual([item["rol"] for item in messages], ["usuario", "asistente"])


if __name__ == "__main__":
    unittest.main()
