"""Entrega 4: enrutador por rol, razonamiento en la traza y configuraciones, sin GPU."""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from model import RoleRouter  # noqa: E402
from orchestrator import Orchestrator  # noqa: E402
from schemas import TraceEvent  # noqa: E402
from test_orchestrator import CANDIDATE, CASE, FORMULATE, analyst, verifier  # noqa: E402

import run_e4  # noqa: E402


class FakeModel:
    """Responde en orden y deja estadísticas como Qwen3Analyst o QwenLLM."""

    def __init__(self, responses, thinking=None):
        self.responses, self.thinking = list(responses), thinking
        self.calls, self.last_stats = [], None

    def generate(self, prompt, adapter_on, max_new_tokens=None):
        self.calls.append((prompt, adapter_on, max_new_tokens))
        self.last_stats = {"tokens_in": 10, "tokens_out": 5, "latency_ms": 1.0, "reached_limit": False}
        if self.thinking is not None:
            self.last_stats.update(model="Qwen/Qwen3-1.7B thinking=on", thinking=self.thinking,
                                   thinking_tokens=3, answer_tokens=2, forced_stop=False)
        return self.responses.pop(0)


class RouterTests(unittest.TestCase):
    def test_cada_etapa_va_a_su_modelo(self):
        base, qwen3 = FakeModel(["b"]), FakeModel(["a"], thinking="pienso")
        router = RoleRouter(base, qwen3)
        self.assertEqual(router.generate("p", False, stage="analista"), "a")
        self.assertEqual(router.last_stats["thinking"], "pienso")
        self.assertEqual(router.generate("p", True, max_new_tokens=7, stage="formulador_candidate"), "b")
        self.assertEqual(base.calls, [("p", True, 7)])
        self.assertIn("QLoRA", router.last_stats["model"])
        self.assertNotIn("thinking", router.last_stats)

    def test_sin_etapa_es_un_error(self):
        with self.assertRaises(ValueError):
            RoleRouter(FakeModel([]), FakeModel([])).generate("p", False)

    def test_orquestador_enruta_y_guarda_el_razonamiento(self):
        base = FakeModel([FORMULATE, CANDIDATE, verifier()])
        qwen3 = FakeModel([analyst()], thinking="Primero identifico los conjuntos.")
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "t.jsonl"
            result = Orchestrator(RoleRouter(base, qwen3)).run(CASE, run_id="run", trace_path=trace)
            events = [TraceEvent.model_validate_json(l) for l in trace.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(result.status, "aceptado")
        self.assertEqual(len(qwen3.calls), 1)
        self.assertEqual(len(base.calls), 3)
        answers = [e for e in events if e.event == "respuesta"]
        self.assertEqual(answers[0].actor, "analista")
        self.assertEqual(answers[0].output["thinking"], "Primero identifico los conjuntos.")
        self.assertIn("Qwen3", answers[0].output["model"])
        self.assertTrue(all("thinking" not in e.output for e in answers[1:]))


class ConfigTests(unittest.TestCase):
    def test_configuraciones_solo_cambian_el_modo_thinking(self):
        on, _ = run_e4.load_config("thinking_on")
        off, _ = run_e4.load_config("thinking_off")
        self.assertTrue(on["analyst_model"]["thinking"])
        self.assertFalse(off["analyst_model"]["thinking"])
        strip = lambda c: {k: v for k, v in c.items() if k not in ("status", "analyst_model")}
        self.assertEqual(strip(on), strip(off))
        self.assertEqual({k: v for k, v in on["analyst_model"].items() if k != "thinking"},
                         {k: v for k, v in off["analyst_model"].items() if k != "thinking"})

    def test_modo_oficial_son_los_15_casos_de_la_entrega_3(self):
        cases = run_e4.load_cases("official")
        self.assertEqual(list(cases), [f"opt_{i:02}" for i in range(1, 16)])
        self.assertTrue(all(set(c) == {"id", "title", "problem"} for c in cases.values()))

    def test_reanuda_y_rechaza_otra_identidad(self):
        _, config = run_e4.load_config("thinking_on")
        cases = run_e4.load_cases("development", ["dev01"])
        with tempfile.TemporaryDirectory() as temporary:
            out = Path(temporary)
            run_e4.prepare_dir(out, {"config": "thinking_on", "git_commit": "a"})
            run_e4.prepare_dir(out, {"config": "thinking_on", "git_commit": "b"})  # otro commit, mismo código
            with self.assertRaises(ValueError):
                run_e4.prepare_dir(out, {"config": "thinking_off", "git_commit": "a"})



class AdapterHfTests(unittest.TestCase):
    def test_hashes_de_hugging_face_son_los_del_adapter_original(self):
        import hashlib
        import zipfile

        with zipfile.ZipFile(run_e4.ADAPTER_ZIP) as archive:
            original = {n: hashlib.sha256(archive.read(n)).hexdigest() for n in archive.namelist()}
        for name in ("thinking_on", "thinking_off"):
            raw, _ = run_e4.load_config(name)
            self.assertEqual(raw["adapter_hf"]["sha256"], original)
            self.assertEqual(raw["adapter_hf"]["revision"], "0c0f5d51ac860a3996230eeb4d42c7ec3c482333")


if __name__ == "__main__":
    unittest.main()
