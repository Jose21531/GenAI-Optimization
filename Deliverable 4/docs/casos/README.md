# Comparación caso a caso

Generado por `evaluacion/comparar_casos.py`. Notas FOM-5 v2 (0–5) con la regla "respuesta vacía = 0". La columna *igual al QLoRA* mide cuánto se parece el texto final de cada sistema de agentes a la respuesta del QLoRA de una llamada (1,00 = idéntico). El análisis está en [../analisis.md](../analisis.md).

| Caso | Control · prompt directo (E1) | 1 · QLoRA, una llamada (E2) | 2 · Tres agentes (E3) | 3 · Qwen3 sin thinking | 4 · Qwen3 con thinking | igual al QLoRA (E3 / off / on) |
|---|---:|---:|---:|---:|---:|---|
| [opt_01](opt_01.md) Plan de publicidad con cobertura de públicos | **4,85** | 3,67 | 0,00 | 1,00 | 2,18 | 0,45 / 0,44 / 0,62 |
| [opt_02](opt_02.md) Producción con horas extraordinarias | **1,30** | 0,00 | 0,00 | 0,00 | 0,00 | 0,16 / 0,28 / 0,25 |
| [opt_03](opt_03.md) Paquetes escolares con tres composiciones | **1,95** | 0,00 | 0,00 | 0,00 | 0,00 | 0,13 / 0,36 / 0,20 |
| [opt_04](opt_04.md) Distribución de fruta según calidad promedio | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,07 / 0,90 / 0,19 |
| [opt_05](opt_05.md) Dotación semanal con descansos consecutivos | 0,00 | **5,00** | 0,00 | 0,00 | 0,00 | 0,26 / 0,42 / 0,71 |
| [opt_06](opt_06.md) Dos alimentos y existencias compartidas | **2,60** | 1,45 | 0,80 | 2,35 | 0,00 | 0,98 / 0,43 / 0,00 |
| [opt_07](opt_07.md) Portafolio con desembolsos por año | 0,00 | 0,80 | 0,80 | 0,30 | **2,93** | 0,96 / 0,57 / 0,65 |
| [opt_08](opt_08.md) Asignación de jugadores a posiciones | 0,00 | 0,00 | 0,70 | **1,70** | 0,70 | 0,28 / 0,23 / 0,08 |
| [opt_09](opt_09.md) Desarrollo habitacional con cuota social | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,26 / 0,41 / 0,22 |
| [opt_10](opt_10.md) Selección de exploraciones con conflictos | 0,00 | **1,60** | 1,30 | **1,60** | 1,25 | 0,22 / 1,00 / 0,91 |
| [opt_11](opt_11.md) Programa académico con matrículas fijas | 0,00 | **1,98** | 1,10 | **1,98** | 0,90 | 0,98 / 1,00 / 0,26 |
| [opt_12](opt_12.md) Reducción de vertimientos en un río | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,26 / 0,57 / 0,27 |
| [opt_13](opt_13.md) Camino de inspección obligatoria | **2,93** | 1,80 | 1,54 | 2,25 | 1,80 | 0,41 / 0,08 / 0,63 |
| [opt_14](opt_14.md) Flujo máximo en una red de abastecimiento | 0,00 | **0,30** | 0,00 | **0,30** | **0,30** | 0,00 / 0,63 / 0,09 |
| [opt_15](opt_15.md) Envíos con dos plantas y centros de transbordo | 0,00 | 0,35 | **0,55** | **0,55** | 0,00 | 0,55 / 0,74 / 0,10 |
