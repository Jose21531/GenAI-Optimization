"""Qwen2.5-1.5B-Instruct con el adapter QLoRA de la Entrega 2.

Reproduce la inferencia de la Entrega 2 (celdas 8 y 12 del notebook): plantilla
de chat con un único mensaje user, fp16 en GPU, ``do_sample=False`` con la
``generation_config`` publicada del modelo y el adapter apagado mediante
``disable_adapter()``. Los agentes solo ven ``generate(prompt, adapter_on)``.

torch, transformers y peft se importan al cargar el modelo, de modo que los
tests con MockLLM no los necesitan.
"""

from __future__ import annotations

import hashlib
import time
import zipfile
from contextlib import nullcontext
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
ADAPTER_SHA256 = "68583e9dffa6647a5c0b89a74168363264daf246e4337ef1ae0c644243391151"
ADAPTER_FILES = {"adapter_config.json", "adapter_model.safetensors"}
DEFAULT_MAX_NEW_TOKENS = 1200


@dataclass
class GenerationStats:
    """Datos de la última llamada, para TraceEvent."""

    tokens_in: int
    tokens_out: int
    latency_ms: float
    reached_limit: bool


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def extract_adapter(zip_path: Path, dest: Path, expected_sha256: str = ADAPTER_SHA256) -> Path:
    """Verifica el zip publicado en la Entrega 2 y lo extrae en ``dest``."""
    actual = sha256_file(zip_path)
    if actual != expected_sha256:
        raise ValueError(f"SHA-256 del adapter no coincide: {actual}")
    with zipfile.ZipFile(zip_path) as archive:
        if set(archive.namelist()) != ADAPTER_FILES:
            raise ValueError(f"contenido inesperado en el zip: {archive.namelist()}")
        dest = Path(dest)
        dest.mkdir(parents=True, exist_ok=True)
        archive.extractall(dest)
    return dest


class QwenLLM:
    """Implementa el protocolo LLM de los agentes sobre un modelo ya cargado."""

    def __init__(self, model: Any, tokenizer: Any, *, has_adapter: bool,
                 max_new_tokens: int = DEFAULT_MAX_NEW_TOKENS):
        self.model = model
        self.tokenizer = tokenizer
        self.has_adapter = has_adapter
        self.max_new_tokens = max_new_tokens
        self.last_stats: Optional[GenerationStats] = None

    def generate(self, prompt: str, adapter_on: bool, max_new_tokens: Optional[int] = None) -> str:
        if adapter_on and not self.has_adapter:
            raise ValueError("adapter_on=True, pero el modelo se cargó sin adapter")
        import torch

        limit = max_new_tokens or self.max_new_tokens
        text = self.tokenizer.apply_chat_template(
            [{"role": "user", "content": prompt}], tokenize=False, add_generation_prompt=True)
        inputs = self.tokenizer(text, return_tensors="pt", add_special_tokens=False).to(self.model.device)
        adapter = nullcontext() if adapter_on or not self.has_adapter else self.model.disable_adapter()
        cuda = torch.cuda.is_available()
        if cuda:
            torch.cuda.synchronize()
        started = time.perf_counter()
        with adapter, torch.inference_mode():
            output = self.model.generate(**inputs, max_new_tokens=limit, do_sample=False,
                                         pad_token_id=self.tokenizer.eos_token_id)
        if cuda:
            torch.cuda.synchronize()
        new = output[0, inputs["input_ids"].shape[1]:]
        self.last_stats = GenerationStats(
            tokens_in=int(inputs["input_ids"].shape[1]), tokens_out=int(new.numel()),
            latency_ms=round((time.perf_counter() - started) * 1000, 1),
            reached_limit=bool(new.numel() >= limit),
        )
        return self.tokenizer.decode(new, skip_special_tokens=True).strip()


