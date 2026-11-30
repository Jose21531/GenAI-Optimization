# Plan de trabajo · Entrega 4

Entrega: **30-11-2026, 23:59** · 40 % del proyecto. Reescrito el 28-11-2026 con las indicaciones del profesor; reemplaza el plan del 15-11 (afinar el Verificador), que queda descartado.

**Estado al 30-11-2026:** todo hecho salvo el video (ver la tabla de la sección 5 y [README.md](README.md)). Leer este archivo y `AGENTS.md` al comenzar cada sesión. Las decisiones de la sección 2 están tomadas; solo se reabren con un dato nuevo.

## 0. Lo que pidió el profesor

1. **No volver a hacer fine-tuning.** El agente afinado es el Formulador, que ya usa el adapter QLoRA de la Entrega 2.
2. **Probar el modo thinking en el primer agente** (Analista, el que extrae la información del enunciado) y medir si funciona mejor o peor.
3. **Analizar los resultados**: si mejoró o no, y por qué.
4. **Explicar bien el procedimiento**:
   - Cómo se construyó el corpus del QLoRA. El profesor lo describió como un *destilado*: de varias familias de problemas se sacaron variantes.
   - **Por qué el fine-tuning era necesario**: qué se probó antes y por qué no funcionó. No vale hacerlo "porque lo piden". En la Entrega 3 el QLoRA se aplicó a un solo agente y el sistema empeoró.

## 1. Requisitos del PDF y cómo se cumplen

| Requisito | Cómo se cumple | Estado | Tarea |
|---|---|---|---|
| Afinar al menos un agente del sistema de Entrega 3 | Formulador con el adapter de Entrega 2 | ✅ existe | — |
| Elegir el agente con evidencia | Sección 3: evidencia de Entregas 1–3 | redactar | T12 |
| Partir del mismo modelo base | Formulador sobre Qwen2.5-1.5B-Instruct `989aa79`. El Analista puede cambiar de modelo ("the other agents may keep the base model") | declarar | T12 |
| Dataset: fuente, tamaño, cómo se produjo cada salida | 1050 pares; hechos en sección 4 | falta la **fuente** de las 50 formulaciones | T1, T9 |
| Si lo generó un modelo mayor: nombrarlo y revisar una muestra a mano | Revisar a mano las 50 formulaciones canónicas (100 % de las salidas distintas) y 100 enunciados | pendiente | T9 |
| Separación del conjunto de evaluación | Superposición de trigramas medida: máx. 0,036 con el benchmark | script + tabla | T9 |
| Método, hiperparámetros, **curvas de pérdida**, tiempo, hardware | Curva registrada repitiendo el entrenamiento (`entrenamiento/repeticion/`) | hecho | T7 |
| Pesos en Hugging Face, y que sean los que produjeron los resultados | Subir el adapter original (SHA-256 `68583e9…`) | pendiente | T8 | Publicar en HF con `hf/publicar_adapter.py` y fijar la revisión | **hecha**: `sebastianmsl/qwen2.5-1.5b-formulador-lp-qlora`, revisión `8571958`, fijada en las configuraciones | 0,3 | — |
| Caso de falla con su traza en el repo | Elegir entre las corridas nuevas | pendiente | T10 |
| Tabla: cuatro sistemas y control | Sección 2, D3. Dos corridas nuevas | pendiente | T4, T5 |
| Video ≤ 3 min: agente base vs afinado en la misma entrada, mensajes visibles | Caso oftalmológico, Formulador con adapter apagado y encendido | pendiente | T11, T13 |
| Informe de una página en LaTeX | Grafo con Formulador afinado y Analista thinking marcados, datos, configuración con curva, tabla | pendiente | T12 |
| Repo: script de entrenamiento, datos, enlace HF, un prompt por archivo, trazas | Datos y prompts existen. El script se extrae del cuaderno de Entrega 2 | pendiente | T7, T11 |

## 2. Decisiones

**D1 · Agente afinado: el Formulador, sin reentrenar.** Sus pesos son el adapter de la Entrega 2 (`r=16`, `alpha=32`, 1050 pares, 1 época, 131 pasos, 982 s, T4, 9,04 GiB).

