# Entrega 4 · Formulador afinado con QLoRA dentro de un sistema de tres agentes

**[Abrir el cuaderno en Colab](https://colab.research.google.com/github/Jose21531/GenAI-Optimization/blob/main/Deliverable%204/Deliverable_4.ipynb)** · [Informe de una página (PDF)](informe/informe.pdf) · [Fuente LaTeX](informe/informe.tex) · [Pesos en Hugging Face](https://huggingface.co/sebastianmsl/qwen2.5-1.5b-formulador-lp-qlora) · [Video](https://drive.google.com/drive/folders/1M359YtVCZHlfftQCqXL95YfEljeaWHqg?usp=sharing) · [Página visual de la entrega](https://htmlpreview.github.io/?https://github.com/Jose21531/GenAI-Optimization/blob/main/Deliverable%204/docs/video/sistema_visual.html)

**Subpáginas:** [Por qué no mejora](docs/analisis.md) · [Comparación caso a caso](docs/casos/README.md) · [Diagramas](docs/diagrama.md) · [Guion del video](docs/video/README.md) · [Bitácora](docs/bitacora.md)

## Contenido

1. [Objetivo y continuidad](#1-objetivo-y-continuidad)
2. [Qué agente se afinó y por qué](#2-qué-agente-se-afinó-y-por-qué)
3. [Datos de entrenamiento](#3-datos-de-entrenamiento)
4. [Entrenamiento y curva de pérdida](#4-entrenamiento-y-curva-de-pérdida)
5. [El sistema y el experimento](#5-el-sistema-y-el-experimento)
6. [Resultados](#6-resultados)
7. [Por qué el sistema no supera al QLoRA solo](#7-por-qué-el-sistema-no-supera-al-qlora-solo)
8. [Casos de falla](#8-casos-de-falla)
9. [Demostración en vivo](#9-demostración-en-vivo)
10. [Archivos](#10-archivos)
11. [Reproducir el video y el experimento](#11-reproducir-el-video-y-el-experimento)

---

## 1. Objetivo y continuidad

La tarea es la misma desde la Entrega 1: recibir un problema de optimización escrito en español y entregar su **formulación** de programación lineal o entera (conjuntos, parámetros, variables, objetivo y restricciones), sin resolverla.

| Entrega | Qué se hizo | Resultado clave |
|---|---|---|
| 1 | Prompting directo y otras estrategias con Qwen2.5-1.5B-Instruct | El modelo omite la estructura del problema; el prompting no lo corrige |
| 2 | Fine-tuning QLoRA del modelo con 1050 pares enunciado–formulación | Sube de 0,588 a 0,802/5 en 30 problemas, y de 0,65 a 3,85/5 en el caso oftalmológico |
| 3 | Sistema de tres agentes: Analista, Formulador y Verificador | No supera al QLoRA usado solo |
| **4** | **El sistema de la Entrega 3 con el Formulador afinado y un Analista con modo *thinking*** | **Mejora a la Entrega 3, pero sigue sin superar al QLoRA solo** |

Esta entrega toma el sistema de la Entrega 3 y le pone un agente afinado: el **Formulador**, con el adapter QLoRA de la Entrega 2. Por indicación del profesor **no se reentrenó** y se probó el modo *thinking* en el Analista.

## 2. Qué agente se afinó y por qué

**El Formulador**, el agente que traduce el análisis a variables, objetivo y restricciones. Ahí se origina la falla diagnosticada en la Entrega 1.

**La falla.** En el problema de los centros oftalmológicos (elegir 2 de 3 lugares y asignar 5 sectores minimizando la distancia ponderada por población), Qwen2.5-1.5B omitió la variable de apertura $y_i$, el vínculo $x_{ij}\le y_i$ y la cardinalidad $\sum_i y_i = 2$.

**Por qué fine-tuning y no más prompting.** En la Entrega 1 se probaron cuatro estrategias de prompting y todas quedaron bajo el prompt directo (1,65/5):

| Estrategia | FOM-5 /5 |
|---|---:|
| Prompt directo | 1,65 |
| Mejor de 10 muestras | 1,50 |
| Cadena de razonamiento (CoT) | 1,35 |
| Descomposición en tres pasos | 1,00 |
| Verificador en Python con corrección | 0,80 |

Ninguna de las 10 muestras tenía la estructura correcta, y el modelo no corregía los errores que se le señalaban. Al modelo le faltaba **conocimiento** (cómo se formula un problema de localización), no instrucciones. El QLoRA de la Entrega 2 lo aportó: en ese caso la nota subió de 0,65 a 3,85/5.

**Por qué solo en el Formulador.** En la Entrega 3 el adapter quedó solo en el paso de redacción del Formulador. Al probarlo en los otros roles, el Analista respondía con la plantilla de formulación en vez del JSON pedido, y el Verificador pasó de 1 a 6 respuestas con formato inválido en 8 casos de desarrollo.

**Los pesos.** Son los de la Entrega 2, publicados en [Hugging Face](https://huggingface.co/sebastianmsl/qwen2.5-1.5b-formulador-lp-qlora) (revisión `85719584b6bdcc6fc2efe57646d6a75003918182`). Su huella SHA-256 es idéntica a la del archivo de la Entrega 2, y el sistema la verifica cada vez que los descarga.

## 3. Datos de entrenamiento

El adapter se entrenó con **1050 pares enunciado–formulación** en español, construidos por el grupo a partir de ejercicios del curso de Optimización. Son 50 familias de problemas (transporte, flujo, asignación, localización, *scheduling*, dieta, entre otras) con 21 variantes cada una: 315 problemas lineales y 735 enteros mixtos.

Para cada familia, un modelo mayor, **ChatGPT (GPT-5.6)**, escribió una formulación canónica. Las variantes cambian los datos, los nombres y la frase inicial del enunciado, y conservan esa formulación. Por eso el corpus es un **destilado**: el modelo grande escribe las respuestas y el pequeño aprende su estructura y su formato.

Como cada familia tiene una sola formulación, hay 50 respuestas distintas, y el grupo **las revisó todas a mano**: 38 se aprobaron tal cual y 12 se corrigieron, 3 de ellas por errores de fondo ([revisión](datos/revision_manual.csv), [formulaciones](datos/formulaciones_canonicas.md)).

**Separación de la evaluación.** Se comparó cada enunciado de evaluación con los 1050 de entrenamiento, contando las secuencias de tres palabras seguidas que comparten (índice de Jaccard). El par más parecido comparte apenas un 3,6 % con los problemas del benchmark, un 5,1 % con los casos de desarrollo y un 0,8 % con el caso oftalmológico ([detalle](datos/separacion.json)).

## 4. Entrenamiento y curva de pérdida

QLoRA sobre Qwen2.5-1.5B-Instruct (revisión `989aa79`), con el modelo base cuantizado en nf4.

| | |
|---|---|
| Adapter | r = 16, α = 32, dropout 0,05, en las 7 proyecciones |
| Optimización | lr 2·10⁻⁴ con coseno y 5 % de calentamiento; lote 1 × 8; 1 época (131 pasos); `paged_adamw_8bit`; fp16; 1024 tokens; semilla 42 |
| Hardware y tiempo | GPU T4 de 16 GB (Colab) · 9,04 GiB de memoria pico · 982 s |
| Script | [entrenamiento/train_qlora.py](entrenamiento/train_qlora.py) |

<p align="center"><img src="entrenamiento/repeticion/curva_perdida.png" width="560" alt="Curva de pérdida"></p>

**Qué muestra la curva.**
- El entrenamiento original solo guardó la pérdida media, así que se repitió con la misma configuración, datos y semilla para registrar la curva. La media coincide: 0,1053 frente a 0,1054.
- La pérdida (azul) baja de 0,94 a 0,23 en 20 pasos y queda bajo 0,01 en el paso 60, antes de media época. Termina en 0,001. La línea naranja es la tasa de aprendizaje, que sube durante el calentamiento y luego decae.
- Aprende tan rápido porque las 21 variantes de cada familia comparten la misma respuesta: la segunda mitad del entrenamiento casi no aporta.
- Una pérdida tan baja indica que el modelo memorizó el formato y las 50 formulaciones, no que sepa formular problemas nuevos. Eso lo mide la evaluación externa (sección 6).

## 5. El sistema y el experimento

```mermaid
flowchart LR
    E["Enunciado<br/>(sin referencia)"] --> A
    A["<b>Analista</b><br/>Qwen3-1.7B<br/>thinking on / off"] -->|"requisitos U1…Un"| FP
    subgraph F["Formulador · agente afinado"]
        FP["1 · Plan de ecuaciones<br/>Qwen2.5 <b>sin</b> adapter"] --> FC
        FC["2 · Redacción<br/>Qwen2.5 + <b>QLoRA</b>"]
    end
    FC -->|borrador| V["<b>Verificador</b><br/>Qwen2.5 base<br/>+ audit_model"]
    V -->|"revisión (máx. 1)"| FP
    V -->|"acepta o se agota el presupuesto"| R["Formulación final<br/>+ traza"]
    classDef ft fill:#1F7A5A,color:#fff,stroke:#E08A2C,stroke-width:3px
    classDef exp fill:#7A3E8E,color:#fff
    classDef base fill:#1B3A5C,color:#fff
    classDef warn fill:#fff4e5,color:#1b1f23,stroke:#E08A2C,stroke-dasharray:4 3
    class FC ft
    class A exp
    class V base
    class FP warn
```

- **Agente afinado (verde, borde naranja):** el paso de redacción del Formulador usa el adapter QLoRA.
- **Experimento (morado):** Qwen2.5 no tiene modo de razonamiento, así que el Analista pasa a Qwen3-1.7B y se compara con *thinking* encendido y apagado, con el mismo prompt. El razonamiento tiene un tope de 4096 tokens y queda guardado en la traza.
- **Paso marcado con borde punteado:** el plan del Formulador lo escribe el modelo base. La sección 7 muestra que ahí se originan muchos errores.

Cada agente tiene su prompt versionado en [sistema/prompts/](sistema/prompts/). Más vistas en [Diagramas](docs/diagrama.md).

## 6. Resultados

Se usó la misma evaluación de la Entrega 3: el juez FOM-5 v2 (Qwen3-14B con la formulación de referencia), sobre los mismos 15 problemas del benchmark (`opt_01`–`opt_15`). Las diferencias se calculan pareando por problema. El sistema se congeló con el tag `v4-freeze` antes de medir.

| Sistema · mismos 15 problemas | Media FOM-5 (0–5) | Δ frente a QLoRA | Δ frente a Entrega 3 |
|---|---:|---:|---:|
| Control · prompt directo (Entrega 1) | 0,909 | −0,221 | +0,456 |
| 1 · QLoRA solo, una llamada (Entrega 2) | **1,130** | referencia | +0,677 |
| 2 · Tres agentes (Entrega 3)\* | 0,453 | −0,677 | referencia |
| 3 · Analista Qwen3 sin thinking | 0,802 | −0,328 | **+0,349** |
| 4 · Analista Qwen3 con thinking | 0,671 | −0,459 | +0,218 |

> **Conclusión.** Cambiar el Analista mejora el sistema de la Entrega 3 (+0,349, IC 95 % [0,093; 0,634], la única diferencia cuyo intervalo excluye 0), pero **ningún sistema de agentes supera al Formulador afinado usado solo, en una llamada**.

### El modo thinking

| Analista Qwen3 | con thinking | sin thinking |
|---|---:|---:|
| Análisis válido al primer intento | 10/15 | 1/15 |
| Análisis válido tras el reintento | 14/15 | 15/15 |
| Tiempo del Analista (mediana por caso) | 214 s | 18 s |
| Tiempo total por caso | 4,9 min | 1,5 min |

**El thinking no mejora el sistema.** Con thinking la media baja 0,131 (IC 95 % [−0,639; 0,421]; mejora en 2 problemas, empata en 7 y empeora en 6). Casi toda esa baja viene de un solo problema, `opt_06`, donde con thinking no hubo formulación (0 frente a 2,35). Si se excluye, la diferencia es +0,03, es decir, nula.

Razonar hace que el Analista acierte al primer intento, pero sin thinking el reintento ya corregía ese fallo, y un análisis mejor no llega a la formulación final. Además, triplica el tiempo.

### \*Corrección del juez

Al revisar las notas se vio que, cuando el sistema no entrega ninguna formulación, el juez evalúa la referencia que recibe como si fuera la respuesta y le pone nota alta: 4,3 en `opt_14` de la Entrega 3 y 3,85 en `opt_06` con thinking. Se fijó la regla de que **una respuesta vacía vale 0**, aplicada a todos los sistemas. Sin esa corrección, la Entrega 3 daba 0,739 y la fila 4, 0,928. Los juicios originales no se modifican: [summary.json](results/evaluation/summary.json) guarda las medias corregidas y sin corregir.

## 7. Por qué el sistema no supera al QLoRA solo

El análisis completo, con ejemplos, está en **[Por qué no mejora](docs/analisis.md)**, y cada problema tiene su página en la **[comparación caso a caso](docs/casos/README.md)**. En resumen:

1. **El plan del modelo base contamina al Formulador afinado.** Antes de redactar, el Formulador recibe un plan de ecuaciones escrito por Qwen2.5 *sin* adapter, con la orden de incluirlo. Si lo sigue, hereda sus errores: en `opt_05` el QLoRA solo obtiene 5,00 y los tres sistemas, 0. La ablación `no_plan` de la Entrega 3 apunta a lo mismo.
2. **Si ignora el plan, repite la respuesta de una llamada.** En `opt_10` y `opt_11` sin thinking, el texto final es idéntico al del QLoRA solo.
3. **El Verificador base nunca acepta.** Todas las corridas terminan por presupuesto agotado o por formato inválido.
4. **El thinking mejora el análisis, no la formulación.**

El afinamiento aporta, pero el resto del sistema lo diluye.

## 8. Casos de falla

**1. `opt_06` con thinking: el sistema se rompe.** [Página del caso](docs/casos/opt_06.md) · [traza](results/official/thinking_on/traces/official-thinking_on-opt_06-160262ee.jsonl)

El Analista razona 2971 tokens y escribe 11 requisitos bien citados, pero omite el `]` que cierra la lista. El JSON no valida, el reintento repite el mismo error y el caso termina sin formulación. Razonar mejora el contenido, no la sintaxis.

**2. `opt_05`: el agente afinado empeora dentro del sistema.** [Página del caso](docs/casos/opt_05.md) · trazas `results/official/*/traces/official-*-opt_05-*.jsonl`

Usado solo, el Formulador afinado escribe la formulación correcta (5,00). Dentro del sistema recibe primero el plan del modelo base, con variables binarias por día y coberturas mal planteadas, lo sigue y obtiene 0 en los tres sistemas ([detalle](docs/analisis.md#2-el-plan-del-formulador-base-contamina-al-formulador-afinado)).

## 9. Demostración en vivo

La sección 2 del [cuaderno](Deliverable_4.ipynb) pasa el enunciado de los centros oftalmológicos **dos veces** por el sistema completo: primero con el Formulador afinado y luego con el base. Los modelos se cargan una vez en una celda aparte, así que cada pasada se puede correr y repetir por separado. El Analista entrega el mismo análisis en ambas corridas, así que la única diferencia es el adapter.

Mientras corre, cada mensaje entre agentes aparece como una tarjeta apenas el agente lo escribe en la traza: los requisitos del Analista, el plan, el borrador y las observaciones del Verificador. La etiqueta naranja ★ marca el paso donde actúa el agente afinado. Al final, la sección 3 pone lado a lado las respuestas de las Entregas 1 y 2, del Formulador base, del afinado y la referencia.

Resultado de la corrida publicada ([results/demo_colab/](results/demo_colab/), T4 en fp16):

| Elemento de la formulación esperada | Formulador base | Formulador afinado |
|---|:---:|:---:|
| Formato de la Entrega 2 | ✗ | ✓ |
| Variable de asignación sector → centro | ✗ | ✓ |
| Exactamente 2 centros | ✓ | ✓ |
| Cada sector asignado a un centro | ✗ | ✓ |
| Población en el objetivo y vínculo $y_{ij} \le x_i$ | ✗ | ✗ |

La [página visual de la entrega](https://htmlpreview.github.io/?https://github.com/Jose21531/GenAI-Optimization/blob/main/Deliverable%204/docs/video/sistema_visual.html) resume la entrega en una pantalla con el diagrama, y cada tarjeta abre el detalle: el caso paso a paso, dónde actúa el fine-tuning, los datos, la curva y los resultados. El [guion del video](docs/video/README.md) indica qué mostrar y qué decir.

## 10. Archivos

**Para leer**

| Ruta | Contenido |
|---|---|
| [informe/informe.pdf](informe/informe.pdf) | Informe de una página |
| [docs/analisis.md](docs/analisis.md) · [docs/casos/](docs/casos/README.md) | Por qué no mejora y comparación caso a caso |
| [docs/diagrama.md](docs/diagrama.md) · [docs/video/](docs/video/README.md) | Diagramas, guion y apoyo visual del video |
| [docs/bitacora.md](docs/bitacora.md) | Decisiones y cambios con fecha |

**Para ejecutar**

| Ruta | Contenido |
|---|---|
| [Deliverable_4.ipynb](Deliverable_4.ipynb) | Cuaderno principal: demostración en vivo, contraste, los 15 problemas y el juez |
| [sistema/](sistema/) | Sistema de la Entrega 3 con el enrutador por rol, el Analista Qwen3 y la demostración (`demo_video.py`, `en_vivo.py`). Un prompt por archivo en `sistema/prompts/` |
| [entrenamiento/](entrenamiento/) | Script de entrenamiento, repetición con la curva y evidencia del entrenamiento original |
| [evaluacion/](evaluacion/) | Juez, comparaciones pareadas y generador de la comparación caso a caso |
| [colab/](colab/) | Cuadernos auxiliares: `01` curva de pérdida, `02` corridas del sistema repartidas entre cuentas, `03` juez |
| [hf/](hf/) | Publicación del adapter en Hugging Face y ficha del modelo |

**Datos y resultados**

| Ruta | Contenido |
|---|---|
| [datos/](datos/) | Corpus de entrenamiento, revisión manual y separación de la evaluación |
| [results/official/](results/official/) | 15 problemas × thinking on/off: salidas, trazas e identidad de cada corrida |
| [results/evaluation/](results/evaluation/) | Juicios, notas y resumen |
| [results/demo_colab/](results/demo_colab/) | Corrida de la demostración en T4. `results/demo_local/` es la misma demostración en una GPU de 4 GB con los modelos en nf4 |

## 11. Reproducir el video y el experimento

1. Abre el [cuaderno en Colab](https://colab.research.google.com/github/Jose21531/GenAI-Optimization/blob/main/Deliverable%204/Deliverable_4.ipynb) y elige una GPU T4 (*Entorno de ejecución → Cambiar tipo de entorno de ejecución*).
2. *Entorno de ejecución → Ejecutar todo*. Si después de instalar Colab pide reiniciar, reinicia y vuelve a *Ejecutar todo*.
3. La **sección 2** es lo que muestra el video. La celda 2a descarga el adapter desde Hugging Face, verifica su huella y carga los modelos (~2 min). Las celdas 2b y 2c pasan el caso oftalmológico por el sistema con el Formulador afinado y con el base, mostrando los mensajes en vivo (~5 min cada una con thinking).
4. La **sección 3** compara las respuestas con las de las Entregas 1 y 2 y con la referencia.
5. Para repetir el experimento completo, cambia `RUN_ALL = True` en la sección 4 (elige `CONFIG`) y luego `RUN_JUDGE = True` en la sección 5.

Sin GPU, las pruebas y los análisis corren en cualquier computador:

```bash
python -m unittest discover -s "Deliverable 4/sistema/tests"
python "Deliverable 4/datos/analizar_corpus.py"
python "Deliverable 4/entrenamiento/graficar_curva.py"
```
