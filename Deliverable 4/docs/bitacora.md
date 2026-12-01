# Bitácora · Entrega 4

Registro cronológico de decisiones, cambios y evidencia. Cada entrada dice qué se decidió o cambió, por qué y con qué evidencia. Las entradas no se reescriben: si una decisión cambia, se agrega una nueva que la reemplaza.

## 15-11-2026 · Primer plan (descartado)

- Se propuso afinar el **Verificador**: en las trazas de la Entrega 3, los 21 fallos de formato eran suyos. Ninguna de las 75 corridas oficiales terminó aceptada.
- Este plan quedó **reemplazado el 28-11** por indicación del profesor.

## 28-11-2026 · Indicaciones del profesor y plan vigente

**Lo que dijo el profesor:**
- No repetir el fine-tuning. El agente afinado es el **Formulador**, con el adapter QLoRA de la Entrega 2.
- Probar el **modo thinking en el Analista**, el primer agente, y medir si mejora o empeora.
- Explicar bien el procedimiento: cómo se armó el corpus (él lo llamó un *destilado*) y **por qué el fine-tuning era necesario**, es decir, qué se probó antes y por qué no funcionó.

**Cambio de modelo del Analista: Qwen2.5-1.5B → Qwen3-1.7B** (revisión `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`, Apache-2.0).

- *Por qué.* Qwen2.5-1.5B no tiene modo thinking. Qwen3-1.7B es de tamaño parecido, pertenece a la misma familia que el juez y permite encender y apagar el razonamiento con `enable_thinking`.
- *Regla anterior.* En la Entrega 3 todos los agentes usaban un solo modelo (`AGENTS.md`). El enunciado de la Entrega 4 solo exige que el agente afinado parta del mismo modelo base ("the other agents may keep the base model"), y no prohíbe cambiar los demás. El cambio se declara en el informe.
- *Cómo se aísla el efecto.* Se compara thinking encendido y apagado con el mismo modelo y el mismo prompt (`analista_v6`). El Formulador (Qwen2.5 con adapter) y el Verificador (Qwen2.5 sin adapter) no cambian.

**Decodificación del Analista.** Se usan los parámetros que recomienda la ficha de Qwen3 para cada modo, con semilla 42 en cada llamada:

| Modo | Temperatura | top-p | top-k | Nota |
|---|---:|---:|---:|---|
| Con thinking | 0,6 | 0,95 | 20 | La ficha advierte "DO NOT use greedy decoding" |
| Sin thinking | 0,7 | 0,8 | 20 | |

El thinking va **en dos fases**:
1. El modelo razona hasta `</think>` o hasta el tope de tokens. Si llega al tope, se cierra el razonamiento con la frase del reporte técnico de Qwen3.
2. Responde con hasta 1800 tokens, como en la Entrega 3.

**Entorno local.** Se instalaron `bitsandbytes 0.45.5` y `hf_xet` en `C:\gb\venv`. Las 189 pruebas CPU de la Entrega 3 pasan.

**Prueba 1** (RTX 3050 en nf4; `dev01`, `dev03`, `dev07`; tope de 2048 tokens; sin reintento):
- Con thinking: 1 de 3 `ProblemSpec` válidos. `dev01` razona 1844 tokens y entrega 6 requisitos; la referencia tiene 7.
- `dev03` y `dev07` agotan el tope y entregan `data` como diccionario.
- Sin thinking: 0 de 3. Entrega solo el objetivo, sin requisitos.
- Con thinking, el modelo copió datos del ejemplo del prompt: "tierra" y "agua" aparecen en problemas de revisores y de pallets.

**Prueba 2** (tope de 4096 y un reintento por formato, como el orquestador):
- Con thinking: 2 de 3 válidos (`dev03`: 4 de 5 requisitos). Tarda entre 141 y 606 s por caso.
- Sin thinking: 0 de 3, con tiempos de 10 a 36 s.

## 29-11-2026 · Corpus, curva de pérdida y reparación del Analista

**Origen del corpus**, según Sebastián:
- Los 1050 pares los generó **José con ChatGPT**, a partir de datos de ejercicios de la asignatura **Optimización** de Ingeniería Civil Industrial.
- Esto no estaba documentado en la Entrega 2, que solo dice "1050 pares sintéticos de 50 familias".
- **Confirmado por José el 29-11:** el modelo fue **GPT-5.6** (ChatGPT). No hubo script: ChatGPT escribió directamente los enunciados, las 21 variantes y las formulaciones.

