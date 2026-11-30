"""Demostración para el video: Formulador base frente a afinado sobre la misma entrada.

Corre el caso oftalmológico (diagnóstico, fuera de las medias) dos veces con el sistema
completo y el Analista Qwen3 con thinking:
  base     -> Formulador sin adapter (Qwen2.5-1.5B tal cual)
  afinado  -> Formulador con el adapter QLoRA publicado en Hugging Face
Todo lo demás es idéntico (prompts, presupuestos, Verificador, semilla del Analista).
Los modelos se cargan una sola vez. Cada corrida deja outputs.jsonl y su traza.

  python "Deliverable 4/sistema/demo_video.py" --out /content/drive/MyDrive/Entrega4_demo
"""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

import run_e4

RUNS = {"base": False, "afinado": True}


def config_for(config, adapter_on: bool):
    """Misma configuración; solo cambia el adapter del Formulador."""
    adapters = config.adapters.model_copy(update={"formulador_candidate": adapter_on})
    return config.model_copy(update={"adapters": adapters})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=run_e4.REPO / "Deliverable 4/results/demo")
    parser.add_argument("--config", choices=tuple(run_e4.CONFIGS), default="thinking_on")
    parser.add_argument("--precision", choices=("fp16", "nf4"), default=None)
    parser.add_argument("--adapter-source", choices=("hf", "zip"), default="hf")
    parser.add_argument("--base-precision", choices=("fp16", "nf4"), default="fp16",
                        help="nf4 para correr la demo en una GPU de 4 GB (junto con --precision nf4)")
    parser.add_argument("--runs", default="base,afinado",
                        help="corridas y su orden, separadas por coma (por ejemplo afinado,base)")
    args = parser.parse_args(argv)
    runs = [r.strip() for r in args.runs.split(",") if r.strip()]
    if not runs or any(r not in RUNS for r in runs):
        parser.error("--runs acepta solo base y afinado")

    import torch

    if not torch.cuda.is_available():
        parser.error("Se necesita GPU (T4 en Colab)")
    raw, config = run_e4.load_config(args.config)
    precision = args.precision or raw["analyst_model"].get("precision", "fp16")
    cases = run_e4.load_cases("diagnostic")
    for name in runs:
        adapter_on = RUNS[name]
        ident = run_e4.identity("diagnostic", args.config, raw, cases, precision)
        ident["formulador_adapter"] = adapter_on
        ident["base_precision"] = args.base_precision
        run_e4.prepare_dir(args.out / name, ident)

    from model import RoleRouter, download_adapter_hf, extract_adapter, load_qwen, load_qwen3

    with tempfile.TemporaryDirectory(prefix="e4-demo-") as temporary:
        if args.adapter_source == "hf":
            hf = raw["adapter_hf"]
            adapter_dir = download_adapter_hf(hf["repo"], hf["revision"], hf["sha256"], Path(temporary) / "adapter")
        else:
            adapter_dir = extract_adapter(run_e4.ADAPTER_ZIP, Path(temporary) / "adapter")
        base = load_qwen(adapter_dir, precision=args.base_precision)
        analyst = load_qwen3(thinking=bool(raw["analyst_model"]["thinking"]),
                             think_budget=int(raw["analyst_model"].get("think_budget", 4096)),
                             precision=precision,
                             max_new_tokens=int(raw["generation"]["max_new_tokens"]["analista"]))
        router = RoleRouter(base, analyst)
        for name in runs:
            adapter_on = RUNS[name]
            print(f"\n=== Formulador {name} (adapter {'encendido' if adapter_on else 'apagado'}) ===", flush=True)
            run_e4.run_cases(router, config_for(config, adapter_on), cases, args.out / name, f"demo-{name}")


if __name__ == "__main__":
    main()
