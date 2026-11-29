"""FOM-5 v2 sobre las corridas oficiales de la Entrega 4 (Analista con thinking on/off).

Usa sin cambios el juez, la calibración y la agregación de la Entrega 3
(`Deliverable 3/eval/`, solo lectura). Compara por ID, sobre opt_01–opt_15, con:
baseline y QLoRA archivados (Entrega 2), tres agentes `full` (Entrega 3) y entre sí.

Desde la raíz del repositorio:
  # 1) GPU T4: juzgar (reanuda por ID si se corta)
  python "Deliverable 4/evaluacion/evaluar_e4.py" score \
      --source thinking_on="Deliverable 4/results/official/thinking_on" \
      --source thinking_off="Deliverable 4/results/official/thinking_off" --output /content/drive/MyDrive/E4_eval
  # 2) CPU: resumen con diferencias pareadas, IC bootstrap y métricas del Analista
  python "Deliverable 4/evaluacion/evaluar_e4.py" summarize --source ... --output <misma carpeta>
Cada --source puede repetirse para un mismo nombre si los 15 casos se repartieron entre cuentas.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from uuid import uuid4

REPO = Path(__file__).resolve().parents[2]
D3 = REPO / "Deliverable 3"
sys.path.insert(0, str(D3))  # eval/ de la Entrega 3, solo lectura

from eval.artifacts import canonical_hash, load_published, read_jsonl, sha256  # noqa: E402
from eval.legacy import CALIBRATION_SHA256, JUDGE_MODEL, JUDGE_REVISION, KERNEL_SHA256  # noqa: E402
from eval.pipeline import _append, _base_record, _calibrate, _checkpoint, _judge, _write_json  # noqa: E402
from eval.statistics import paired_difference  # noqa: E402

CONFIGS = ("thinking_on", "thinking_off")
IDS = [f"opt_{i:02}" for i in range(1, 16)]
D3_FULL = D3 / "results/evaluation-15/full/judgments.jsonl"


def parse_sources(values: list[str]) -> dict[str, list[Path]]:
    sources: dict[str, list[Path]] = defaultdict(list)
    for value in values:
        name, sep, folder = value.partition("=")
        if not sep or name not in CONFIGS or not folder:
            raise ValueError("Usa --source thinking_on=carpeta y --source thinking_off=carpeta")
        sources[name].append(Path(folder))
    if set(sources) != set(CONFIGS):
        raise ValueError("Se requieren las dos configuraciones: thinking_on y thinking_off")
    return dict(sources)


def load_runs(name: str, folders: list[Path]) -> tuple[dict[str, dict], dict, list[Path]]:
    """Une las salidas de una configuración (una o varias cuentas) y valida su identidad."""
    rows, identities, traces = {}, [], []
    for folder in folders:
        ident = json.loads((folder / "generation.json").read_text(encoding="utf-8"))
        if ident.get("deliverable") != 4 or ident.get("mode") != "official" or ident.get("config") != name:
            raise ValueError(f"{folder}: no es una corrida oficial de {name}")
        identities.append({k: v for k, v in ident.items() if k not in ("inputs_sha256", "git_commit")})
        for row in read_jsonl(folder / "outputs.jsonl"):
            if row["problem_id"] in rows:
                raise ValueError(f"{name}: {row['problem_id']} aparece dos veces")
            rows[row["problem_id"]] = row
        traces += sorted((folder / "traces").glob("*.jsonl"))
    if any(i != identities[0] for i in identities[1:]):
        raise ValueError(f"{name}: las carpetas vienen de código o configuración distintos")
    if sorted(rows) != IDS:
        raise ValueError(f"{name}: se esperaban exactamente {IDS[0]}–{IDS[-1]}; hay {sorted(rows)}")
    return rows, identities[0], traces


def prepare(sources):
    gold, archived = load_published()
    runs, idents, traces, hashes = {}, {}, {}, {}
    for name, folders in sources.items():
        runs[name], idents[name], traces[name] = load_runs(name, folders)
        hashes[name] = sorted(sha256(f / "outputs.jsonl") for f in folders)
    if {k: v for k, v in idents["thinking_on"].items() if k not in ("config", "analyst_model", "sources_sha256")} != \
       {k: v for k, v in idents["thinking_off"].items() if k not in ("config", "analyst_model", "sources_sha256")}:
        raise ValueError("thinking_on y thinking_off no comparten modelo base, adapter o entradas")
    return gold, archived, runs, idents, traces, hashes


def metadata_for(idents, hashes):
    return {"design": "e4_thinking_first15", "sources_sha256": hashes, "generation_identity": idents,
            "judge": JUDGE_MODEL, "judge_revision": JUDGE_REVISION, "kernel_sha256": KERNEL_SHA256,
            "calibration_sha256": CALIBRATION_SHA256}


def write_scores(path: Path, records: dict[str, dict]):
    rows = [dict(records[i]) for i in sorted(records)]
    for row in rows:
        row["fatal_errors_v2"] = json.dumps(row["fatal_errors_v2"], ensure_ascii=False)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def score(sources, output: Path):
    gold, archived, runs, idents, _, hashes = prepare(sources)
    metadata = metadata_for(idents, hashes)
    identity = canonical_hash(metadata)
    output.mkdir(parents=True, exist_ok=True)
    manifest = output / "evaluation.json"
    if manifest.exists() and json.loads(manifest.read_text(encoding="utf-8"))["identity"] != identity:
        raise ValueError("La carpeta de evaluación pertenece a otras respuestas")
    scored = {name: _checkpoint(output / name / "judgments.jsonl", name, runs[name],
                                {i: gold[i] for i in IDS}, identity) for name in CONFIGS}
    if all(len(scored[n]) == len(IDS) for n in CONFIGS):
        _write_json(manifest, {"identity": identity, "metadata": metadata, "status": "complete"})
        return {"status": "complete", "ya_juzgados": {n: len(scored[n]) for n in CONFIGS}}
    from eval.judge import QwenFOM5Judge, load_qwen3

    judge = load_qwen3()
    if not isinstance(judge, QwenFOM5Judge) or judge.kind != "real" or \
            judge.model_id != JUDGE_MODEL or judge.revision != JUDGE_REVISION:
        raise ValueError("Se exige el juez Qwen3-14B real con su revisión original")
    _write_json(manifest, {"identity": identity, "metadata": metadata, "status": "running"})
    calls = output / "judge_calls.jsonl"
    _calibrate(judge, gold, archived, output / f"calibration-{uuid4().hex}.jsonl", calls, identity)
    for name in CONFIGS:
        folder = output / name
        folder.mkdir(exist_ok=True)
        for identifier in IDS:
            if identifier in scored[name]:
                continue
            generation = runs[name][identifier]
            reply, parsed, scores = _judge(judge, gold[identifier], generation["final_text"], calls,
                                           {"phase": "evaluation", "id": identifier, "variant": name,
                                            "identity": identity})
            record = _base_record(name, identifier, generation, identity)
            record.update(scores)
            record.update(judge_v2_raw=reply.raw, judge_model=judge.model_id,
                          judge_input_tokens=reply.input_tokens, judge_output_tokens=reply.output_tokens,
                          judge_latency_sec=reply.latency_sec, fatal_errors_v2=parsed.get("fatal_errors", []),
                          execution_kind=judge.kind)
            _append(folder / "judgments.jsonl", record)
            scored[name][identifier] = record
            print(f"{name}/{identifier}: {scores['score_fom5_v2']:.3f}", flush=True)
        write_scores(folder / "scored.csv", scored[name])
    _write_json(manifest, {"identity": identity, "metadata": metadata, "status": "complete"})
    return {"status": "complete", "juzgados": {n: len(scored[n]) for n in CONFIGS}}


def analyst_metrics(trace_files: list[Path]) -> dict:
    """Métricas del Analista leídas de las trazas: formato, razonamiento, cortes y tiempo."""
    per_case = {}
    for path in trace_files:
        events = read_jsonl(path)
        case = events[0]["problem_id"]
        answers = [e for e in events if e["actor"] == "analista" and e["event"] == "respuesta"]
        decisions = [e for e in events if e["actor"] == "analista" and e["event"] == "decision"]
        spec = next((d["output"]["artifact"].get("spec") for d in reversed(decisions)
                     if d.get("output", {}).get("artifact", {}).get("action") == "deliver"), None)
        per_case[case] = {
            "llamadas": len(answers),
            "fallos_formato": sum(1 for e in events if e["actor"] == "analista" and e["event"] == "fallo_formato"),
            "entrego_spec": spec is not None,
            "requisitos": len(spec.get("requirements", [])) if spec else 0,
            "tokens_razonamiento": sum((e.get("output") or {}).get("thinking_tokens") or 0 for e in answers),
            "cortes_forzados": sum(1 for e in answers if (e.get("output") or {}).get("forced_stop")),
            "segundos": round(sum(e.get("latency_ms") or 0 for e in answers) / 1000, 1),
        }
    cases = list(per_case.values())
    return {
        "casos": len(cases),
        "con_spec_valido": sum(c["entrego_spec"] for c in cases),
        "fallos_formato_total": sum(c["fallos_formato"] for c in cases),
        "requisitos_mediana": statistics.median([c["requisitos"] for c in cases if c["entrego_spec"]] or [0]),
        "tokens_razonamiento_mediana": statistics.median([c["tokens_razonamiento"] for c in cases] or [0]),
        "cortes_forzados_total": sum(c["cortes_forzados"] for c in cases),
        "segundos_analista_mediana": statistics.median([c["segundos"] for c in cases] or [0]),
        "por_caso": dict(sorted(per_case.items())),
    }


def summarize(sources, output: Path):
    gold, archived, runs, idents, traces, hashes = prepare(sources)
    manifest = json.loads((output / "evaluation.json").read_text(encoding="utf-8"))
    identity = canonical_hash(metadata_for(idents, hashes))
    if manifest.get("status") != "complete" or manifest.get("identity") != identity:
        raise ValueError("Faltan juicios o no corresponden a estas respuestas")
    scores = {}
    for name in CONFIGS:
        records = _checkpoint(output / name / "judgments.jsonl", name, runs[name], {i: gold[i] for i in IDS}, identity)
        scores[name] = {i: float(r["score_fom5_v2"]) for i, r in records.items()}
    baseline = {i: float(archived["baseline"][i]["score_fom5_v2"]) for i in IDS}
    qlora = {i: float(archived["QLoRA"][i]["score_fom5_v2"]) for i in IDS}
    d3_rows = {r["id"]: r for r in read_jsonl(D3_FULL)}
    d3_full = {i: float(r["score_fom5_v2"]) for i, r in d3_rows.items()}
    raw_rows = {"control_prompt_directo_E1": baseline, "qlora_E2": qlora, "tres_agentes_E3_full": d3_full,
                "analista_qwen3_sin_thinking": scores["thinking_off"], "analista_qwen3_con_thinking": scores["thinking_on"]}
    # Regla de corrección (29-11): una respuesta vacía no tiene formulación y vale 0. Con el candidato
    # vacío, el juez evalúa la referencia y le pone nota (4,3 en opt_14 de la E3; 3,85 en opt_06).
    texts = {"control_prompt_directo_E1": {i: archived["baseline"][i]["candidate"] for i in IDS},
             "qlora_E2": {i: archived["QLoRA"][i]["candidate"] for i in IDS},
             "tres_agentes_E3_full": {i: r["candidate"] for i, r in d3_rows.items()},
             "analista_qwen3_sin_thinking": {i: r["final_text"] for i, r in runs["thinking_off"].items()},
             "analista_qwen3_con_thinking": {i: r["final_text"] for i, r in runs["thinking_on"].items()}}
    corrections = {k: {i: raw_rows[k][i] for i in IDS if not texts[k][i].strip()} for k in raw_rows}
    rows = {k: {i: (0.0 if i in corrections[k] else s) for i, s in v.items()} for k, v in raw_rows.items()}
    scores = {"thinking_off": rows["analista_qwen3_sin_thinking"], "thinking_on": rows["analista_qwen3_con_thinking"]}
    summary = {
        "design": "e4_thinking_first15", "n": len(IDS), "ids": IDS, "judge": "FOM-5 v2 / Qwen3-14B",
        "regla_vacios": "respuesta vacía = 0; el juez puntuaba la referencia cuando el candidato venía vacío",
        "vacios_corregidos": {k: v for k, v in corrections.items() if v},
        "medias": {k: sum(v.values()) / len(IDS) for k, v in rows.items()},
        "medias_juez_sin_corregir": {k: sum(v.values()) / len(IDS) for k, v in raw_rows.items()},
        "por_caso": {i: {k: rows[k][i] for k in rows} for i in IDS},
        "comparaciones": {
            "thinking_on_vs_off": paired_difference(scores["thinking_on"], scores["thinking_off"]),
            **{f"{n}_vs_{ref}": paired_difference(scores[n], rows[ref])
               for n in CONFIGS for ref in ("control_prompt_directo_E1", "qlora_E2", "tres_agentes_E3_full")},
        },
        "generacion": {n: {"estados": dict(Counter(r["status"] for r in runs[n].values())),
                           "textos_vacios": sum(not r["final_text"].strip() for r in runs[n].values()),
                           "tokens_total": sum(r["tokens_total"] for r in runs[n].values()),
                           "minutos_total": round(sum(r["latency_ms_total"] for r in runs[n].values()) / 60000, 1)}
                       for n in CONFIGS},
        "analista": {n: analyst_metrics(traces[n]) for n in CONFIGS},
        "identity": identity,
    }
    _write_json(output / "summary.json", summary)
    return {k: summary[k] for k in ("medias", "comparaciones")}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("score", "summarize"):
        command = commands.add_parser(name)
        command.add_argument("--source", action="append", required=True)
        command.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    sources = parse_sources(args.source)
    result = (score if args.command == "score" else summarize)(sources, args.output)
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