**Revisión del corpus** (`datos/analizar_corpus.py`):
- Sin errores: 1050 IDs únicos y ningún enunciado repetido.
- Etiquetas LP/MILP coherentes con los dominios.
- Oferta igual a demanda en las 21 variantes de transporte balanceado.
- `p` menor que el número de sitios en las 42 variantes de p-mediana y p-centro.
- **Lo particular:** cada familia tiene una sola formulación, que se repite en sus 21 variantes. Hay **50 salidas distintas**; las variantes solo cambian números, nombres y 7 frases de apertura.

**Separación del conjunto de evaluación.** Máximo Jaccard de trigramas de palabras frente al entrenamiento:

| Conjunto | Máximo |
|---|---:|
| Benchmark | 0,036 |
| Caso diagnóstico | 0,008 |
| Casos de desarrollo | 0,051 |

La familia `p_median` comparte la estructura del caso diagnóstico **a propósito**, para atacar la falla de la Entrega 1. El solapamiento es estructural, no textual.

**Curva de pérdida.** No está en la Entrega 2: el zip solo trae pesos y el cuaderno se publicó sin salidas. Se repite el entrenamiento con `entrenamiento/train_qlora.py`, con los mismos datos, configuración y semilla, registrando `log_history`. Los resultados siguen usando el adapter original (SHA-256 `68583e9d…`).

**Estructura de `Deliverable 4/`.** `sistema/` es una copia del sistema de la Entrega 3; `Deliverable 3/` no se toca porque su procedencia está fijada en `v3-freeze`. Para que las pruebas pasen, dos de ellas leen `eval/` de la Entrega 3 en solo lectura.

**Reparación del Analista** (`sistema/agents/analista.py`, función `_coerce_lists`):
- *Qué hace.* Si el modelo entrega `sets`, `data`, `decisions` o `requirements` como diccionario de objetos, cada clave pasa a ser el nombre del elemento. Si entrega un único objeto, se envuelve en una lista. Otras formas siguen rechazadas.
- *Por qué.* Es una reparación determinista, como los alias que ya aplicaba `_normalize`, y vale igual con y sin thinking.
- *Evidencia.* Repasando las 13 respuestas fallidas de las pruebas locales:
  - con thinking, 3 de 4 quedan válidas, y los 3 casos quedan válidos en ambas pruebas;
  - sin thinking, 1 de 9 queda válida, con un único requisito.
- Hay 4 pruebas nuevas en `tests/test_analista_e4.py`. En total pasan 155.

**Revisión manual.** Se revisan a mano las formulaciones y los enunciados que generen dudas o se vean extraños. La muestra revisada y su criterio de selección se declaran en el informe, como exige el PDF.

## 29-11-2026 (tarde) · Documento de contexto integral del proyecto

Sebastián compartió un documento de contexto (estado al 29-11, commit `050e57d`) que precisa varios puntos:

- **Corpus.** Paquete *OR-SFT Dataset v1.2-final* (`or_sft_dataset_v1_2_final.zip`), con semillas por registro, catálogo de familias, versión rica, *splits* y auditoría. Describe la construcción como **determinista**, basada en formulaciones canónicas auditadas, sin pedirle a un LLM una etiqueta nueva por ejemplo. Esto matiza lo anotado arriba ("ChatGPT escribió directamente…"). Lo que se puede afirmar: se generó con ChatGPT (GPT-5.6, según José); las variantes son deterministas, con semilla; el código generador no se conservó.
- **Revisión manual previa.** Ya existe una auditoría de la formulación canónica y de un par representativo por familia: 38 familias aprobadas sin cambios y 12 corregidas (3 sustantivas: F43, F48 y F49). Si la hizo el equipo a mano, cubre el requisito del PDF. Falta confirmar quién la hizo y obtener `docs/dataset_review.md`.
- **Validación en el desarrollo.** En el piloto de QLoRA hubo una partición por familia: 40 familias de entrenamiento (840 pares) y 10 de validación (210): F05, F11, F17, F21, F27, F31, F38, F43, F47 y F49. El entrenamiento final usó los 1050 pares sin validación interna.
- **Métricas del entrenamiento final.** `train_loss` final 0,1054 y torch 2.11.0+cu128. Existen `results/colab/final/user_only_run01/manifest.json` y `clean_delivery/Deliverable 2/evidence/train_metrics.json`, en la copia de trabajo de José, no en el repo. **Si `train_metrics.json` trae la pérdida por paso, no hace falta repetir el entrenamiento.**
- **Archivos pedidos a José:** el ZIP del paquete, `train_metrics.json`, `manifest.json` y `dataset_review.md`.

