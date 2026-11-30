import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from en_vivo import card, contraste_html, correr_en_vivo, correr_funcion_en_vivo, entregas_previas  # noqa: E402

DEMO = ROOT.parent / "results/demo_colab/afinado/traces"


def events():
    path = sorted(DEMO.glob("*.jsonl"))[0]
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


class CardTests(unittest.TestCase):
    def test_marks_tuned_step_and_shows_plan_and_requirements(self):
        cards = [c for c in (card(e) for e in events()) if c]
        joined = "".join(cards)
        self.assertIn("adapter QLoRA ENCENDIDO", joined)
        self.assertIn("plan escrito por el modelo base", joined)
        self.assertIn("5 requisitos", joined)
        self.assertIn("pide revisar", joined)
        self.assertIn("se agotó el presupuesto", joined)
        self.assertIn("presupuesto_agotado", cards[-1])

    def test_unknown_event_is_skipped(self):
        self.assertIsNone(card({"actor": "otro", "event": "nada"}))


class LiveTests(unittest.TestCase):
    def test_streams_events_written_by_subprocess(self):
        source = sorted(DEMO.glob("*.jsonl"))[0]
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "traces" / "x.jsonl"
            script = ("import sys,time,pathlib;src=pathlib.Path(sys.argv[1]);dst=pathlib.Path(sys.argv[2]);"
                      "dst.parent.mkdir(parents=True,exist_ok=True);f=dst.open('w',encoding='utf-8')\n"
                      "for l in src.read_text(encoding='utf-8').splitlines(True):\n"
                      " f.write(l);f.flush();time.sleep(0.01)\n"
                      "print('listo')")
            shown, text = [], []
            code = correr_en_vivo([sys.executable, "-c", script, source, target], cwd=Path(tmp),
                                  trace_root=Path(tmp), show_html=shown.append, show_text=text.append, poll=0.05)
            self.assertEqual(code, 0)
            self.assertIn("listo", text)
            self.assertEqual(len(shown), len([e for e in events() if card(e)]))


class InProcessTests(unittest.TestCase):
    def test_streams_events_written_by_thread_and_returns_value(self):
        import time
        source = sorted(DEMO.glob("*.jsonl"))[0]
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "afinado" / "traces" / "x.jsonl"

            def work():
                target.parent.mkdir(parents=True)
                with target.open("w", encoding="utf-8") as stream:
                    for line in source.read_text(encoding="utf-8").splitlines(True):
                        stream.write(line)
                        stream.flush()
                        time.sleep(0.005)
                return "ok"

            shown = []
            value = correr_funcion_en_vivo(work, Path(tmp), show_html=shown.append, poll=0.02)
            self.assertEqual(value, "ok")
            self.assertEqual(len(shown), len([e for e in events() if card(e)]))

    def test_reraises_errors_from_the_thread(self):
        def fail():
            raise RuntimeError("sin GPU")
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(RuntimeError):
            correr_funcion_en_vivo(fail, Path(tmp), show_html=lambda m: None, poll=0.01)


class ArchiveTests(unittest.TestCase):
    def test_previous_deliverables_and_reference(self):
        rows = entregas_previas()
        self.assertEqual(len(rows), 3)
        self.assertIn("0.65", "".join(n for _, n in rows.values()).replace(",", "."))
        self.assertIn("Entrega 2", contraste_html(rows))


if __name__ == "__main__":
    unittest.main()