**D2 · Experimento nuevo: Analista con modo thinking.**
- **Modelo.** Qwen2.5-1.5B no tiene modo thinking. Se usa **Qwen/Qwen3-1.7B**, revisión `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e` (Apache-2.0): tamaño parecido, misma familia que el juez y con `enable_thinking` activable.
- **Comparación.** Thinking encendido frente a apagado, con el mismo modelo y el mismo prompt `analista_v6`. Así se separa el efecto del modo del efecto de cambiar de modelo.
- **Resto del sistema.** Queda como en `v3-freeze`: Formulador Qwen2.5 con adapter; Verificador Qwen2.5 sin adapter; prompts `formulador_v3` y `verificador_v10`; mismos presupuestos.
- **Decodificación.** Los parámetros que Qwen recomienda para cada modo:
  - Thinking: T = 0,6, top-p 0,95, top-k 20. Qwen advierte que greedy en este modo provoca repeticiones sin fin.
  - Sin thinking: T = 0,7, top-p 0,8, top-k 20.
  - Semilla 42 antes de cada llamada.
  - Se declara como una sola semilla.
- **Thinking en dos fases.** El modelo piensa hasta `</think>` o hasta 2048 tokens. Si llega al tope, se cierra el razonamiento con la frase de Qwen3 para presupuestos de thinking y se pide la respuesta (≤ 1800 tokens, como en la Entrega 3). Así el JSON nunca se pierde por pensar demasiado. Se ajusta tras la prueba local.
- **Traza.** El razonamiento se guarda en la traza como un mensaje aparte. Así queda visible en el video y en el análisis.
- **Carga.** Qwen3-1.7B en fp16 en la T4, junto al Qwen2.5 (≈ 7,5 GB). Si hay inestabilidad numérica, usar nf4 con cómputo fp16, como el juez Qwen3-14B.

**D3 · Tabla de resultados.** Todo sobre `opt_01`–`opt_15`, con FOM-5 v2 y Qwen3-14B sin cambios, diferencias pareadas e IC bootstrap como en la Entrega 3.

| Fila | Sistema | Origen |
|---|---|---|
| Control | Qwen2.5-1.5B, prompt directo, una llamada (Entrega 1) | archivado, 0,909 |
| 1 | QLoRA, una llamada (Entrega 2) | archivado, 1,130 |
| 2 | Tres agentes, Analista Qwen2.5 (Entrega 3, `full`) | archivado, 0,739 |
| 3 | Tres agentes, Analista Qwen3-1.7B **sin** thinking | nuevo |
| 4 | Tres agentes, Analista Qwen3-1.7B **con** thinking | nuevo |

- La pregunta del profesor se responde con la fila 4 frente a la 3.
- Si "control" significa otra cosa, la tabla ya tiene las filas necesarias.
- Junto a la media se informan las métricas del Analista (T6): fallos de formato, relecturas, tokens y tiempo de razonamiento, cortes por presupuesto, número de requisitos y estado final de cada corrida.

**D4 · Corpus.**
- Se describe con los hechos medidos en la sección 4.
- Revisión a mano: las **50 formulaciones canónicas**, que son el 100 % de las salidas distintas, más **2 enunciados por familia** (100), comprobando que cada condición del enunciado esté en la formulación. El veredicto queda en una planilla versionada.

**D5 · Curva de pérdida.**
- Primero se pregunta a José si existe la carpeta del entrenamiento original (`checkpoint-*/trainer_state.json` tiene `log_history`).
- Si no existe, se **repite el mismo entrenamiento solo para registrar la curva**: mismos datos, configuración y semilla, ~16 min en T4. Eso no es un fine-tuning nuevo.
- Se publica el adapter original y se declara que la curva viene de la repetición.

**D6 · Hugging Face.** Repositorio de modelo con el adapter original, ficha (base, revisión, datos, configuración, resultados, licencia Apache-2.0) y SHA-256. El cuaderno de la Entrega 4 lo descarga desde HF por revisión y verifica el hash.

**D7 · Código y reglas.**
- Todo en `Deliverable 4/`, con una copia del sistema de la Entrega 3 y cambios mínimos:
  - enrutador de modelo por rol
  - `stage` visible para el modelo
  - razonamiento en la traza
  - configuraciones `thinking_on` y `thinking_off`