**Confirmado el 29-11:** la auditoría de las 50 familias (38 aprobadas, 12 corregidas) la hizo José, integrante del equipo. Se declara como la revisión manual que exige el PDF; lo que siga dudoso se marca y lo revisa Sebastián.

## 29-11-2026 (noche) · Enrutador por rol (T2)

- **Qué es.** El sistema de la Entrega 3 cargaba un solo modelo y los tres agentes le hablaban a ese. Ahora hay dos modelos cargados a la vez. `RoleRouter` (`sistema/model.py`) mira la etapa de cada llamada: las del Analista van a **Qwen3-1.7B** (`Qwen3Analyst`, con thinking en dos fases y tope de 4096) y las del Formulador y el Verificador a **Qwen2.5-1.5B**, con el adapter según la etapa, como en `v3-freeze`.
- **Orquestador.** Le pasa la etapa al modelo cuando este la acepta. Guarda dentro del evento `respuesta` el modelo que contestó y, si hubo thinking, el razonamiento, sus tokens y si se forzó el cierre. No se cambió `schemas.py`.
- **Configuraciones.** `config/e4_thinking_on.yaml` y `config/e4_thinking_off.yaml` son copias de `frozen.yaml` con un bloque `analyst_model`; solo difieren en `thinking`.
- **Lanzador.** `run_e4.py`: modos `development` (8 casos), `official` (`opt_01`–`opt_15`) y `diagnostic`. Guarda la identidad (hashes de código, configuración, prompts y entradas) y reanuda por ID. No usa la procedencia de la Entrega 3, que está atada a `v3-freeze`.
- **Pruebas.** 6 nuevas en `tests/test_router_e4.py`; en total pasan 161. La corrida real con los dos modelos no cabe en la GPU de 4 GB local, así que la primera prueba real va en Colab (`colab/02_sistema_thinking.ipynb`).

## 29-11-2026 (noche) · Evidencia del entrenamiento original

José envió `evidencia_entrenamiento_QLoRA.zip`. Se guardó sin cambios en `entrenamiento/evidencia_original/` y `datos/or_sft_dataset_v1_2_final.zip`.

- **Integridad.** Los 11 archivos del paquete pasan `SHA256SUMS.txt`. El SHA-256 del ZIP coincide con `dataset_sha256` del `manifest.json`. Los 1050 pares publicados en la Entrega 2 son idénticos a los del paquete; su procedencia declarada es `synthetic_canonical_or_v1_2_audited`.
- **Auditoría manual (José), `AUDIT_50.md`.** Cubre la formulación canónica y una instancia representativa de cada una de las 50 familias: 38 aprobadas sin cambios, 12 corregidas (3 sustantivas: F43, F48 y F49), 0 errores estructurales tras corregir. Deja explícito su criterio de aprobación. **Con esto se cumple la revisión manual del PDF.** Ya no hace falta que Claude marque nada: `dataset_review.md` lista los matices que quedan (Big-M en F44/F46/F47, condiciones iniciales en F30–F32/F48/F49, F19 y la unidad de tierra en F50) y se declaran como límites.
- **Pérdida.** `train_metrics.json` solo trae el promedio final (0,1054); no hay serie por paso. Según el LEEME de José, el historial original puede estar en el Drive de la cuenta que entrenó: `MyDrive/IA/qwen25_qlora_or_v2/final/user_only_run01/trainer_log_history.json`, o en `checkpoints/checkpoint-*/trainer_state.json`. **Si aparece, se usa ese. Si no, se corre `colab/01_curva_perdida.ipynb`.**
- **Similitud con el benchmark.** El paquete declara un máximo de 0,27 con otra métrica; nuestra medida reproducible (Jaccard de trigramas) da 0,036. Se informa la nuestra, porque su script está en el repo.
- **Partición de desarrollo.** 840 pares (40 familias) para entrenar y 210 (10 familias) para validar, solo para elegir la configuración. El adapter final se entrenó con los 1050.

## 29-11-2026 (noche) · Adapter publicado en Hugging Face

