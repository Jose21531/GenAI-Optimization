# GenAI-Optimization

**Formulación automática de modelos de optimización a partir de enunciados en lenguaje natural, con un modelo de lenguaje pequeño.**

Proyecto semestral de Inteligencia Artificial Generativa (580694), Universidad de Concepción · Grupo 1: Rayen Muñoz, Isidora Rivera, Sebastián Soto y José Luis Erices.

## De qué trata

Muchos problemas de planificación (dónde abrir instalaciones, cómo asignar recursos, cuánto producir, qué rutas usar) se modelan con programación lineal y lineal entera. **Formularlos** exige traducir el enunciado a conjuntos, parámetros, variables, función objetivo y restricciones coherentes entre sí. Un índice mal puesto o una restricción olvidada puede cambiar las decisiones admisibles.

Este proyecto estudia si un modelo de lenguaje **pequeño y abierto**, ejecutable en una GPU T4 de Google Colab, puede producir un **borrador de formulación paramétrica y verificable**. La revisión matemática sigue siendo parte del procedimiento.

- **Entrada:** el enunciado de un problema de optimización lineal o lineal entera, en español y de nivel universitario.
- **Salida:** conjuntos, parámetros, variables con sus dominios, función objetivo y restricciones, escritos con índices coherentes.
- **Modelo:** Qwen2.5-1.5B-Instruct (1.500 millones de parámetros).

## Entregas

| Entrega | Qué contiene | Informe | Código |
|---|---|---|---|
| [Deliverable 1](Deliverable%201/) | Definición de la tarea, comparación de tres modelos candidatos y diagnóstico de por qué fallan con prompting directo. | [PDF](Deliverable%201/Grupo1_GenAI.pdf) | [Notebook](Deliverable%201/Deliverable_1.ipynb) |
| [Deliverable 2](Deliverable%202/) | Intervención con fine-tuning QLoRA, comparación contra el baseline en 30 problemas, caso de falla y demostración. | [PDF](Deliverable%202/informe.pdf) · [LaTeX](Deliverable%202/informe.tex) · [Video](https://drive.google.com/drive/folders/1NwKmSSmr4_v8Gd-W1X92eswox6rcSRxV) | [Notebook](Deliverable%202/Deliverable_2.ipynb) · [Abrir en Colab](https://colab.research.google.com/github/Jose21531/GenAI-Optimization/blob/main/Deliverable%202/Deliverable_2.ipynb) |
| [Deliverable 4](Deliverable%204/) | Formulador afinado (adapter QLoRA publicado en Hugging Face) dentro del sistema de tres agentes; experimento del Analista en Qwen3-1.7B con thinking encendido y apagado; datos, curva de pérdida y caso de falla documentados. | [PDF](Deliverable%204/informe/informe.pdf) · [LaTeX](Deliverable%204/informe/informe.tex) · [Video](https://drive.google.com/drive/folders/1M359YtVCZHlfftQCqXL95YfEljeaWHqg?usp=sharing) | [Notebook](https://colab.research.google.com/github/Jose21531/GenAI-Optimization/blob/main/Deliverable%204/Deliverable_4.ipynb) · [Pesos en Hugging Face](https://huggingface.co/sebastianmsl/qwen2.5-1.5b-formulador-lp-qlora) · [Página de la entrega](Deliverable%204/README.md) |
| [Deliverable 3](Deliverable%203/) | Sistema de Analista, Formulador y Verificador; cinco variantes medidas sobre los mismos 15 casos, con resultados y trazas reproducibles. | [PDF](Deliverable%203/informe/informe.pdf) · [LaTeX](Deliverable%203/informe/informe.tex) · [Video](https://drive.google.com/drive/folders/1M359YtVCZHlfftQCqXL95YfEljeaWHqg?usp=sharing) | [Cuaderno](Deliverable%203/Deliverable_3.ipynb) · [Abrir en Colab](https://colab.research.google.com/github/Jose21531/GenAI-Optimization/blob/main/Deliverable%203/Deliverable_3.ipynb) · [Guía](Deliverable%203/README.md) |

## Resultado actual en una línea

En 30 problemas de distintos tipos (producción, redes, localización, rutas, secuenciación…), el ajuste con QLoRA cambió el puntaje medio de **0,5884 a 0,8024 sobre 5** y redujo los casos con puntaje cero de 21 a 12. El intervalo bootstrap del cambio incluye cero y 8 casos empeoraron. El detalle, los límites y la forma de reproducirlo están en el [README de la Entrega 2](Deliverable%202/README.md).

En la Entrega 3, sobre los primeros 15 casos, el sistema completo de tres agentes obtuvo **0,739/5** frente a **1,130/5** de QLoRA archivado; no se demostró una mejora. Las ablaciones, los 75 juicios y las limitaciones están en la [guía de la Entrega 3](Deliverable%203/README.md).

En la Entrega 4, el Formulador sigue afinado y el Analista pasa a Qwen3-1.7B:
- **Sin thinking:** 0,802/5.
- **Con thinking:** 0,671/5.
- **Efecto del thinking:** no hay mejora; el IC incluye 0 y el thinking triplica el tiempo.
- **Ningún sistema de agentes supera al QLoRA de una llamada** (1,130).

**Fe de erratas:** el juez puntuaba la referencia cuando la respuesta llegaba vacía. Con la regla "vacía = 0", la media de la Entrega 3 `full` es **0,453**, no 0,739. El detalle está en la [guía de la Entrega 4](Deliverable%204/README.md).
