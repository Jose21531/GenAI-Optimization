---
base_model: Qwen/Qwen2.5-1.5B-Instruct
library_name: peft
license: apache-2.0
language:
- es
pipeline_tag: text-generation
tags:
- lora
- qlora
- operations-research
- linear-programming
- milp
---

# Formulador LP/MILP · adapter QLoRA sobre Qwen2.5-1.5B-Instruct

Adapter LoRA que traduce un enunciado en español de un problema de programación lineal o lineal entera a una **formulación paramétrica**: conjuntos, parámetros, variables con dominio, función objetivo y restricciones. No resuelve la instancia.

Proyecto semestral de Inteligencia Artificial Generativa (580694), Universidad de Concepción. Código, datos, trazas e informes: <https://github.com/Jose21531/GenAI-Optimization>.

Estos son los pesos que produjeron todos los resultados informados en las Entregas 2, 3 y 4. Son idénticos al archivo `Deliverable 2/adapter_qlora_qwen25_final.zip` del repositorio (SHA-256 del zip `68583e9dffa6647a5c0b89a74168363264daf246e4337ef1ae0c644243391151`).

## Uso

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

base = "Qwen/Qwen2.5-1.5B-Instruct"
rev = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
tok = AutoTokenizer.from_pretrained(base, revision=rev)
model = AutoModelForCausalLM.from_pretrained(base, revision=rev, torch_dtype="float16", device_map="auto")
model = PeftModel.from_pretrained(model, "sebastianmsl/qwen2.5-1.5b-formulador-lp-qlora",
                                  revision="0c0f5d51ac860a3996230eeb4d42c7ec3c482333")
messages = [{"role": "user", "content": "<enunciado del problema>"}]
ids = tok.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt").to(model.device)
print(tok.decode(model.generate(ids, max_new_tokens=1200, do_sample=False)[0, ids.shape[1]:], skip_special_tokens=True))
```

En el sistema de agentes de la Entrega 3, este adapter se activa solo en el Formulador, al redactar la formulación.

## Datos de entrenamiento

- 1050 pares enunciado → formulación: 50 familias de problemas × 21 variantes. 315 son LP y 735 MILP.
- Se generaron con ChatGPT (modelo GPT-5.6) a partir de ejercicios de la asignatura Optimización de Ingeniería Civil Industrial (Universidad de Concepción). El paquete OR-SFT v1.2 describe una construcción determinista: 50 formulaciones canónicas auditadas y 21 variantes por familia con semilla por registro. El código que generó las variantes no se conservó.
- Auditoría del paquete: la formulación canónica y un par representativo de cada familia; 38 familias aprobadas sin cambios y 12 corregidas (3 sustantivas: F43, F48 y F49).
- Las familias incluyen producción, mezclas, transporte, flujos, asignación, localización, cobertura, mochila, inventario, rutas y secuenciación.
- Cada familia tiene una formulación canónica. Las 21 variantes cambian los datos numéricos, los nombres y la redacción del enunciado.
- La pérdida se calcula solo sobre la respuesta.
- Archivo: `Deliverable 2/data/train_1050_user_only.jsonl`.

## Configuración

| Parámetro | Valor |
|---|---|
| Método | QLoRA: base en 4 bits nf4 con doble cuantización y cómputo fp16 |
| LoRA | `r=16`, `alpha=32`, dropout 0,05 |
| Módulos | q, k, v, o, gate, up y down |
| Optimización | 1 época, lote 1 × acumulación 8 (131 pasos), lr 2e-4 coseno, warmup 5 %, `paged_adamw_8bit` |
| Semilla | 42 |
| Hardware | NVIDIA T4 (Colab), 982 s, 9,04 GiB |

## Resultados (FOM-5 v2, juez Qwen3-14B, escala 0–5)

| Conjunto | Base | Con adapter |
|---|---:|---:|
| 30 problemas | 0,588 | 0,802 |
| Primeros 15 | 0,909 | 1,130 |
| Caso diagnóstico de localización | 0,65 | 3,85 |

En los 30 problemas, el intervalo bootstrap del cambio incluye cero y 8 casos empeoran.

## Limitaciones

- Ante combinaciones de condiciones ausentes de las 50 familias, el modelo tiende a aplicar la plantilla más parecida.
- Tres problemas del benchmark tuvieron exposición previa.
- Una sola semilla de entrenamiento y un juez automático.
