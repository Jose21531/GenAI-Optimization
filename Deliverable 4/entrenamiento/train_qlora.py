"""Repite el entrenamiento QLoRA de la Entrega 2 y registra su curva de pérdida.

El entrenamiento original (cuaderno de Entrega 2, sección 7) no guardó el historial de
pérdida. Este script usa exactamente los mismos datos, configuración y semilla, y además
guarda ``log_history``, el tiempo, la memoria y la GPU. No es un fine-tuning nuevo: los
pesos publicados y usados en todos los resultados siguen siendo el adapter original
(SHA-256 68583e9d…). El adapter de esta repetición solo respalda la curva.

Uso en Colab T4, desde la raíz del repositorio:
  pip install transformers==4.51.3 peft==0.15.2 accelerate==1.6.0 bitsandbytes==0.45.5 datasets==3.5.0 matplotlib
  python "Deliverable 4/entrenamiento/train_qlora.py" --out "Deliverable 4/entrenamiento/repeticion"
Sale: log_history.json, perdida.csv, curva_perdida.png, resumen.json y final_adapter/.
"""

import argparse
import hashlib
import json
import platform
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "Deliverable 2/data/train_1050_user_only.jsonl"
DATA_SHA256 = "30e25bf93d33d7b27e903e13dff708828da701ecec00fe21adcfca19836f3501"
MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
ORIGINAL_ADAPTER_SHA256 = "68583e9dffa6647a5c0b89a74168363264daf246e4337ef1ae0c644243391151"


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=REPO / "Deliverable 4/entrenamiento/repeticion")
    parser.add_argument("--logging-steps", type=int, default=1,
                        help="solo cambia la frecuencia del registro; no altera los pesos")
    args = parser.parse_args()

    import torch
    import transformers
    import peft
    from datasets import Dataset
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import (AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, Trainer,
                              TrainingArguments, set_seed)

    assert torch.cuda.is_available(), "se necesita GPU (T4 en Colab)"
    assert sha256(DATA) == DATA_SHA256, "los datos no coinciden con los publicados en Entrega 2"
    train = [json.loads(line) for line in DATA.read_text(encoding="utf-8").splitlines()]
    assert len(train) == 1050

    # Desde aquí, idéntico a la celda 18 del cuaderno de Entrega 2.
    set_seed(42)
    tok = AutoTokenizer.from_pretrained(MODEL_ID, revision=REVISION)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token

    def tokenize_row(row):
        prefix = tok.apply_chat_template(row["messages"][:1], tokenize=False, add_generation_prompt=True)
        full = tok.apply_chat_template(row["messages"], tokenize=False, add_generation_prompt=False)
        prefix_ids = tok(prefix, add_special_tokens=False)["input_ids"]
        ids = tok(full, add_special_tokens=False)["input_ids"]
        assert ids[:len(prefix_ids)] == prefix_ids and len(ids) <= 1024
        labels = [-100] * len(prefix_ids) + ids[len(prefix_ids):]  # pérdida solo sobre la respuesta
        assert any(value != -100 for value in labels)
        return {"input_ids": ids, "attention_mask": [1] * len(ids), "labels": labels}

    dataset = Dataset.from_list([tokenize_row(row) for row in train])

    def collate(batch):
        width = max(len(row["input_ids"]) for row in batch)
        return {name: torch.tensor([row[name] + [fill] * (width - len(row[name])) for row in batch])
                for name, fill in [("input_ids", tok.pad_token_id), ("attention_mask", 0), ("labels", -100)]}

    quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                               bnb_4bit_compute_dtype=torch.float16)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, revision=REVISION, quantization_config=quant,
                                                 torch_dtype=torch.float16, device_map={"": 0},
                                                 attn_implementation="sdpa")
    model.config.use_cache = False
    model = prepare_model_for_kbit_training(model)
    model.gradient_checkpointing_enable()
    lora = LoraConfig(r=16, lora_alpha=32, lora_dropout=.05, bias="none", task_type="CAUSAL_LM",
                      target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
    model = get_peft_model(model, lora)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    training_args = TrainingArguments(
        output_dir=str(out / "checkpoints"), num_train_epochs=1, per_device_train_batch_size=1,
        gradient_accumulation_steps=8, learning_rate=2e-4, warmup_ratio=.05, lr_scheduler_type="cosine",
        fp16=True, bf16=False, optim="paged_adamw_8bit", logging_steps=args.logging_steps,
        save_strategy="steps", save_steps=25, save_total_limit=3, report_to="none",
        remove_unused_columns=False, seed=42, data_seed=42, dataloader_num_workers=0, label_names=["labels"])
    trainer = Trainer(model=model, args=training_args, train_dataset=dataset, data_collator=collate)

    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    result = trainer.train()
    seconds = time.perf_counter() - started
    trainer.model.save_pretrained(out / "final_adapter")
    tok.save_pretrained(out / "final_adapter")

    history = trainer.state.log_history
    (out / "log_history.json").write_text(json.dumps(history, indent=1), encoding="utf-8")
    losses = [h for h in history if "loss" in h]
    with (out / "perdida.csv").open("w", encoding="utf-8") as stream:
        stream.write("step,epoch,loss,learning_rate,grad_norm\n")
        for h in losses:
            stream.write(f"{h['step']},{h.get('epoch')},{h['loss']},{h.get('learning_rate')},{h.get('grad_norm')}\n")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(5, 2.6), dpi=200)
    ax.plot([h["step"] for h in losses], [h["loss"] for h in losses], color="#2C6AA0", lw=1.2)
    ax.set_xlabel("paso de optimización")
    ax.set_ylabel("pérdida (entrenamiento)")
    ax.grid(alpha=.3)
    ax2 = ax.twinx()
    ax2.plot([h["step"] for h in losses], [h.get("learning_rate", 0) for h in losses], color="#E08A2C", lw=.8, ls="--")
    ax2.set_ylabel("tasa de aprendizaje", color="#E08A2C")
    fig.tight_layout()
    fig.savefig(out / "curva_perdida.png")

    weights = out / "final_adapter/adapter_model.safetensors"
    summary = {
        "nota": "repetición con la configuración, datos y semilla de Entrega 2 para registrar la curva; "
                "los resultados usan el adapter original",
        "adapter_original_sha256": ORIGINAL_ADAPTER_SHA256,
        "adapter_repeticion_sha256": sha256(weights),
        "datos_sha256": DATA_SHA256, "ejemplos": len(train), "pasos": trainer.state.global_step,
        "train_loss_media": result.training_loss, "segundos": round(seconds, 1),
        "memoria_pico_gib": round(torch.cuda.max_memory_reserved() / 2**30, 2),
        "gpu": torch.cuda.get_device_name(0), "python": platform.python_version(),
        "torch": torch.__version__, "transformers": transformers.__version__, "peft": peft.__version__,
    }
    (out / "resumen.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