- Sebastián publicó el adapter en <https://huggingface.co/sebastianmsl/qwen2.5-1.5b-formulador-lp-qlora>, revisión `85719584b6bdcc6fc2efe57646d6a75003918182`.
- **Verificación sin token.** El repositorio es público y sin restricciones. `adapter_config.json` y `adapter_model.safetensors` tienen el mismo SHA-256 que los del zip de la Entrega 2 (`7a4902c2…` y `f1af1800…`): son los pesos que produjeron todos los resultados.
- **Uso en el sistema.** Las dos configuraciones fijan repositorio, revisión y hashes (`adapter_hf`). `run_e4.py` descarga el adapter desde Hugging Face por defecto (`--adapter-source hf`) y verifica cada archivo; `--adapter-source zip` usa la copia del repo. La descarga real se probó en local. Hay una prueba nueva que compara los hashes fijados con el zip; en total pasan 162.
- **Pendiente menor.** La ficha publicada en HF todavía muestra `<este repositorio>` en el ejemplo de uso. La versión corregida está en `hf/MODEL_CARD.md`; se sube al volver a correr el script de publicación.

**Actualización de la ficha (29-11, noche).** Se volvió a publicar para corregir el ejemplo de uso de la ficha. La revisión vigente es `85719584b6bdcc6fc2efe57646d6a75003918182`, con los mismos hashes de pesos; las configuraciones y la prueba se fijaron a ella. Carpeta compartida por José (`fine_tune_optimizacion`): solo contiene `ejercicios_1050.md`, una versión anterior del corpus (26-09) con otro formato, que no se usó en el entrenamiento final, y subcarpetas sin archivos legibles. No trae el historial de pérdida, así que se corre `colab/01_curva_perdida.ipynb`.

## 29-11-2026 (noche) · Evaluador de la Entrega 4

- `evaluacion/evaluar_e4.py` aplica FOM-5 v2 con el juez, la calibración y la agregación de la Entrega 3, sin cambios (importa `Deliverable 3/eval` en solo lectura). Juzga las 15 respuestas de `thinking_on` y las 15 de `thinking_off`, guarda un juicio por línea y reanuda por ID.
- `summarize` calcula las medias de las cinco filas de la tabla: control (prompt directo, E1), QLoRA (E2), tres agentes `full` (E3), Qwen3 sin thinking y Qwen3 con thinking. Agrega las diferencias pareadas con IC bootstrap (`thinking_on` frente a `off` y cada una frente a las filas archivadas), los estados de generación y las **métricas del Analista** desde las trazas: análisis válidos, fallos de formato, requisitos, tokens de razonamiento, cortes forzados y tiempo.
- Acepta varias carpetas por configuración, por si los 15 casos se reparten entre cuentas, y rechaza casos duplicados o faltantes. Se probó sin GPU con las salidas archivadas de la Entrega 3.
- Cuaderno: `colab/03_evaluar_juez.ipynb`, unos 30–40 minutos en una T4.

**Fallo del cuaderno 01 (29-11, noche).** Colab ahora trae Python 3.13 y PyTorch para CUDA 13. `bitsandbytes 0.45.5` no tiene binario para CUDA 13, cae a CPU y no puede cuantizar a nf4 (`undefined symbol: cquantize_blockwise_fp16_nf4`). El cuaderno ahora instala las versiones del entrenamiento original según `manifest.json`: torch 2.11.0+cu128, transformers 4.51.3, peft 0.15.2, accelerate 1.6.0, bitsandbytes 0.45.5 y datasets 3.5.0. Verifica la versión y pide reiniciar la sesión la primera vez. Los cuadernos 02 y 03 ya fijan torch 2.6.0+cu124 (perfil de la Entrega 3), que tiene wheel para Python 3.13.

## 29-11-2026 (noche) · Curva de pérdida y prueba de desarrollo en T4

**Curva de pérdida (`colab/01_curva_perdida.ipynb`).** Se repitió el entrenamiento con los mismos datos (`30e25bf9…`), configuración y semilla, en una T4 con torch 2.11.0+cu128. Resultado: 131 pasos, 892 s, 9,04 GiB de memoria pico y pérdida media de 0,1053 (original: 0,1054, 982 s y 9,04 GiB). La pérdida baja de 0,94 a menos de 0,01 hacia el paso 60 y luego se queda plana. El adapter repetido tiene otro hash (`375118bc…`), porque la GPU no es determinista bit a bit. **Todas las corridas usan el adapter original publicado en HF**; la repetición solo sirve para documentar la curva. Los archivos están en `entrenamiento/repeticion/` (sin pesos).

