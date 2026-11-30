# Video de la Entrega 4 · guion y apoyo visual

[← Volver a la entrega](../../README.md)

La pauta pide un video de **máximo 3 minutos** que muestre el sistema con el agente afinado corriendo sobre entradas reales, con los mensajes entre agentes visibles, y que compare el agente base con el afinado sobre la misma entrada.

## Qué se muestra

| Pantalla | Qué es | Dónde está |
|---|---|---|
| **Cuaderno, sección 2** | La corrida en vivo: el caso oftalmológico pasa por el sistema completo, una pasada con el Formulador afinado (celda 2b) y otra con el base (2c), con los modelos ya cargados en la celda 2a. Cada mensaje entre agentes aparece como una tarjeta apenas ocurre; la etiqueta naranja ★ marca el paso del agente afinado | [Deliverable_4.ipynb](../../Deliverable_4.ipynb) en Colab |
| **Cuaderno, sección 3** | Las respuestas lado a lado: Entregas 1 y 2 (archivadas), Formulador base, Formulador afinado y la referencia | mismo cuaderno |
| **Apoyo visual** | Siete pantallas que recorren el mismo caso y resaltan dónde actúa el fine-tuning. Se avanza con → o con los botones | [sistema_visual.html](sistema_visual.html) ([ver en línea](https://htmlpreview.github.io/?https://github.com/Jose21531/GenAI-Optimization/blob/main/Deliverable%204/docs/video/sistema_visual.html)) |

## Cómo grabar

La sección 2 del cuaderno tiene tres celdas: **2a** carga los modelos (~2 min) y **2b** y **2c** hacen una pasada cada una, con el Formulador afinado y con el base. Cada pasada tarda unos 5 minutos con *thinking* (recomendado). Con `CONFIG_VIVO = 'thinking_off'` tarda 1,5 minutos, pero el Analista suele fallar el formato: en una prueba falló dos veces y la pasada terminó sin formulación.

1. **Antes de grabar:** abrir el cuaderno en Colab con una T4, correr la sección 1 y la celda 2a. Así los modelos quedan cargados y no aparecen en el video.
2. Abrir el apoyo visual en otra pestaña, con zoom al 110–125 %.
3. Empezar a grabar (Win + Alt + R, OBS o Loom) y lanzar la celda 2b; al terminar, la 2c y luego la sección 3.
4. Mientras el Analista razona, cambiar al apoyo visual y explicar. Volver al cuaderno cuando aparezcan tarjetas nuevas.
5. Al editar, acelerar las esperas (el razonamiento del Analista, unos 3–4 minutos por pasada) y dejar un texto en pantalla como "ejecución acelerada ×8". Las tarjetas clave van a velocidad normal.

Si una pasada sale mal, basta con volver a ejecutar su celda: no hay que recargar los modelos.

## Guion (versión editada, ~3:00)

| Tiempo | Pantalla | Qué decir |
|---|---|---|
| 0:00–0:20 | Apoyo visual, pantalla 1 | "Nuestra tarea, desde la Entrega 1, es formular problemas de optimización. Con solo prompting, Qwen2.5 omitía la estructura de este problema de centros oftalmológicos, y ninguna estrategia de prompting lo corrigió: le faltaba conocimiento. Por eso afinamos el Formulador." |
| 0:20–0:35 | Cuaderno, celda 2b: se lanza la pasada | "Este es el sistema de la Entrega 3 corriendo en vivo en una T4, con el adapter descargado desde Hugging Face y su huella verificada. Vamos a pasar el mismo enunciado dos veces: con el Formulador afinado y con el base." |
| 0:35–0:55 | Apoyo visual, pantalla 2 · luego la tarjeta del Analista | "El Analista, ahora Qwen3 con thinking, razona antes de responder y entrega los requisitos al Formulador. Aquí aparecen en la traza." |
| 0:55–1:15 | Apoyo visual, pantalla 3 · tarjeta del plan | "El Formulador primero escribe un plan de ecuaciones, y ese paso lo hace el modelo base, sin afinar. Esto va a importar." |
| 1:15–1:45 | Tarjeta ★ del Formulador afinado · apoyo visual, pantalla 4 | "Aquí actúa el agente afinado: con el adapter QLoRA respeta el formato, abre centros con x, asigna sectores con y, exige exactamente dos centros y asigna cada sector una vez. El base, con el mismo análisis, no asigna sectores y multiplica variables." |
| 1:45–2:05 | Tarjetas del Verificador | "El Verificador revisa contra los requisitos, pide correcciones y, como en todas las corridas, no acepta: se agota el presupuesto." |
| 2:05–2:30 | Cuaderno, sección 3 | "Lado a lado: la Entrega 1, el QLoRA solo de la Entrega 2, el Formulador base y el afinado. Al afinado todavía le falta la población en el objetivo y el vínculo entre asignar y abrir." |
| 2:30–3:00 | Apoyo visual, pantalla 7 | "En los 15 problemas del benchmark, el thinking no mejora. Cambiar el Analista sí mejora el sistema de la Entrega 3, pero ningún sistema de agentes supera al Formulador afinado usado solo: el plan del modelo base lo contamina. El fine-tuning aporta; el resto del sistema lo diluye." |

## Si no hay GPU en Colab

La sección 3 del cuaderno funciona sin la sección 2: muestra la corrida publicada en [results/demo_colab/](../../results/demo_colab/). La demostración también corre en una GPU de 4 GB con los modelos en nf4:

```bash
cd "Deliverable 4/sistema"
python demo_video.py --out ../results/demo_vivo --runs afinado,base --precision nf4 --base-precision nf4
```
