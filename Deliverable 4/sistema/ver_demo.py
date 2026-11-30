"""Arma una página HTML con la demostración (lo mismo que muestra el cuaderno 04).

  python "Deliverable 4/sistema/ver_demo.py" --dir "Deliverable 4/results/demo_local" --out demo.html

La carpeta debe tener las subcarpetas base/ y afinado/ que deja demo_video.py.
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

from ver_traza import analyst_same, comparison_html, trace_html

ROOT = Path(__file__).resolve().parent


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    case = json.loads((ROOT / "data/diagnostic_oftalmo_input.jsonl").read_text(encoding="utf-8").splitlines()[0])
    gen = json.loads((args.dir / "afinado" / "generation.json").read_text(encoding="utf-8"))
    trace = lambda name: sorted((args.dir / name / "traces").glob("*.jsonl"))[0]
    same = analyst_same(args.dir / "base", args.dir / "afinado")
    page = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>Demo Entrega 4 · Formulador base vs afinado</title>
<style>body{{font-family:system-ui,sans-serif;background:#fff;color:#1b1f23;max-width:1150px;margin:24px auto;padding:0 16px}}
h1{{color:#1B3A5C}} h2{{color:#2C6AA0;border-bottom:2px solid #E08A2C;padding-bottom:4px;margin-top:32px}}
.case{{background:#f6f8fa;padding:12px 16px;border-radius:8px;white-space:pre-wrap;line-height:1.45}}
.note{{color:#5b6770;font-size:13px}}</style></head><body>
<h1>Entrega 4 · Formulador base frente a afinado</h1>
<p class="note">Sistema de tres agentes (Analista Qwen3-1.7B con thinking → Formulador Qwen2.5-1.5B → Verificador Qwen2.5-1.5B).
Única diferencia entre las corridas: el adapter QLoRA del Formulador, descargado de Hugging Face
({html.escape(str(gen.get('git_commit', ''))[:7])}). Precisión del Analista: {html.escape(gen.get('analyst_precision', ''))};
modelo base: {html.escape(gen.get('base_precision', 'fp16'))}. El Analista entregó el mismo análisis en las dos corridas: {'sí' if same else 'no'}.</p>
<h2>1. La entrada (igual para los dos)</h2>
<p><b>{html.escape(case['title'])}</b></p><div class="case">{html.escape(case['problem'])}</div>
<h2>2. Resultado: Formulador base frente a afinado</h2>
<p class="note">Fíjate en la apertura y<sub>i</sub>, el vínculo x<sub>ij</sub> ≤ y<sub>i</sub>, la cardinalidad Σ y<sub>i</sub> = 2 y el peso p<sub>j</sub> en el objetivo.</p>
{comparison_html(args.dir / 'base', args.dir / 'afinado')}
<h2>3. Mensajes entre agentes · Formulador afinado</h2>
<p class="note">Haz clic en "razonamiento" o "prompt" para desplegarlos.</p>
{trace_html(trace('afinado'))}
<h2>4. Mensajes entre agentes · Formulador base</h2>
{trace_html(trace('base'))}
</body></html>"""
    args.out.write_text(page, encoding="utf-8")
    print(f"Página: {args.out.resolve()}")


if __name__ == "__main__":
    main()
