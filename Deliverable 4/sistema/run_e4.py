"""Corridas de la Entrega 4: sistema de tres agentes con el Analista en Qwen3-1.7B.

Formulador (con adapter QLoRA) y Verificador siguen en Qwen2.5-1.5B; el Analista
corre en Qwen3-1.7B con el modo thinking encendido u apagado según la configuración.
Cada caso terminado se escribe de inmediato (salida + traza), así que una sesión
cortada continúa desde el siguiente ID al repetir el mismo comando.

Desde la raíz del repositorio:
  python "Deliverable 4/sistema/run_e4.py" --mode development --config thinking_on
  python "Deliverable 4/sistema/run_e4.py" --mode official --config thinking_off --out /content/drive/MyDrive/E4
En una GPU de 4 GB (solo pruebas): agregar --precision nf4.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from uuid import uuid4

import yaml

from orchestrator import Orchestrator, OrchestratorConfig
from schemas import RunResult

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
ADAPTER_ZIP = REPO / "Deliverable 2/adapter_qlora_qwen25_final.zip"
CONFIGS = {"thinking_on": ROOT / "config/e4_thinking_on.yaml",
           "thinking_off": ROOT / "config/e4_thinking_off.yaml"}
INPUTS = {"development": ROOT / "dev_cases/inputs.jsonl",
          "official": ROOT / "data/benchmark_30_generation_only.jsonl",
          "diagnostic": ROOT / "data/diagnostic_oftalmo_input.jsonl"}
OFFICIAL_IDS = [f"opt_{i:02}" for i in range(1, 16)]  # los mismos 15 casos de la Entrega 3


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def text_sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load_cases(mode: str, only: list[str] | None = None) -> dict[str, dict]:
    """Solo id, title y problem; nunca abre el gold."""
    rows = {row["id"]: row for row in read_jsonl(INPUTS[mode])}
    if any(set(row) != {"id", "title", "problem"} for row in rows.values()):
        raise ValueError(f"{mode}: campos de entrada inesperados")
    ids = OFFICIAL_IDS if mode == "official" else sorted(rows)
    if only:
        unknown = set(only) - set(ids)
        if unknown:
            raise ValueError(f"IDs fuera del modo {mode}: {sorted(unknown)}")
        ids = [i for i in ids if i in only]
    return {i: rows[i] for i in ids}


def load_config(name: str) -> tuple[dict, OrchestratorConfig]:
    raw = yaml.safe_load(CONFIGS[name].read_text(encoding="utf-8"))
    analyst = raw.get("analyst_model") or {}
    if analyst.get("id") != "Qwen/Qwen3-1.7B" or "thinking" not in analyst:
        raise ValueError("La configuración debe declarar analyst_model con Qwen3-1.7B y thinking")
    return raw, OrchestratorConfig.from_mapping(raw)


def identity(mode: str, config_name: str, raw: dict, cases: dict, precision: str) -> dict:
    """Huellas del código, configuración, prompts y entradas que producen la corrida."""
    files = [CONFIGS[config_name], ROOT / "schemas.py", ROOT / "model.py", ROOT / "orchestrator.py",
             ROOT / "run_e4.py", *sorted((ROOT / "agents").glob("*.py")), *sorted((ROOT / "tools").glob("*.py"))]
    files += [ROOT / p for p in raw.get("prompts", {}).values()]
    try:
        commit = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True,
                                         stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        commit = None
    return {
        "deliverable": 4, "mode": mode, "config": config_name, "analyst_precision": precision,
        "analyst_model": raw["analyst_model"], "base_model": raw["model"],
        "sources_sha256": {str(p.relative_to(ROOT)): text_sha256(p) for p in files},
        "inputs_sha256": hashlib.sha256(json.dumps(list(cases.values()), sort_keys=True,
                                                   ensure_ascii=False).encode()).hexdigest(),
        "adapter_zip_sha256": hashlib.sha256(ADAPTER_ZIP.read_bytes()).hexdigest(),
        "git_commit": commit,
    }


def prepare_dir(out: Path, ident: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    path = out / "generation.json"
    comparable = {k: v for k, v in ident.items() if k != "git_commit"}
    if path.exists():
        saved = json.loads(path.read_text(encoding="utf-8"))
        if {k: v for k, v in saved.items() if k != "git_commit"} != comparable:
            raise ValueError(f"{out} pertenece a otra configuración o código; usa otra carpeta")
        return
    path.write_text(json.dumps(ident, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def completed_ids(outputs: Path, cases: dict) -> set[str]:
    if not outputs.exists():
        return set()
    done = set()
    for row in read_jsonl(outputs):
        result = RunResult.model_validate(row)
        if result.problem_id not in cases or result.problem_id in done:
            raise ValueError(f"Checkpoint incompatible o duplicado: {outputs}")
        done.add(result.problem_id)
    return done


def run_cases(llm, config: OrchestratorConfig, cases: dict, out: Path, tag: str) -> list[RunResult]:
    """Reanuda por ID; escribe cada resultado apenas termina su traza."""
    outputs, traces = out / "outputs.jsonl", out / "traces"
    traces.mkdir(parents=True, exist_ok=True)
    done = completed_ids(outputs, cases)
    runner = Orchestrator(llm, config)
    for case_id, case in cases.items():
        if case_id in done:
            print(f"{case_id}: ya estaba", flush=True)
            continue
        run_id = f"{tag}-{case_id}-{uuid4().hex[:8]}"
        print(f"{case_id}: ejecutando", flush=True)
        result = runner.run(case, variant="full", run_id=run_id, trace_path=traces / f"{run_id}.jsonl")
        with outputs.open("a", encoding="utf-8") as stream:
            stream.write(result.model_dump_json() + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        print(f"{case_id}: {result.status}; {result.tokens_total} tokens; "
              f"{result.latency_ms_total / 1000:.0f} s", flush=True)
    rows = [RunResult.model_validate(r) for r in read_jsonl(outputs)]
    summary = {"casos": len(rows), "esperados": len(cases), "estados": dict(Counter(r.status for r in rows)),
               "textos_vacios": sum(not r.final_text.strip() for r in rows),
               "tokens_total": sum(r.tokens_total for r in rows),
               "minutos_total": round(sum(r.latency_ms_total for r in rows) / 60000, 1)}
    (out / "resumen.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False), flush=True)
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mode", choices=tuple(INPUTS), required=True)
    parser.add_argument("--config", choices=tuple(CONFIGS), required=True)
    parser.add_argument("--out", type=Path, default=None,
                        help="carpeta de salida (por defecto Deliverable 4/results/<modo>/<config>)")
    parser.add_argument("--cases", default="", help="IDs separados por coma; por defecto todos los del modo")
    parser.add_argument("--precision", choices=("fp16", "nf4"), default=None,
                        help="precisión de Qwen3; nf4 solo para GPUs de 4 GB")
    parser.add_argument("--adapter-source", choices=("hf", "zip"), default="hf",
                        help="hf: pesos publicados en Hugging Face (por defecto); zip: copia de Entrega 2")
    args = parser.parse_args(argv)

    import torch

    if not torch.cuda.is_available():
        parser.error("Se necesita GPU (T4 en Colab)")
    raw, config = load_config(args.config)
    precision = args.precision or raw["analyst_model"].get("precision", "fp16")
    if precision == "nf4" and args.mode == "official":
        parser.error("Las corridas oficiales usan fp16 en T4")
    cases = load_cases(args.mode, [c for c in args.cases.split(",") if c] or None)
    out = args.out or REPO / "Deliverable 4/results" / args.mode / args.config
    ident = identity(args.mode, args.config, raw, cases, precision)
    if ident["adapter_zip_sha256"] != raw["model"]["adapter_sha256"]:
        parser.error("El adapter no coincide con el SHA-256 de la configuración")
    prepare_dir(out, ident)
    print(f"GPU: {torch.cuda.get_device_name(0)} · {len(cases)} casos · salida: {out}", flush=True)

    from model import RoleRouter, download_adapter_hf, extract_adapter, load_qwen, load_qwen3

    with tempfile.TemporaryDirectory(prefix="e4-adapter-") as temporary:
        if args.adapter_source == "hf":
            hf = raw["adapter_hf"]
            adapter_dir = download_adapter_hf(hf["repo"], hf["revision"], hf["sha256"], Path(temporary) / "adapter")
        else:
            adapter_dir = extract_adapter(ADAPTER_ZIP, Path(temporary) / "adapter")
        print(f"Adapter desde {args.adapter_source}: {adapter_dir}", flush=True)
        base = load_qwen(adapter_dir)
        analyst = load_qwen3(thinking=bool(raw["analyst_model"]["thinking"]),
                             think_budget=int(raw["analyst_model"].get("think_budget", 4096)),
                             precision=precision,
                             max_new_tokens=int(raw["generation"]["max_new_tokens"]["analista"]))
        run_cases(RoleRouter(base, analyst), config, cases, out, f"{args.mode}-{args.config}")


if __name__ == "__main__":
    main()