- **No se edita `Deliverable 3/`**, porque `eval/provenance.py` verifica sus bytes contra `v3-freeze`.
- Se prueba con `MockLLM`, luego en local con `dev_cases`, y se congela con el tag `v4-freeze` antes de las corridas oficiales.
- Los 15 casos oficiales no se usan para ajustar nada.

**D8 · Video.**
- Caso oftalmológico con el sistema completo: Formulador con adapter **apagado** (base) y **encendido** (afinado). Es lo que pide el PDF.
- Además, el razonamiento del Analista con thinking.
- Se pregenera antes de grabar.

## 3. Por qué fine-tuning (esqueleto del argumento)

1. **La falla es estructural (Entrega 1).** Sin la variable de apertura `y_i`, sin el vínculo `x_ij ≤ y_i`, sin el peso `p_j` en el objetivo, con restricciones contradictorias.
2. **El prompting no la corrigió.** Exploración sobre el caso de Entrega 1, una corrida por variante:

   | Estrategia | Puntaje |
   |---|---:|
   | Directo | 1,65 |
   | Chain of Thought | 1,35 |
   | Descomposición en 3 pasos | 1,0 |
   | CoT + verificador Python con corrección | 0,8 |
   | Conjuntos construidos por código | 1,5 |
   | Mejor de 10 con verificador | 1,5 |
   | One-shot, JSON/DSL, blueprint, autorrevisión | sin mejora |

   El mejor de 10 muestra que no era un problema de muestreo: ninguna de las 10 respuestas tenía la estructura correcta. El verificador muestra que no era un problema de retroalimentación: el modelo no corrige lo que se le señala. Falta conocimiento, y eso no se obtiene con prompts.
3. **El QLoRA aportó esa estructura.**
   - Caso oftalmológico: 0,65 → 3,85. Recupera apertura, cardinalidad, asignación única y vínculo, pero no `p_j`.
   - 30 problemas: 0,588 → 0,802, con IC que incluye 0 y 8 casos peores.
4. **En agentes, el ajuste solo sirve en su rol (Entrega 3).**
   - Con el adapter, el Analista copió plantillas y el Verificador pasó de 1 a 6 fallos de formato en 8 casos.
   - Agregar contexto al prompt del Formulador afinado lo empeoró: `no_plan` 1,099 frente a `full` 0,739. Ahí el prompting dejó de ayudar.
   - El sistema quedó bajo QLoRA solo (0,739 frente a 1,130).
5. **Entrega 4.** El thinking es más razonamiento en inferencia, sin pesos nuevos.
   - Si no mejora al Analista: más evidencia de que el cuello de botella es conocimiento estructural, que solo aportó el ajuste.
   - Si mejora: muestra un beneficio complementario.

   Ambos resultados son informables.

## 4. Hechos del corpus, medidos el 28-11

- `Deliverable 2/data/train_1050_user_only.jsonl`: **1050 pares, 50 familias × 21 variantes**. 315 LP y 735 MILP; 168 básicos, 546 intermedios, 336 difíciles.
- **Cada familia tiene una sola salida.** Las 21 variantes comparten la misma formulación canónica, así que hay **50 salidas distintas** en total.
- Los enunciados varían en los datos numéricos, los nombres y **7 frases de apertura**: 15 a 21 plantillas distintas por familia, contando los números como iguales.
- **La familia `p_median` tiene exactamente la estructura del caso de Entrega 1:** `y_i`, `Σ y_i = p`, `Σ_i x_ij = 1`, `x_ij ≤ y_i` y peso `w_j` en el objetivo. Junto con `uncapacitated_facility_location` y otras, prueba que el corpus se construyó contra la falla diagnosticada. Hay que declararlo también como solapamiento **estructural**, no textual, con el caso diagnóstico, que queda fuera de la media.
- **Superposición textual.** Máximo Jaccard de trigramas de palabras entre un enunciado de entrenamiento y:

  | Conjunto | Máximo | Caso |
  |---|---:|---|
  | Benchmark de 30 | 0,036 | `opt_16` |
  | `dev_cases` | 0,051 | `dev06` |
  | Caso oftalmológico | 0,008 | — |

  Contención máxima: 0,081. Se mantiene la advertencia de la Entrega 2 sobre `opt_01`, `opt_16` y `opt_30`. Detalle en `datos/separacion.json`.