def load_qwen(adapter_dir: Optional[Path] = None, *, device_map: Any = None, dtype: Any = None,
              max_new_tokens: int = DEFAULT_MAX_NEW_TOKENS, precision: str = "fp16") -> QwenLLM:
    """Carga el modelo base y, si se indica, el adapter extraído con extract_adapter.

    precision="nf4" solo para la demostración en una GPU de 4 GB (Entrega 4); las corridas
    oficiales usan fp16.
    """
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, set_seed

    set_seed(42)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, revision=REVISION)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    extra = {}
    if precision == "nf4":
        extra["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.float16)
    elif precision != "fp16":
        raise ValueError("precision debe ser fp16 o nf4")
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID, revision=REVISION, torch_dtype=dtype or torch.float16,
        device_map=device_map or {"": 0}, **extra)
    if adapter_dir is not None:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter_dir, is_trainable=False)
    model.eval()
    return QwenLLM(model, tokenizer, has_adapter=adapter_dir is not None,
                   max_new_tokens=max_new_tokens)


# ---------------------------------------------------------------- Entrega 4
# El Analista corre en Qwen3-1.7B con el modo thinking encendido o apagado; el
# Formulador y el Verificador siguen en Qwen2.5-1.5B (con y sin adapter). Ver
# Deliverable 4/docs/bitacora.md, 28-11 y 29-11.

QWEN3_ID = "Qwen/Qwen3-1.7B"
QWEN3_REVISION = "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e"
THINK_END = 151668  # </think> en el tokenizer de Qwen3 (ficha del modelo)
ENDOFTEXT = 151643  # segundo eos de generation_config.json, junto a <|im_end|>
FORCE_ANSWER = ("\n\nConsidering the limited time by the user, I have to give the solution "
                "based on the thinking directly now.\n</think>\n\n")  # reporte técnico de Qwen3
# Parámetros recomendados por la ficha de Qwen3 para cada modo.
DECODING = {True: {"do_sample": True, "temperature": 0.6, "top_p": 0.95, "top_k": 20},
            False: {"do_sample": True, "temperature": 0.7, "top_p": 0.8, "top_k": 20}}


class Qwen3Analyst:
    """Protocolo LLM sobre Qwen3: devuelve la respuesta sin el bloque de razonamiento.

    Con thinking, genera en dos fases: razona hasta </think> o hasta ``think_budget``
    tokens (si se agota, cierra con FORCE_ANSWER) y luego responde con hasta
    ``max_new_tokens``. ``last_stats`` incluye el razonamiento para la traza.
    """

    def __init__(self, model: Any, tokenizer: Any, *, thinking: bool, think_budget: int = 4096,
                 max_new_tokens: int = 1800, seed: int = 42):
        self.model, self.tokenizer = model, tokenizer
        self.thinking, self.think_budget = thinking, think_budget
        self.max_new_tokens, self.seed = max_new_tokens, seed
        self.last_stats: Optional[dict] = None

    def _run(self, ids, limit, stops):
        import torch

        input_ids = torch.tensor([ids], device=self.model.device)
        with torch.inference_mode():
            out = self.model.generate(input_ids=input_ids, attention_mask=torch.ones_like(input_ids),
                                      max_new_tokens=limit, eos_token_id=stops,
                                      pad_token_id=self.tokenizer.eos_token_id, **DECODING[self.thinking])
        return out[0, len(ids):].tolist()

    def generate(self, prompt: str, adapter_on: bool, max_new_tokens: Optional[int] = None) -> str:
        if adapter_on:
            raise ValueError("el Analista en Qwen3 no tiene adapter")
        import torch
        from transformers import set_seed

        text = self.tokenizer.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                                  add_generation_prompt=True, enable_thinking=self.thinking)
        prompt_ids = self.tokenizer(text, add_special_tokens=False)["input_ids"]
        stops = [self.tokenizer.convert_tokens_to_ids("<|im_end|>"), ENDOFTEXT]
        limit = max_new_tokens or self.max_new_tokens
        set_seed(self.seed)
        cuda = torch.cuda.is_available()
        if cuda:
            torch.cuda.synchronize()
        started = time.perf_counter()
        think_ids, forced = [], False
        if self.thinking:
            think_ids = self._run(prompt_ids, self.think_budget, stops + [THINK_END])
            if THINK_END not in think_ids:
                forced = True
                think_ids = [t for t in think_ids if t not in stops]
                think_ids += self.tokenizer(FORCE_ANSWER, add_special_tokens=False)["input_ids"]
        answer_ids = self._run(prompt_ids + think_ids, limit, stops)
        if cuda:
            torch.cuda.synchronize()
        clean = lambda s: s.replace("<think>", "").replace("</think>", "").strip()
        self.last_stats = {
            "tokens_in": len(prompt_ids), "tokens_out": len(think_ids) + len(answer_ids),
            "latency_ms": round((time.perf_counter() - started) * 1000, 1),
            "reached_limit": len(answer_ids) >= limit,
            "model": f"{QWEN3_ID}@{QWEN3_REVISION[:7]} thinking={'on' if self.thinking else 'off'}",
            "thinking": clean(self.tokenizer.decode(think_ids, skip_special_tokens=True)) if self.thinking else None,
            "thinking_tokens": len(think_ids), "answer_tokens": len(answer_ids), "forced_stop": forced,
        }
        return clean(self.tokenizer.decode(answer_ids, skip_special_tokens=True))


