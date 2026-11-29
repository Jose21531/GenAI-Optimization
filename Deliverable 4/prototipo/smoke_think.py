"""Prueba del Analista con Qwen3-1.7B, modo thinking encendido y apagado (Entrega 4, tarea T3).

No es una corrida oficial: solo el Analista de la Entrega 3 (prompt congelado analista_v6),
sin Formulador ni Verificador, sobre dev_cases. Sirve para ver si el modo thinking entrega
un ProblemSpec válido, cuántos tokens piensa, si se corta por presupuesto y cuánto tarda.
No usa los casos oficiales ni el gold.

Uso, desde la raíz del repositorio:
  Colab T4:     python "Deliverable 4/prototipo/smoke_think.py" salida --precision fp16
  RTX 3050 4GB: python "Deliverable 4/prototipo/smoke_think.py" salida --precision nf4
Opciones: --cases dev01,dev03,dev07  --modes on,off  --think-budget 2048  --answer-limit 1800
"""

import argparse
import json
import sys
import time
import traceback
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
D3 = REPO / "Deliverable 3"
sys.path.insert(0, str(D3))

from agents.analista import AgentFormatError, analizar, load_prompt, render  # noqa: E402
from tools.extract_data_spans import extract_data_spans  # noqa: E402

MODEL_ID = "Qwen/Qwen3-1.7B"
REVISION = "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e"
THINK_END = 151668  # id de </think> en el tokenizer de Qwen3 (ficha del modelo)
ENDOFTEXT = 151643  # segundo eos de generation_config.json, junto a <|im_end|>


FORCE_ANSWER = ("\n\nConsidering the limited time by the user, I have to give the solution "
                "based on the thinking directly now.\n</think>\n\n")  # frase del reporte técnico de Qwen3


class Qwen3Analyst:
    """Protocolo LLM de los agentes: generate(prompt, adapter_on) -> texto sin el bloque de thinking.

    Thinking en dos fases: (1) piensa hasta </think> o hasta ``think_budget`` tokens; si se
    agota, se cierra el razonamiento con FORCE_ANSWER; (2) responde con hasta ``answer_limit``.
    """

    def __init__(self, model, tokenizer, thinking: bool, think_budget: int, answer_limit: int):
        self.model, self.tok = model, tokenizer
        self.thinking, self.think_budget, self.answer_limit = thinking, think_budget, answer_limit
        self.last = None
        self.last_thinking = ""

    def _run(self, ids, limit, eos, decoding):
        import torch

        input_ids = torch.tensor([ids], device=self.model.device)
        with torch.inference_mode():
            out = self.model.generate(input_ids=input_ids, attention_mask=torch.ones_like(input_ids),
                                      max_new_tokens=limit, eos_token_id=eos,
                                      pad_token_id=self.tok.eos_token_id, **decoding)
        return out[0, len(ids):].tolist()

    def generate(self, prompt: str, adapter_on: bool, max_new_tokens=None) -> str:
        import torch
        from transformers import set_seed

        text = self.tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                            add_generation_prompt=True, enable_thinking=self.thinking)
        prompt_ids = self.tok(text, add_special_tokens=False)["input_ids"]
        stops = [self.tok.convert_tokens_to_ids("<|im_end|>"), ENDOFTEXT]  # eos de generation_config
        # Parámetros recomendados por Qwen para cada modo; semilla fija en cada llamada.
        decoding = (dict(do_sample=True, temperature=0.6, top_p=0.95, top_k=20) if self.thinking
                    else dict(do_sample=True, temperature=0.7, top_p=0.8, top_k=20))
        set_seed(42)
        torch.cuda.synchronize()
        started = time.perf_counter()
        think_ids, forced = [], False
        if self.thinking:
            think_ids = self._run(prompt_ids, self.think_budget, stops + [THINK_END], decoding)
            if THINK_END not in think_ids:
                forced = True
                think_ids = [t for t in think_ids if t not in stops]
                think_ids = think_ids + self.tok(FORCE_ANSWER, add_special_tokens=False)["input_ids"]
        answer_ids = self._run(prompt_ids + think_ids, self.answer_limit, stops, decoding)
        torch.cuda.synchronize()
        clean = lambda s: s.replace("<think>", "").replace("</think>", "").strip()
        self.last_thinking = clean(self.tok.decode(think_ids, skip_special_tokens=True))
        content = clean(self.tok.decode(answer_ids, skip_special_tokens=True))
        self.last = {"tokens_in": len(prompt_ids), "thinking_tokens": len(think_ids),
                     "answer_tokens": len(answer_ids), "forced_stop": forced,
                     "latency_s": round(time.perf_counter() - started, 1),
                     "reached_limit": len(answer_ids) >= self.answer_limit}
        return content


