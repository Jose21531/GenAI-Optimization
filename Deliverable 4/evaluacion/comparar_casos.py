"""Genera docs/casos/: una página por caso con las salidas de los cinco sistemas.

Para cada uno de opt_01–opt_15 muestra el enunciado, la formulación de referencia, el análisis del
Analista (con y sin thinking), el plan que recibe el Formulador y la respuesta final de cada sistema
con su nota FOM-5 corregida y los errores que señaló el juez. El índice resume las notas y cuánto se
parece cada salida a la del QLoRA de una llamada.

  python "Deliverable 4/evaluacion/comparar_casos.py"
"""

from __future__ import annotations

import csv
import difflib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
D4 = HERE.parent
REPO = D4.parent
sys.path.insert(0, str(HERE))

from evaluar_e4 import load_published  # noqa: E402

OUT = D4 / "docs/casos"
SYSTEMS = [("control", "Control · prompt directo (E1)"), ("qlora", "1 · QLoRA, una llamada (E2)"),
           ("e3", "2 · Tres agentes (E3)"), ("off", "3 · Qwen3 sin thinking"), ("on", "4 · Qwen3 con thinking")]
SUMMARY_KEYS = {"control": "control_prompt_directo_E1", "qlora": "qlora_E2", "e3": "tres_agentes_E3_full",
                "off": "analista_qwen3_sin_thinking", "on": "analista_qwen3_con_thinking"}


def read_jsonl(path):
    return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def scored(path):
    with open(path, encoding="utf-8-sig") as stream:
        return {row["id"]: row for row in csv.DictReader(stream)}


def trace_details(config: str, case: str) -> dict:
    """Primer análisis entregado y primer plan del Formulador en la traza oficial."""
    path = next((D4 / f"results/official/{config}/traces").glob(f"*-{case}-*.jsonl"))
    spec, plan, thinking = None, None, None
    for e in read_jsonl(path):
        out = e.get("output") or {}
        if e["actor"] == "analista" and e["event"] == "respuesta" and out.get("thinking") and thinking is None:
            thinking = out.get("thinking_tokens")
        if spec is None and e["actor"] == "analista" and e["event"] == "decision":
            spec = (out.get("artifact") or {}).get("spec")
        if plan is None and e["actor"] == "formulador" and e["event"] == "respuesta" \
                and out.get("stage") == "formulador_plan":
            plan = out.get("raw")
    return {"spec": spec, "plan": plan, "thinking_tokens": thinking, "trace": path.relative_to(D4).as_posix()}


def fmt(x: float) -> str:
    return f"{x:.2f}".replace(".", ",")


def fence(text: str) -> str:
    return "```text\n" + (text.strip() or "(respuesta vacía)") + "\n```"


def errors(raw) -> str:
    if isinstance(raw, list):
        items = raw
    else:
        try:
            items = json.loads(raw) if raw else []
        except json.JSONDecodeError:
            items = [raw]
    return "\n".join(f"- {i}" for i in items) or "- (sin errores fatales)"


def main():
    gold, archived = load_published()
    summary = json.loads((D4 / "results/evaluation/summary.json").read_text(encoding="utf-8"))
    ids = summary["ids"]
    e3 = {r["id"]: r for r in read_jsonl(REPO / "Deliverable 3/results/evaluation-15/full/judgments.jsonl")}
    on = scored(D4 / "results/evaluation/thinking_on/scored.csv")
    off = scored(D4 / "results/evaluation/thinking_off/scored.csv")
    rows = {"control": archived["baseline"], "qlora": archived["QLoRA"], "e3": e3, "off": off, "on": on}
    OUT.mkdir(parents=True, exist_ok=True)

    index = ["# Comparación caso a caso", "",
             "Generado por `evaluacion/comparar_casos.py`. Notas FOM-5 v2 (0–5) con la regla \"respuesta vacía = 0\". "
             "La columna *igual al QLoRA* mide cuánto se parece el texto final de cada sistema de agentes a la respuesta "
             "del QLoRA de una llamada (1,00 = idéntico). El análisis está en [../analisis.md](../analisis.md).", "",
             "| Caso | " + " | ".join(label for _, label in SYSTEMS) + " | igual al QLoRA (E3 / off / on) |",
             "|---|" + "---:|" * len(SYSTEMS) + "---|"]
    for case in ids:
        scores = summary["por_caso"][case]
        qtext = archived["QLoRA"][case]["candidate"]
        sims = [difflib.SequenceMatcher(None, qtext, rows[k][case]["candidate"]).ratio() for k in ("e3", "off", "on")]
        best = max(scores[SUMMARY_KEYS[k]] for k, _ in SYSTEMS)
        cells = [(f"**{fmt(scores[SUMMARY_KEYS[k]])}**" if scores[SUMMARY_KEYS[k]] == best and best > 0
                  else fmt(scores[SUMMARY_KEYS[k]])) for k, _ in SYSTEMS]
        index.append(f"| [{case}]({case}.md) {gold[case]['title']} | " + " | ".join(cells) + " | "
                     + " / ".join(fmt(s) for s in sims) + " |")

        details = {c: trace_details(name, case) for c, name in (("off", "thinking_off"), ("on", "thinking_on"))}
        page = [f"# {case} · {gold[case]['title']}", "", "[← índice](README.md) · [análisis](../analisis.md)", "",
                "| Sistema | Nota FOM-5 |", "|---|---:|"]
        page += [f"| {label} | {fmt(scores[SUMMARY_KEYS[k]])} |" for k, label in SYSTEMS]
        page += ["", "## Enunciado", "", gold[case]["problem"], "",
                 "## Formulación de referencia (solo la ve el juez)", "", gold[case]["reference_model"], "",
                 "Requisitos que revisa el juez:", ""]
        page += [f"- **{r['id']}** ({r['kind']}): {r['text']}" for r in gold[case]["requirements"]]
        for c, title in (("off", "sin thinking"), ("on", "con thinking")):
            d = details[c]
            page += ["", f"## Analista Qwen3 {title}", ""]
            if d["thinking_tokens"]:
                page.append(f"Razonó {d['thinking_tokens']} tokens antes de responder (primer intento).")
            if d["spec"]:
                page += ["Requisitos que entregó al Formulador:", ""]
                page += [f"- **{r.get('id')}** ({r.get('kind')}): {r.get('text')}" for r in d["spec"].get("requirements", [])]
            else:
                page.append("**No entregó un análisis válido**: el caso termina sin formulación.")
            if d["plan"]:
                page += ["", "Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado "
                         "recibe con la orden de incluirlas todas:", "", fence(d["plan"])]
            page += ["", f"Traza: [`{d['trace']}`](../../{d['trace']})"]
        page += ["", "## Respuestas finales y errores señalados por el juez"]
        for k, label in SYSTEMS:
            row = rows[k][case]
            page += ["", f"### {label} · {fmt(scores[SUMMARY_KEYS[k]])}", "",
                     "<details><summary>Ver respuesta</summary>", "", fence(row["candidate"]), "", "</details>", "",
                     "Errores según el juez:", "", errors(row.get("fatal_errors_v2", ""))]
        (OUT / f"{case}.md").write_text("\n".join(page) + "\n", encoding="utf-8")
    (OUT / "README.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    print(f"{len(ids)} páginas en {OUT}")


if __name__ == "__main__":
    main()
