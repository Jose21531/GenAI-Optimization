# Entrega 4 · Agente afinado dentro del sistema de formulación LP/MILP

> Borrador en construcción. El plan de trabajo está en [PLAN.md](PLAN.md); las decisiones, en [docs/bitacora.md](docs/bitacora.md) (bitácora: decisiones y cambios con fecha).

## Qué contiene esta entrega

- **Agente afinado: el Formulador.** Usa Qwen2.5-1.5B-Instruct con el adapter QLoRA de la Entrega 2. No se reentrena.
  - Pesos en Hugging Face: <https://huggingface.co/sebastianmsl/qwen2.5-1.5b-formulador-lp-qlora> (revisión `8571958`; archivos idénticos al zip de la Entrega 2)
  - Ficha del modelo: [hf/MODEL_CARD.md](hf/MODEL_CARD.md)
- **Experimento nuevo: Analista con modo thinking.** Qwen3-1.7B, con thinking encendido y apagado, sobre los mismos 15 casos de la Entrega 3.
- **Procedimiento de entrenamiento documentado.** Corpus, separación del conjunto de evaluación, revisión manual y curva de pérdida.

## Estructura

| Ruta | Contenido |
|---|---|
| [sistema/](sistema/) | Copia del sistema de la Entrega 3 (agentes, herramientas, orquestador, prompts, configuración y pruebas), donde se agrega el Analista con thinking. `Deliverable 3/` no se modifica: su procedencia está fijada en el tag `v3-freeze`. |
| [entrenamiento/](entrenamiento/) | `train_qlora.py`: repite el entrenamiento de la Entrega 2 con la misma configuración y registra la curva de pérdida. |
| [datos/](datos/) | `analizar_corpus.py` y sus salidas: ficha del corpus, chequeos de las variantes, separación de la evaluación y planilla de revisión manual. |
| [hf/](hf/) | Publicación del adapter en Hugging Face y su ficha. |
| [prototipo/](prototipo/) | Prueba del Analista con thinking sobre los casos de desarrollo. |
| [docs/bitacora.md](docs/bitacora.md) | Bitácora con fecha: decisiones, cambios (por ejemplo, el paso del Analista a Qwen3) y su evidencia. |
| `results/`, `traces/` | Salidas, juicios y trazas de las corridas de la Entrega 4. |
| `informe/` | Informe de una página en LaTeX. |

## Comprobación local

```bash
python -m unittest discover -s "Deliverable 4/sistema/tests"
python "Deliverable 4/datos/analizar_corpus.py"
```