def load(precision: str):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    tok = AutoTokenizer.from_pretrained(MODEL_ID, revision=REVISION)
    extra = {}
    if precision == "nf4":  # como el juez Qwen3-14B; necesario en GPUs de 4 GB
        extra["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.float16)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, revision=REVISION, torch_dtype=torch.float16,
                                                 device_map={"": 0}, **extra)
    model.eval()
    return model, tok


class WithFeedback:
    """Como el orquestador: agrega el mensaje format_retry al prompt del reintento."""

    def __init__(self, inner, feedback):
        self.inner, self.feedback = inner, feedback

    def generate(self, prompt, adapter_on):
        return self.inner.generate(prompt + "\n\n" + self.feedback, adapter_on)


def summarize_spec(spec):
    data = spec.model_dump(mode="json", exclude_none=True)
    return {k: (len(v) if isinstance(v, list) else bool(v)) for k, v in data.items() if k != "case_id"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out")
    parser.add_argument("--cases", default="dev01,dev03,dev07")
    parser.add_argument("--modes", default="on,off")
    parser.add_argument("--think-budget", type=int, default=2048)
    parser.add_argument("--answer-limit", type=int, default=1800)
    parser.add_argument("--prompt", default="analista_v6.md")
    parser.add_argument("--precision", choices=["fp16", "nf4"], default="fp16")
    parser.add_argument("--retries", type=int, default=1, help="reintentos por fallo de formato")
    args = parser.parse_args()
    _, controls = load_prompt(D3 / "prompts" / "orquestador_v1.md")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    cases = {c["id"]: c for c in (json.loads(l) for l in
             (D3 / "dev_cases" / "inputs.jsonl").read_text(encoding="utf-8").splitlines() if l)}
    model, tok = load(args.precision)
    for mode in args.modes.split(","):
        thinking = mode == "on"
        llm = Qwen3Analyst(model, tok, thinking, args.think_budget, args.answer_limit)
        for case_id in args.cases.split(","):
            case = cases[case_id]
            record = {"id": case_id, "thinking": thinking, "model": f"{MODEL_ID}@{REVISION[:7]} {args.precision}",
                      "prompt": args.prompt, "calls": []}
            spans, feedback, retries = None, None, 0
            try:
                # Presupuestos de Entrega 3: una relectura y un reintento por fallo de formato.
                while True:
                    caller = WithFeedback(llm, feedback) if feedback else llm
                    try:
                        step = analizar(caller, case_id, case["problem"], adapter_on=False, spans=spans,
                                        prompt_path=D3 / "prompts" / args.prompt)
                    except AgentFormatError as error:
                        record["calls"].append({**llm.last, "result": "fallo_formato", "error": str(error),
                                                "answer": error.raw, "thinking": llm.last_thinking,
                                                "retry": feedback is not None})
                        if retries < args.retries:
                            retries += 1
                            feedback = render(controls["format_retry"], feedback=str(error))
                            continue
                        break
                    entry = {**llm.last, "result": step.output.action, "warnings": step.warnings,
                             "thinking": llm.last_thinking, "answer": step.calls[-1].raw,
                             "retry": feedback is not None}
                    feedback = None
                    if step.output.spec is not None:
                        entry["spec_summary"] = summarize_spec(step.output.spec)
                        entry["spec"] = step.output.spec.model_dump(mode="json", exclude_none=True)
                    record["calls"].append(entry)
                    if step.output.action == "reread" and spans is None:
                        spans = extract_data_spans(case["problem"])
                        continue
                    break
            except Exception:  # noqa: BLE001 - se registra para diagnosticar
                record["crash"] = traceback.format_exc()
            last = record["calls"][-1] if record["calls"] else {}
            print(f"{case_id} thinking={mode}: {last.get('result', 'crash')} | think={last.get('thinking_tokens')} "
                  f"answer={last.get('answer_tokens')} tok | forced={last.get('forced_stop')} | "
                  f"{last.get('latency_s')} s | limit={last.get('reached_limit')} | "
                  f"{last.get('spec_summary')} | calls={len(record['calls'])}", flush=True)
            with (out / "results.jsonl").open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
