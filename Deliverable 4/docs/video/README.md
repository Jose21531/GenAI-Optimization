# Video de la Entrega 4 · guion y apoyo visual

[← Volver a la entrega](../../README.md)

La pauta pide un video de **máximo 3 minutos** que muestre el sistema con el agente afinado corriendo sobre entradas reales, con los mensajes entre agentes visibles, y que compare el agente base con el afinado sobre la misma entrada.

## Qué se muestra

| Pantalla | Qué es | Dónde está |
|---|---|---|
| **Cuaderno, sección 2** | La corrida en vivo: el caso oftalmológico pasa por el sistema completo, una pasada con el Formulador afinado (celda 2b) y otra con el base (2c), con los modelos ya cargados en la celda 2a. Cada mensaje entre agentes aparece como una tarjeta apenas ocurre; la etiqueta naranja ★ marca el paso del agente afinado | [Deliverable_4.ipynb](../../Deliverable_4.ipynb) en Colab |
| **Cuaderno, sección 3** | Las respuestas lado a lado: Entregas 1 y 2 (archivadas), Formulador base, Formulador afinado y la referencia | mismo cuaderno |
| **Página de la entrega** | Pantalla principal con el diagrama y el resumen de toda la entrega; cada tarjeta abre una de las siete pantallas de detalle, que recorren el caso real y resaltan dónde actúa el fine-tuning. Se avanza con → y se vuelve al resumen con 1 | [sistema_visual.html](sistema_visual.html) ([ver en línea](https://htmlpreview.github.io/?https://github.com/Jose21531/GenAI-Optimization/blob/main/Deliverable%204/docs/video/sistema_visual.html)) |

## Cómo grabar

La sección 2 del cuaderno tiene tres celdas: **2a** carga los modelos (~2 min) y **2b** y **2c** hacen una pasada cada una, con el Formulador afinado y con el base. Cada pasada tarda unos 5 minutos con *thinking* (recomendado). Con `CONFIG_VIVO = 'thinking_off'` tarda 1,5 minutos, pero el Analista suele fallar el formato: en una prueba falló dos veces y la pasada terminó sin formulación.

1. **Antes de grabar:** abrir el cuaderno en Colab con una T4 y ejecutar todo hasta la sección 3 (1, 2a, 2b, 2c y 3). Así quedan los modelos cargados y las dos pasadas hechas.
2. Abrir la página de la entrega en otra pestaña, con zoom al 110–125 %.
3. **Grabando:** volver a ejecutar la celda **2b** (pasada con el Formulador afinado) para mostrarla en vivo. Mientras el Analista razona, explicar con la página.
4. Bajar por la salida ya corrida de **2c**, para que se vean los mensajes del Formulador base sobre el mismo enunciado.
5. Volver a ejecutar la **sección 3** (segundos): compara la pasada nueva de 2b con la de 2c.
6. Al editar, acelerar la espera del razonamiento (3–4 minutos) y dejar un texto en pantalla como "ejecución acelerada ×8". Las tarjetas clave van a velocidad normal.

Si una pasada sale mal, basta con volver a ejecutar su celda: no hay que recargar los modelos.

## Guion (versión editada, ~3:00)

| Tiempo | Pantalla | Qué decir |
|---|---|---|
| 0:00–0:25 | Página, pantalla principal (resumen) | "Nuestra tarea, desde la Entrega 1, es formular problemas de optimización. Este es nuestro sistema de tres agentes: Analista, Formulador y Verificador. Con solo prompting, Qwen2.5 omitía la estructura de los problemas, y ninguna estrategia de prompting lo corrigió: le faltaba conocimiento. Por eso afinamos el Formulador, marcado en naranja." |
| 0:25–0:40 | Cuaderno, celda 2b: se lanza la pasada | "Aquí corre el sistema en vivo en una T4, con el adapter descargado desde Hugging Face y su huella verificada, sobre el problema de los centros oftalmológicos." |
| 0:40–1:00 | Pantalla 3 (Analista) · luego la tarjeta del Analista | "El Analista, ahora Qwen3 con thinking, razona antes de responder y entrega los requisitos al Formulador. Aquí aparecen en la traza." |
| 1:00–1:15 | Pantalla 4 (Plan) · tarjeta del plan | "El Formulador primero escribe un plan de ecuaciones, y ese paso lo hace el modelo base, sin afinar. Esto va a importar." |
| 1:15–1:35 | Tarjeta ★ del Formulador afinado y tarjetas del Verificador | "Aquí actúa el agente afinado con el adapter QLoRA. Luego el Verificador revisa contra los requisitos y pide correcciones; como en todas las corridas, no acepta y se agota el presupuesto." |
| 1:35–1:55 | Salida ya corrida de la celda 2c | "Esta es la misma entrada con el Formulador base, sin adapter: mismo análisis del Analista, mismos mensajes, pero su borrador no asigna sectores a centros y multiplica variables." |
| 1:55–2:25 | Cuaderno, sección 3 · pantalla 5 (Fine-tuning) | "Lado a lado, base y afinado sobre la misma entrada. El afinado respeta el formato, asigna cada sector a un centro y fija dos centros; todavía le falta la población en el objetivo y el vínculo entre asignar y abrir." |
| 2:25–3:00 | Pantalla 8 (Resultados) o vuelta al resumen | "En los 15 problemas del benchmark, el thinking no mejora. Cambiar el Analista sí mejora el sistema de la Entrega 3, pero ningún sistema de agentes supera al Formulador afinado usado solo: el plan del modelo base lo contamina. El fine-tuning aporta; el resto del sistema lo diluye." |

## Si no hay GPU en Colab

La sección 3 del cuaderno funciona sin la sección 2: muestra la corrida publicada en [results/demo_colab/](../../results/demo_colab/). La demostración también corre en una GPU de 4 GB con los modelos en nf4:

```bash
cd "Deliverable 4/sistema"
python demo_video.py --out ../results/demo_vivo --runs afinado,base --precision nf4 --base-precision nf4
```