- **Chequeos de las variantes, 29-11** (`datos/corpus_resumen.json`):
  - 1050 IDs únicos y ningún enunciado repetido
  - etiquetas LP/MILP coherentes con los dominios de las 50 salidas
  - oferta igual a demanda en las 21 variantes de transporte balanceado
  - `p` menor que el número de sitios en las 42 de p-mediana y p-centro
  - las frases propias de cada familia aparecen en sus 21 variantes
  - la dificultad es un atributo de la familia, no de la variante
  - en algunas familias (p. ej. `p_median` y TSP) todas las variantes tienen el mismo tamaño; solo cambian los números
- **Falta saber cómo se produjeron las 50 formulaciones y las plantillas de enunciado.** La Entrega 2 solo dice "1050 pares sintéticos de 50 familias". No nombra autor, modelo generador ni script. El PDF exige decir cómo se produjo cada salida y, si las escribió un modelo mayor, nombrarlo.

## 5. Tareas y calendario

**Reparto desde el 29-11.** Sebastián y Claude planifican y hacen todo el trabajo. El resto del equipo aporta cómputo: cuentas de Colab con T4 y PCs para correr pruebas. "GPU" en la tabla significa una cuenta T4 del equipo.

El camino crítico es T2 → T3 → T4 → T5 → T12. T2 debe quedar listo el 29 para correr las series oficiales esa noche o el 30 temprano.

| # | Tarea | Estado | Horas | Depende |
|---|---|---|---:|---|
| T1 | Fuente del corpus: ChatGPT GPT-5.6 (José), desde ejercicios de Optimización; sin script | **hecha** | 0,2 | — |
| T2 | En `sistema/`: enrutador por rol (Analista → Qwen3), thinking en dos fases, razonamiento en la traza, `data` dict→lista, configuraciones `thinking_on`/`thinking_off` y pruebas MockLLM | **hecha** (162 pruebas OK; probada en T4) | 3–4 | — |
| T3 | Analista en los 8 `dev_cases` con el sistema completo, en T4 fp16; fijar el presupuesto y crear el tag `v4-freeze` | **hecho**: 8 casos en T4, congelado en `v4-freeze` (bitácora 29-11) | 1,5 + GPU | T2 |
| T4 | Series oficiales `opt_01`–`opt_15` con thinking on y off, en dos cuentas T4 | **hecha**: `results/official/` | ~2 h GPU c/u | T3 |
| T5 | Juez FOM-5 v2 sobre las 30 respuestas y resumen pareado contra las filas archivadas (script nuevo que reutiliza `Deliverable 3/eval`) | **hecha**, con la regla "respuesta vacía = 0" | 2 + 0,5 GPU | T4 |
| T6 | Métricas del Analista desde las trazas | **hecha** | 1,5 | T4 |
| T7 | Curva de pérdida con `entrenamiento/train_qlora.py` | **hecho**: 131 pasos, 892 s, pérdida media 0,1053 | 0,5 GPU | — |
| T8 | Publicar en HF con `hf/publicar_adapter.py` y fijar la revisión | **hecha**: `sebastianmsl/qwen2.5-1.5b-formulador-lp-qlora`, revisión `8571958`, fijada en las configuraciones | 0,3 | — |
| T9 | Revisión a mano de lo dudoso: Claude marca formulaciones y enunciados con dudas o rarezas; Sebastián los revisa en `datos/revision_manual.csv` | **hecha**: la cubre la auditoría de José (`AUDIT_50.md`) | 2–3 | — |
| T10 | **hecha**: `opt_06` y `opt_05` (`docs/analisis.md`) | 1 | T4 |
| T11 | Cuaderno de Entrega 4, README de la entrega, README raíz y `AGENTS.md` | **hecha**, más `docs/` (análisis, casos, diagramas) y cuaderno 04 | 3 | T2, T8 |
| T12 | Informe de una página en LaTeX, adaptando `Deliverable 3/informe/informe.tex` | **hecha** (una página) | 3–4 | T5, T7, T9 |
| T13 | Video ≤ 3 min con enlace abierto | pendiente: grabar con `Deliverable_4.ipynb` (sección 2) y el apoyo visual `docs/video/sistema_visual.html` | 1,5 | T11 |
| T14 | Revisión final de enlaces y entrega | merge a `main` hecho; falta el enlace del video | 1 | todo |

**Restante (30-11):** grabar el video y poner su enlace en el informe y los README.

