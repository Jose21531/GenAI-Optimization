# Entrega 4 · Agente afinado dentro del sistema de formulación LP/MILP

El sistema de tres agentes de la Entrega 3 (Analista → Formulador → Verificador) con **un agente afinado: el Formulador**, que usa Qwen2.5-1.5B-Instruct con el adapter QLoRA de la Entrega 2. Además se mide un experimento nuevo: el **Analista en Qwen3-1.7B con el modo thinking encendido y apagado**.

- **Informe (una página):** [informe/informe.pdf](informe/informe.pdf) · [LaTeX](informe/informe.tex)
- **Pesos en Hugging Face:** <https://huggingface.co/sebastianmsl/qwen2.5-1.5b-formulador-lp-qlora>, revisión `85719584b6bdcc6fc2efe57646d6a75003918182`. Son los mismos bytes del adapter de la Entrega 2: el sistema los descarga por revisión y verifica su SHA-256.
- **Video:** [carpeta de Drive](https://drive.google.com/drive/folders/1M359YtVCZHlfftQCqXL95YfEljeaWHqg?usp=sharing)
- **Bitácora:** [docs/bitacora.md](docs/bitacora.md), con las decisiones y los cambios con fecha (por ejemplo, el paso del Analista a Qwen3, la reparación del parser y las corridas).

## Por qué afinar el Formulador

1. **La falla era estructural (Entrega 1).** En el caso oftalmológico, Qwen2.5-1.5B omitió la variable de apertura $y_i$, el vínculo $x_{ij}\le y_i$ y la cardinalidad.
2. **El prompting no la corrigió.** CoT (1,35/5), descomposición en tres pasos (1,0), verificador en Python con corrección (0,8) y mejor de 10 (1,5) quedaron bajo el prompt directo (1,65). Ninguna de las 10 muestras tenía la estructura correcta, y el modelo no corregía lo que se le señalaba: faltaba conocimiento.
3. **El QLoRA lo aportó (Entrega 2).** En el caso oftalmológico, la nota subió de 0,65 a 3,85/5; en 30 problemas, de 0,588 a 0,802/5.
4. **Solo sirve en su rol (Entrega 3).** Con el adapter encendido en todos los roles, el Analista copiaba plantillas y el Verificador pasó de 1 a 6 fallos de formato en 8 casos. Por eso el adapter queda solo en la redacción del Formulador.

**No se reentrenó.** El adapter es el de la Entrega 2. Para registrar la curva de pérdida, que el entrenamiento original no guardó paso a paso, se repitió el mismo entrenamiento (mismos datos, configuración y semilla).

## Datos de entrenamiento

| | |
|---|---|
| Tamaño | 1050 pares enunciado → formulación en español: 50 familias LP/MILP × 21 variantes (315 LP, 735 MILP) |
| Fuente | José partió de ejercicios de la asignatura de Optimización y generó con **ChatGPT (GPT-5.6)** una formulación canónica por familia. Las 21 variantes cambian datos, nombres y frases de apertura con semilla fija (50 salidas distintas). |
| Revisión manual | José auditó las 50 formulaciones canónicas (100 % de las salidas distintas): 38 aprobadas, 12 corregidas, 3 de ellas sustantivas ([evidencia_original/](entrenamiento/evidencia_original/)) |
| Separación de la evaluación | Máximo Jaccard de trigramas con un enunciado de entrenamiento: 0,036 (benchmark), 0,051 (casos de desarrollo), 0,008 (caso oftalmológico). La familia *p-mediana* comparte la **estructura** del caso oftalmológico, por eso ese caso es diagnóstico y no entra en las medias ([datos/separacion.json](datos/separacion.json)). |

## Configuración del ajuste

QLoRA sobre Qwen2.5-1.5B-Instruct (`989aa79`), base en nf4 con doble cuantización.
- **Adapter:** r = 16, α = 32, dropout 0,05 en las 7 proyecciones.
- **Optimización:** lr 2·10⁻⁴ con coseno y 5 % de calentamiento; lote 1 × 8; 1 época (131 pasos); `paged_adamw_8bit`; fp16; 1024 tokens; semilla 42.
- **Hardware:** T4 de 16 GB, 9,04 GiB de memoria pico, 982 s.
- **Pérdida media:** 0,1054. En la repetición: 0,1053 en 892 s ([curva](entrenamiento/repeticion/curva_perdida.png)).

## Resultados

Mismos 15 enunciados de la Entrega 3 (`opt_01`–`opt_15`). Juez FOM-5 v2 con Qwen3-14B, sin cambios. Diferencias pareadas por ID. El sistema se congeló con el tag `v4-freeze` antes de medir.

| Sistema | Media FOM-5 (0–5) | Δ QLoRA | Δ E3 |
|---|---:|---:|---:|
| Control · prompt directo (E1) | 0,909 | −0,221 | +0,456 |
| 1 · QLoRA, una llamada (E2) | **1,130** | ref. | +0,677 |
| 2 · Tres agentes, Analista Qwen2.5 (E3)\* | 0,453 | −0,677 | ref. |
| 3 · Analista Qwen3 sin thinking | 0,802 | −0,328 | +0,349 |
| 4 · Analista Qwen3 con thinking | 0,671 | −0,459 | +0,218 |

\* **Corrección de respuestas vacías.** Cuando el candidato llega vacío, el juez evalúa la referencia y le pone nota: 4,3 en `opt_14` de la E3 y 3,85 en `opt_06` con thinking. Una respuesta vacía vale 0. Sin esa corrección, la E3 daba 0,739 y la fila 4, 0,928. Los juicios originales no se tocan: `results/evaluation/summary.json` guarda las dos medias y `summary_colab_sin_corregir.json` el resumen original.

| Analista Qwen3 | con thinking | sin thinking |
|---|---:|---:|
| Análisis válido al primer intento | 10/15 | 1/15 |
| Análisis válido tras el reintento | 14/15 | 15/15 |
| Tiempo del Analista (mediana por caso) | 214 s | 18 s |
| Tiempo total por caso | 4,9 min | 1,5 min |

**Lectura.**
- **El thinking no mejora el sistema.** Con frente a sin thinking: Δ = −0,131, IC 95 % [−0,639; 0,421]; mejora 2 casos, empata 7 y empeora 6. Sin `opt_06`, Δ ≈ +0,03.
- **Por qué no ayuda.** Razonar hace que el Analista acierte al primer intento, pero sin thinking el reintento ya corregía ese fallo, y un análisis mejor no llega a la formulación final.
- **Costo.** El thinking triplica el tiempo y puede perder un caso entero.
- **El cambio a Qwen3 sí mejora a la E3:** sin thinking, +0,349, IC [0,093; 0,634]. Es la única diferencia cuyo IC excluye 0.
- **Ningún sistema de agentes supera al QLoRA de una llamada.** El cuello de botella está en la formulación: el conocimiento estructural solo lo aportó el ajuste, y el Verificador base nunca acepta.

**Caso de falla: `opt_06` con thinking** ([trazas](results/official/thinking_on/traces/)). El Analista razona 2971 tokens y escribe 11 requisitos bien citados, pero omite el `]` que cierra `requirements`. Repite el mismo error al reintentar, así que el caso termina sin formulación.

## Estructura

| Ruta | Contenido |
|---|---|
| [sistema/](sistema/) | Copia del sistema de la Entrega 3, más el enrutador por rol (`model.py`), el Analista Qwen3 con thinking, `run_e4.py` (corridas) y `demo_video.py` / `ver_traza.py` (demostración). Un prompt por archivo en `sistema/prompts/`. `Deliverable 3/` no se modifica. |
| [entrenamiento/](entrenamiento/) | `train_qlora.py` (script de entrenamiento), la repetición con la curva y la evidencia original de José. |
| [datos/](datos/) | Corpus empaquetado, `analizar_corpus.py` y sus salidas (ficha, separación, revisión). |
| [hf/](hf/) | Script de publicación del adapter y ficha del modelo. |
| [results/](results/) | `development/` (8 casos), `official/` (15 casos × thinking on/off: salidas, trazas e identidad de cada corrida). |
| [evaluacion/](evaluacion/) | `evaluar_e4.py`: juez, comparaciones pareadas y métricas del Analista. |
| [colab/](colab/) | Cuadernos para T4: `01` curva de pérdida, `02` corridas del sistema, `03` juez, `04` demostración para el video. |
| [informe/](informe/) | Informe de una página. |

## Cómo reproducir

Cada cuaderno se abre en Colab con *Archivo → Abrir cuaderno → GitHub*, pegando su enlace de la rama `entrega4`. Después: *Entorno de ejecución → T4 → Ejecutar todo*. Si pide reiniciar tras instalar, se reinicia y se vuelve a ejecutar todo.

| Cuaderno | Qué hace | T4 |
|---|---|---|
| `01_curva_perdida` | Repite el entrenamiento y dibuja la curva | ~16 min |
| `02_sistema_thinking` | Corre el sistema (`MODE` = development u official; `CONFIG` = thinking_on/off) | 25–75 min |
| `03_evaluar_juez` | Juez FOM-5 v2 y resumen | ~40 min |
| `04_demo_video` | Caso oftalmológico con el Formulador base y el afinado; muestra los mensajes | ~20 min |

Pruebas sin GPU:

```bash
python -m unittest discover -s "Deliverable 4/sistema/tests"
python "Deliverable 4/datos/analizar_corpus.py"
```
