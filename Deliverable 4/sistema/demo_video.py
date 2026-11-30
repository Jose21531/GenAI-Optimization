"""Demostración para el video: Formulador base frente a afinado sobre la misma entrada.

Corre el caso oftalmológico (diagnóstico, fuera de las medias) con el sistema completo:
  base     -> Formulador sin adapter (Qwen2.5-1.5B tal cual)
  afinado  -> Formulador con el adapter QLoRA publicado en Hugging Face
Todo lo demás es idéntico (prompts, presupuestos, Verificador, Analista). Cada pasada deja
outputs.jsonl y su traza.

Desde la terminal (carga los modelos y hace las pasadas pedidas):
  python "Deliverable 4/sistema/demo_video.py" --out /content/demo --runs afinado,base

Desde el cuaderno, para cargar antes de grabar y correr cada pasada por separado:
  demo = cargar("thinking_on")
  pasada(demo, "afinado", out)
"""

from __future__ import annotations

import argparse
import tempfile
from dataclasses import dataclass
from pathlib import Path

import run_e4

RUNS = {"base": False, "afinado": True}


def config_for(config, adapter_on: bool):
    """Misma configuración; solo cambia el adapter del Formulador."""
    adapters = config.adapters.model_copy(update={"formulador_candidate": adapter_on})
    return config.model_copy(update={"adapters": adapters})


@dataclass
class Demo:
    router: object
    config: object
    cases: dict
    raw: dict
    config_name: str
    precision: str
    base_precision: str


def cargar(config_name: str = "thinking_on", *, precision: str | None = None, base_precision: str = "fp16",
           adapter_source: str = "hf") -> Demo:
    """Descarga el adapter (verifica su SHA-256) y carga Qwen2.5 y Qwen3 una sola vez."""
    import torch

    if not torch.cuda.is_available():
        raise RuntimeError("Se necesita GPU (T4 en Colab)")
    raw, config = run_e4.load_config(config_name)
    precision = precision or raw["analyst_model"].get("precision", "fp16")
    from model import RoleRouter, download_adapter_hf, extract_adapter, load_qwen, load_qwen3

    folder = Path(tempfile.mkdtemp(prefix="e4-demo-")) / "adapter"
    if adapter_source == "hf":
        hf = raw["adapter_hf"]
        adapter_dir = download_adapter_hf(hf["repo"], hf["revision"], hf["sha256"], folder)
    else:
        adapter_dir = extract_adapter(run_e4.ADAPTER_ZIP, folder)
    base = load_qwen(adapter_dir, precision=base_precision)
    analyst = load_qwen3(thinking=bool(raw["analyst_model"]["thinking"]),
                         think_budget=int(raw["analyst_model"].get("think_budget", 4096)),
                         precision=precision,
                         max_new_tokens=int(raw["generation"]["max_new_tokens"]["analista"]))
    print(f"Modelos cargados · Analista {'con' if raw['analyst_model']['thinking'] else 'sin'} thinking", flush=True)
    return Demo(RoleRouter(base, analyst), config, run_e4.load_cases("diagnostic"), raw,
                config_name, precision, base_precision)


def pasada(demo: Demo, name: str, out: Path):
    """Una pasada del caso por el sistema completo con el Formulador `name` (base o afinado)."""
    if name not in RUNS:
        raise ValueError("name debe ser base o afinado")
    adapter_on = RUNS[name]
    ident = run_e4.identity("diagnostic", demo.config_name, demo.raw, demo.cases, demo.precision)
    ident["formulador_adapter"] = adapter_on
    ident["base_precision"] = demo.base_precision
    folder = Path(out) / name
    run_e4.prepare_dir(folder, ident)
    print(f"=== Formulador {name} (adapter {'encendido' if adapter_on else 'apagado'}) ===", flush=True)
    return run_e4.run_cases(demo.router, config_for(demo.config, adapter_on), demo.cases, folder, f"demo-{name}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=run_e4.REPO / "Deliverable 4/results/demo")
    parser.add_argument("--config", choices=tuple(run_e4.CONFIGS), default="thinking_on")
    parser.add_argument("--precision", choices=("fp16", "nf4"), default=None)
    parser.add_argument("--adapter-source", choices=("hf", "zip"), default="hf")
    parser.add_argument("--base-precision", choices=("fp16", "nf4"), default="fp16",
                        help="nf4 para correr la demo en una GPU de 4 GB (junto con --precision nf4)")
    parser.add_argument("--runs", default="base,afinado",
                        help="pasadas y su orden, separadas por coma (por ejemplo afinado,base)")
    args = parser.parse_args(argv)
    runs = [r.strip() for r in args.runs.split(",") if r.strip()]
    if not runs or any(r not in RUNS for r in runs):
        parser.error("--runs acepta solo base y afinado")
    try:
        demo = cargar(args.config, precision=args.precision, base_precision=args.base_precision,
                      adapter_source=args.adapter_source)
    except RuntimeError as error:
        parser.error(str(error))
    for name in runs:
        pasada(demo, name, args.out)


if __name__ == "__main__":
    main()