**Desarrollo en T4 fp16 (`colab/02_sistema_thinking.ipynb`, 8 `dev_cases`).** Los dos modelos cupieron juntos y la cadena completa corrió sin errores de código. Las salidas están en `results/development/`.

| | thinking on | thinking off |
|---|---|---|
| Analista válido al primer intento | 7/8 | 1/8 |
| Analista válido tras el reintento | 8/8 | 7/8 (dev07 sin análisis) |
| Cortes forzados del razonamiento (tope 4096) | 3 de 9 llamadas | — |
| Tokens de razonamiento (mediana) | 2382 | — |
| Textos finales vacíos | 0 | 1 |
| Tiempo, 8 casos | 34,1 min | 12,5 min |

- **Sin thinking, el Analista copia el esqueleto vacío** del JSON (`"objective":{}`, listas vacías) y falla la validación. Con thinking pasa casi siempre al primer intento. Esto no es un error de código sino lo que el experimento mide, así que se deja tal cual.
- **Los estados finales son todos `fallo_formato` o `presupuesto_agotado`, en las dos configuraciones.** La causa es el Verificador (Qwen2.5 base): responde con títulos y viñetas en vez de la línea `ACCION:`. Es el mismo patrón de la Entrega 3 (`full`: 8 `fallo_formato` y 7 `presupuesto_agotado`). No se toca, porque el Verificador debe quedar igual que en la Entrega 3 para que la comparación aísle al Analista. El juez evalúa el texto final (la última formulación del Formulador), así que estos estados no impiden puntuar.
- **Decisión: congelar sin cambios** (tag `v4-freeze`). Tiempo estimado de las series oficiales de 15 casos: unos 65 min con thinking y unos 25 min sin él.

## 29-11-2026 (noche) · Corridas oficiales

`colab/02_sistema_thinking.ipynb` en modo `official`, `opt_01`–`opt_15`, T4 fp16, una cuenta por configuración. Las salidas y trazas están en `results/official/`. Las dos corridas tienen las mismas huellas de código, prompts, entradas y adapter; solo cambia su archivo de configuración. El sistema no cambió desde `v4-freeze`.

| | thinking on | thinking off |
|---|---|---|
| Analista válido al primer intento | 10/15 | 1/15 |
| Analista válido tras el reintento | 14/15 | 15/15 |
| Llamadas al Analista | 20 | 29 |
| Cortes forzados del razonamiento | 3 | — |
| Tokens de razonamiento (mediana) | 1888 | — |
| Estados finales | 8 `fallo_formato`, 7 `presupuesto_agotado` | 11 `fallo_formato`, 4 `presupuesto_agotado` |
| Textos finales vacíos | 1 (`opt_06`) | 0 |
| Tiempo total | 74,1 min | 23,2 min |

- **Sin thinking, el reintento compensa el primer fallo.** Casi siempre el primer intento devuelve el molde vacío; el segundo, con el error a la vista, sí entrega un análisis.
- **Caso de falla elegido: `opt_06` con thinking** (traza `official-thinking_on-opt_06-160262ee.jsonl`). El Analista razonó 2971 tokens y escribió 11 requisitos con sus citas, pero omitió el `]` que cierra `requirements` antes de `"uncertainties"`. El JSON queda inválido; la reparación del parser recupera un objeto interior sin `action` y la validación falla. El reintento (644 tokens de razonamiento) repite el mismo error. Se agota el presupuesto y el caso termina sin formulación, así que el juez le pondrá 0. Es un error de formato del modelo, no del código; no se corrige, porque el sistema está congelado. Muestra que razonar mejora el contenido pero no garantiza la sintaxis.

## 29-11-2026 (noche) · Demostración para el video y documentación

- `sistema/demo_video.py` corre el caso oftalmológico dos veces con el sistema completo y el Analista con thinking: Formulador **base** (sin adapter) y **afinado**. Solo cambia `adapter_enabled.formulador_candidate`; los modelos se cargan una vez. `sistema/ver_traza.py` muestra la traza como mensajes entre agentes (razonamiento y prompts desplegables) y los textos finales lado a lado. Cuaderno: `colab/04_demo_video.ipynb`.
- Son archivos nuevos que no usa `run_e4.py`, así que las corridas oficiales no cambian.
- README de la entrega, fila en el README raíz y sección de la Entrega 4 en `AGENTS.md`.