def load_qwen3(*, thinking: bool, think_budget: int = 4096, precision: str = "fp16",
               max_new_tokens: int = 1800) -> Qwen3Analyst:
    """Carga Qwen3-1.7B fijado por revisión; nf4 solo para GPUs de 4 GB."""
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    tokenizer = AutoTokenizer.from_pretrained(QWEN3_ID, revision=QWEN3_REVISION)
    extra = {}
    if precision == "nf4":
        extra["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.float16)
    elif precision != "fp16":
        raise ValueError("precision debe ser fp16 o nf4")
    model = AutoModelForCausalLM.from_pretrained(QWEN3_ID, revision=QWEN3_REVISION, torch_dtype=torch.float16,
                                                 device_map={"": 0}, **extra)
    model.eval()
    return Qwen3Analyst(model, tokenizer, thinking=thinking, think_budget=think_budget,
                        max_new_tokens=max_new_tokens)


class RoleRouter:
    """Envía cada llamada al modelo de su etapa: 'analista' a Qwen3; el resto a Qwen2.5.

    El orquestador entrega ``stage`` en cada llamada. ``last_stats`` siempre es el del
    modelo que respondió la última llamada, con el nombre de ese modelo.
    """

    def __init__(self, base: Any, analyst: Any, analyst_stages: tuple[str, ...] = ("analista",)):
        self.base, self.analyst, self.analyst_stages = base, analyst, analyst_stages
        self.last_stats: Optional[dict] = None

    def generate(self, prompt: str, adapter_on: bool, max_new_tokens: Optional[int] = None,
                 stage: Optional[str] = None) -> str:
        if stage is None:
            raise ValueError("RoleRouter necesita la etapa de cada llamada")
        target = self.analyst if stage in self.analyst_stages else self.base
        raw = target.generate(prompt, adapter_on, max_new_tokens=max_new_tokens)
        stats = target.last_stats
        stats = dict(stats) if isinstance(stats, dict) else dict(vars(stats)) if stats is not None else {}
        stats.setdefault("model", f"{MODEL_ID}@{REVISION[:7]}" + (" + QLoRA" if adapter_on else ""))
        self.last_stats = stats
        return raw


def download_adapter_hf(repo: str, revision: str, sha256: dict[str, str], dest: Path) -> Path:
    """Descarga el adapter publicado en Hugging Face y verifica cada archivo por SHA-256."""
    from huggingface_hub import hf_hub_download

    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    if set(sha256) != ADAPTER_FILES:
        raise ValueError(f"se esperaban los archivos {sorted(ADAPTER_FILES)}")
    for name, expected in sha256.items():
        path = Path(hf_hub_download(repo, name, revision=revision, local_dir=dest))
        actual = sha256_file(path)
        if actual != expected:
            raise ValueError(f"SHA-256 de {name} en Hugging Face no coincide: {actual}")
    return dest
