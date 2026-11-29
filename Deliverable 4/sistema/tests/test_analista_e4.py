"""Entrega 4: listas entregadas como diccionario por Qwen3-1.7B con thinking."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agents.analista import _normalize  # noqa: E402

PROBLEM = "Una planta fabrica productos. Se desea maximizar la ganancia total. La tierra disponible es 100."


def spec(**overrides):
    base = {"sets": [{"name": "P", "description": "productos"}],
            "objective": {"sense": "max", "description": "ganancia total", "evidence": {"text": "E2"}},
            "requirements": [{"id": "U1", "kind": "objective", "text": "maximizar la ganancia",
                              "evidence": {"text": "E2"}}]}
    base.update(overrides)
    return {"action": "deliver", "spec": base}


class CoerceListsTests(unittest.TestCase):
    def test_diccionario_de_objetos_pasa_a_lista_con_la_clave_como_nombre(self):
        warnings = []
        data = {"g": {"description": "ganancia unitaria", "indexed_by": ["P"]},
                "L": {"name": "L", "description": "tierra disponible"}}
        out = _normalize(spec(data=data), "c1", PROBLEM, warnings)
        names = [item["name"] for item in out["spec"]["data"]]
        self.assertEqual(names, ["g", "L"])
        self.assertTrue(any("diccionario" in w for w in warnings))

    def test_decisiones_usan_symbol_como_clave(self):
        out = _normalize(spec(decisions={"x": {"description": "cantidad", "indexed_by": ["P"]}}), "c1", PROBLEM, [])
        self.assertEqual(out["spec"]["decisions"][0]["symbol"], "x")

    def test_un_solo_objeto_se_envuelve(self):
        out = _normalize(spec(data={"name": "L", "description": "tierra disponible"}), "c1", PROBLEM, [])
        self.assertEqual(len(out["spec"]["data"]), 1)

    def test_otras_formas_siguen_rechazadas(self):
        with self.assertRaises(ValueError):
            _normalize(spec(data="L = 100"), "c1", PROBLEM, [])
        with self.assertRaises(ValueError):
            _normalize(spec(data={"L": 100}), "c1", PROBLEM, [])


if __name__ == "__main__":
    unittest.main()