## 29-11-2026 (noche) · Juez FOM-5 v2 y corrección de respuestas vacías

`colab/03_evaluar_juez.ipynb` juzgó las 30 respuestas (Qwen3-14B, mismo protocolo y calibración de la Entrega 3). Los archivos están en `results/evaluation/`.

**Error del juez con respuestas vacías.** Si el candidato llega vacío, el juez evalúa la referencia, responde `has_formulation: true` y pone nota alta: 3,85 en `opt_06` con thinking. Revisando la Entrega 3 aparece lo mismo en `opt_14` (texto final vacío), con 4,3 en `full`, `no_plan`, `no_audit` y `no_review`.
- **Regla:** una respuesta vacía no tiene formulación y vale 0. Se aplica en `summarize` (`evaluar_e4.py`) a todas las filas.
- **Qué se conserva:** los juicios originales no se tocan. `summary.json` guarda `medias` (corregidas), `medias_juez_sin_corregir` y `vacios_corregidos`; `summary_colab_sin_corregir.json` es el resumen que salió de Colab.
- **Alcance:** el control y el QLoRA archivados no tienen respuestas vacías.

| Sistema | Media corregida | Sin corregir |
|---|---:|---:|
| Control (E1) | 0,909 | 0,909 |
| QLoRA (E2) | 1,130 | 1,130 |
| Tres agentes `full` (E3) | 0,453 | 0,739 |
| Analista Qwen3 sin thinking | 0,802 | 0,802 |
| Analista Qwen3 con thinking | 0,671 | 0,928 |

- **Thinking frente a sin thinking:** Δ −0,131, IC [−0,639; 0,421]; mejora 2, empata 7, empeora 6. Sin `opt_06`, ≈ +0,03.
- **Sin thinking frente a la E3:** +0,349, IC [0,093; 0,634]. Es el único IC que excluye 0.
- **Frente al QLoRA:** −0,328 sin thinking y −0,459 con thinking.
- **Fe de erratas de la Entrega 3.** Las medias publicadas de `full`, `no_plan`, `no_audit` y `no_review` incluyen el 4,3 de `opt_14` vacío. Corregidas: 0,453, 0,812, 0,833 y 0,833; `no_evidence` no cambia (0,563). La conclusión de la E3 se mantiene: ningún sistema supera al QLoRA. `Deliverable 3/` no se modifica.

## 29-11-2026 (noche) · Análisis caso a caso y diagramas

- `evaluacion/comparar_casos.py` genera `docs/casos/` con una página por caso: notas de los cinco sistemas, enunciado, referencia, requisitos del Analista (con y sin thinking), plan del Formulador, respuestas finales y errores del juez. El índice incluye cuánto se parece cada salida a la del QLoRA solo.
- **Hallazgo principal** (`docs/analisis.md`). Antes de redactar, el Formulador afinado recibe un plan de "ecuaciones planificadas" escrito por Qwen2.5 **sin adapter**, con la orden de incluirlas todas.
  - Si lo sigue, hereda los errores del modelo base: en `opt_05`, el QLoRA solo saca 5,00 y los tres sistemas, 0.
  - Si lo ignora, repite su respuesta de una llamada: en `opt_10` y `opt_11` sin thinking, los textos son idénticos al QLoRA.
  - Coincide con la ablación `no_plan` de la E3 (0,812 corregida, frente a 0,453 de `full`).
  - Es el segundo caso de falla, ahora del agente afinado.
- `docs/diagrama.md`: diagramas Mermaid del sistema, del origen de los pesos, de la comparación y de la cronología. `docs/mapa_agentes.html`: copia del mapa interactivo.
- En el informe, la lectura del resultado ahora nombra la causa (el plan del modelo base).

## 30-11-2026 · Merge a `main`

Los enlaces del informe, del README y de los cuadernos (`BRANCH`) apuntan ahora a `main`, para que sigan funcionando al corregir. `PLAN.md` queda con el estado final. Solo falta el enlace del video.

## 30-11-2026 · Demostración para el video en GPU local

