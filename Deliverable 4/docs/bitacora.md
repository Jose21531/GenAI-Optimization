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