Para cada sesión de Claude: tomar una tarea, probar en CPU antes de usar GPU y registrar las decisiones en `Deliverable 4/docs/bitacora.md`.

## 6. Riesgos

| Riesgo | Mitigación |
|---|---|
| El thinking rompe el JSON o agota tokens | Presupuesto en dos fases; prueba local (T3) antes de congelar |
| El efecto del Analista no se ve en la nota final, porque en la Entrega 3 ninguna corrida terminó aceptada y el Verificador agota presupuestos | Métricas del Analista (T6) y lectura honesta; un resultado negativo también responde la pregunta |
| n = 15, una semilla y muestreo: IC anchos | Declararlo; no afirmar mejora sin IC que excluya 0 |
| No hay curva original | Repetir el entrenamiento con la misma configuración (D5) |
| Fuente del corpus no documentada en la Entrega 2 | Sebastián la confirma (T1); sin eso, el criterio "Training data" queda incompleto |
| Qwen3 sin thinking no entrega `ProblemSpec` válido (0 de 3 en local), así que el control puede caer casi siempre en el Analista | Es un resultado legítimo del control; se informa junto a las métricas del Analista |
| El thinking cuesta 2,5–10 min por caso en la GPU local | Correr en T4 fp16 y repartir los casos entre cuentas, reanudando por ID |
| Cupos de T4 en Colab | Usar las cuatro cuentas; los checkpoints por ID permiten reanudar |

## 7. Estado del entorno (29-11)

- `main` en `050e57d`. `Deliverable 4/` existe en local con su estructura, pero todavía no está versionada.
- Pruebas CPU: **189 aprobadas** en la Entrega 3 (151 + 38) y **151 en la copia** `Deliverable 4/sistema/tests`, con `C:\gb\venv` (`python -m unittest discover`).
- `C:\gb\venv`:
  - Python 3.10, torch 2.5.1+cu121, transformers 4.51.3 (ya soporta Qwen3)
  - instalados el 28-11: **bitsandbytes 0.45.5** y `hf_xet`
- Qwen3-1.7B `70d244c` está en la caché local; se carga en nf4 en la RTX 3050 de 4 GB.

## 8. Prueba del Analista con thinking (T3)

**Script.** `Deliverable 4/prototipo/smoke_think.py` llama al `analizar` congelado de la Entrega 3 (`analista_v6`) con Qwen3-1.7B y registra por llamada:
- tokens de razonamiento y de respuesta
- si se forzó el cierre por presupuesto
- latencia
- acción y resumen del `ProblemSpec`

Su clase `Qwen3Analyst` es el núcleo del enrutador de T2. Prueba CPU de la lógica de dos fases con modelo simulado: 3 de 3 escenarios correctos (cierre natural, cierre forzado y sin thinking).

**Comandos**, desde la raíz del repo:
- Colab T4: `python "Deliverable 4/prototipo/smoke_think.py" salida --precision fp16 --think-budget 4096`
- Local: `C:\gb\venv\Scripts\python.exe "Deliverable 4\prototipo\smoke_think.py" salida --precision nf4 --think-budget 4096`

**Resultados locales** (RTX 3050, nf4; `dev01`, `dev03`, `dev07`; reintento por formato incluido en la prueba 2):

| Prueba | Thinking | `ProblemSpec` válidos | Requisitos frente a la referencia | Tiempo por caso |
|---|---|---:|---|---|
| 1: tope 2048, sin reintento | sí | 1/3 | `dev01`: 6 de 7 | 143–178 s |
| 1 | no | 0/3 | — | 4–18 s |
| 2: tope 4096, 1 reintento | sí | 2/3 | `dev01`: 6 de 7; `dev03`: 4 de 5 | 141–606 s |
| 2 | no | 0/3 | — | 10–36 s |

**Fallos:**
- 3 de los 4 fallos con thinking son `data` entregado como diccionario en vez de lista. Lo arregla la reparación propuesta para T2.
- Sin thinking, el modelo responde sin requisitos o con JSON mal armado.
- Con thinking, también copia datos del ejemplo del prompt ("tierra", "agua").

**Lectura:** el modo thinking hace al Analista de Qwen3 utilizable, pero caro. Sin thinking, Qwen3 no lo es con este prompt. Los registros completos están en `C:\gb\smoke\results_think*` (fuera del repo).