Colab no tenía GPUs disponibles (probado con dos cuentas), así que la demostración se corrió en la RTX 3050 de 4 GB de Sebastián con los dos modelos en nf4.
- **Cambio de código.** Se agregaron `load_qwen(..., precision="nf4")` y `demo_video.py --base-precision nf4`. El valor por defecto sigue siendo fp16, así que las corridas oficiales no cambian.
- **Corridas.** Resultados en `results/demo_local/` (base y afinado, con sus trazas). El Analista entregó el mismo análisis en las dos (3187 tokens de razonamiento), así que la única diferencia es el adapter del Formulador.
- **Base (sin adapter).** Solo usa $x_i$ de apertura. No asigna sectores a centros y mezcla población con asignación ($\sum_i x_i p_j = 1$).
- **Afinado (QLoRA).** Usa $s_i$ y $x_{ij}$, pone $p_j$ en el objetivo ($\min \sum d_{ij} p_j x_{ij}$) y fija $\sum s_i = 2$. Le falta el vínculo $x_{ij} \le s_i$ y agrega cotas $D$ y $P$ que no están en el enunciado (vienen del plan del modelo base).
- `sistema/ver_demo.py` arma `results/demo_local/demo.html` (enunciado, respuestas lado a lado y mensajes entre agentes) para grabar el video.

## 30-11-2026 (tarde) · Demostración en Colab (fp16)

Colab volvió a asignar una T4 y el cuaderno 04 corrió completo en fp16, la misma precisión de las corridas oficiales. Resultados en `results/demo_colab/` (commit b2029cf). Esta corrida queda como **fuente del video**; `results/demo_local/` (nf4) queda como alternativa para una GPU de 4 GB.
- Mismo análisis del Analista en las dos corridas, así que la única diferencia es el adapter del Formulador.
- **Base (sin adapter).** Termina en `fallo_formato`.
  - No respeta los encabezados del formato de la E2; mete las variables en Parámetros.
  - El objetivo es no lineal ($d_{li}\,x_l\,y_i$) y no asigna sectores a centros.
  - Agrega una restricción sin sentido: $\sum d\,x\,y \ge p$.
- **Afinado (QLoRA).** Termina en `presupuesto_agotado`: el Verificador pide dos revisiones y no acepta.
  - Respeta el formato de la E2.
  - Usa $x_i$ de apertura y $y_{ij}$ de asignación, con $\sum x_i = 2$ y cada sector asignado una vez.
  - Le faltan $p_j$ en el objetivo y el vínculo $y_{ij} \le x_i$: escribe $x_i + y_{ij} \le 1$, que es incorrecto.

## 30-11-2026 (noche) · Página de la entrega, demostración en vivo y apoyo visual

- **README como página de la entrega**, con el formato de la Entrega 2: barra de enlaces, índice y once secciones (continuidad, elección del agente, datos, curva, sistema, resultados, por qué no mejora, casos de falla, demostración, archivos y reproducción). Subpáginas: análisis, casos, diagramas, guion del video y bitácora.
- **Cuaderno principal `Deliverable_4.ipynb`**, que reemplaza a `colab/04_demo_video.ipynb`. Sigue la línea de la Entrega 3:
  - La sección 2 corre en vivo el caso oftalmológico, primero con el Formulador afinado y luego con el base.
  - La sección 3 contrasta esas respuestas con las de las Entregas 1 y 2 y con la referencia.
  - Las secciones 4 y 5 son opcionales: los 15 problemas y el juez.
- **`sistema/en_vivo.py`.** Lanza la corrida y lee las trazas cada segundo; el orquestador vacía cada evento apenas ocurre. Muestra una tarjeta breve por mensaje y marca con ★ el paso del adapter. Probado en la GPU local (nf4).
- `demo_video.py --runs` elige qué corridas hacer y en qué orden.
- **`docs/video/sistema_visual.html`.** Siete pantallas con el caso real que resaltan dónde actúa el fine-tuning, como apoyo mientras se explica. `docs/video/README.md` tiene el guion.
- **Curva de pérdida.** Ahora tiene leyenda: azul es la pérdida y naranja la tasa de aprendizaje (`entrenamiento/graficar_curva.py`, la misma función que usa `train_qlora.py`).
- **Informe.** La separación con la evaluación queda en una frase, sin el término técnico. La pauta pide demostrarla, así que se mantiene.

## 30-11-2026 · Actualización del enlace del video en el informe

- Se reemplazó el enlace del botón Video en `informe/informe.tex` y en el hipervínculo de `informe/informe.pdf` por https://drive.google.com/drive/folders/1fB6KGxyHtk3Gl2g75xHgga4HncrqOvJq?usp=sharing.
- Se verificó que el PDF conserva su contenido y presentación, y que los demás enlaces permanecen iguales.
