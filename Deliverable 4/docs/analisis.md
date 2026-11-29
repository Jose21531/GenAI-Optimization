# Por qué el sistema de agentes no supera al QLoRA

Análisis de los 15 casos oficiales (`opt_01`–`opt_15`). Las notas son FOM-5 v2 (0–5) con la regla "respuesta vacía = 0". Cada caso tiene su página en [casos/](casos/README.md), con el enunciado, la referencia, el análisis del Analista, el plan del Formulador y las cinco respuestas finales, junto con los errores que señaló el juez.

| Sistema | Media | Mejor nota en |
|---|---:|---|
| Control · prompt directo (E1) | 0,909 | 5 casos |
| 1 · QLoRA, una llamada (E2) | **1,130** | 4 casos |
| 2 · Tres agentes, Analista Qwen2.5 (E3) | 0,453 | 1 caso |
| 3 · Analista Qwen3 sin thinking | 0,802 | 5 casos |
| 4 · Analista Qwen3 con thinking | 0,671 | 2 casos |

*Los empates cuentan para cada sistema empatado.* Los 15 casos se reparten así:
- **Tres no los resuelve ningún sistema:** `opt_04`, `opt_09` y `opt_12` quedan en 0 en todos.
- **Cinco los gana el prompt directo:** problemas pequeños, que escribe con los números a la vista.
- **Cuatro los gana o empata el QLoRA solo:** `opt_05`, `opt_10`, `opt_11` y `opt_14`.
- **Tres los ganan solo sistemas de agentes:** `opt_07` (con thinking), `opt_08` (sin thinking) y `opt_15` (sin thinking, empatado con la E3).

## 1. El thinking mejora el análisis, pero no la formulación

| Analista Qwen3 | con thinking | sin thinking |
|---|---:|---:|
| Análisis válido al primer intento | 10/15 | 1/15 |
| Análisis válido tras el reintento | 14/15 | 15/15 |
| Requisitos entregados (mediana) | 9 | 8 |
| Tiempo del Analista (mediana por caso) | 214 s | 18 s |
| Nota final media | 0,671 | 0,802 |

- **Sin thinking**, el primer intento casi siempre devuelve el molde vacío del JSON. Al reintentar, con el error a la vista, el Analista lo corrige: el reintento del orquestador ya resolvía el problema que el thinking ataca.
- **Con thinking**, los requisitos son más precisos (ver [`opt_05`](casos/opt_05.md) y [`opt_07`](casos/opt_07.md)). Pero esa precisión **no llega a la respuesta**: con frente a sin thinking, la diferencia es Δ = −0,131, con IC 95 % [−0,639; 0,421]. Mejora 2 casos, empata 7 y empeora 6. Sin `opt_06`, la diferencia es Δ ≈ +0,03.
- **Ejemplo positivo, [`opt_07`](casos/opt_07.md)** (0,30 → 2,93). Con el análisis razonado, el Formulador separa el beneficio $v_p$ del desembolso anual $c_{tp}$ y escribe bien el objetivo y los presupuestos por año. Aun así, fusiona "C implica A" y "B excluye D" en una sola desigualdad sin sentido.
- **Ejemplo negativo, [`opt_06`](casos/opt_06.md)** (2,35 → 0). Es el caso de falla: el Analista razona 2971 tokens, escribe 11 requisitos bien citados y olvida un solo `]`. El JSON queda inválido dos veces y el caso termina sin formulación.

## 2. El plan del Formulador base contamina al Formulador afinado

Este es el hallazgo principal. Dentro del sistema, el Formulador afinado **no recibe el enunciado solo**, como en su entrenamiento. Primero, el mismo Qwen2.5 **sin adapter** escribe un plan de "ecuaciones planificadas" a partir del análisis. Después, el Formulador con adapter recibe ese plan con la orden *"inclúyelas todas en las restricciones o en el objetivo"*, seguido del enunciado.

El plan lo escribe el modelo que el ajuste vino a corregir, y suele traer exactamente los errores estructurales diagnosticados en la Entrega 1.

**[`opt_05`](casos/opt_05.md), dotación semanal: el QLoRA solo obtiene 5,00; los tres sistemas, 0.**
- El QLoRA de una llamada escribe la formulación canónica de la familia de turnos: $x_k\in\mathbb Z_{\ge0}$, $a_{dk}$ y $\sum_k a_{dk}x_k\ge m_d$.
- En el sistema, el plan base propone $14 \le V_1 \le 18$, $\sum V_i = 45$ o $x_D\in\{0,1\}$. El Formulador afinado lo obedece y entrega variables binarias por día.
- Da igual que el Analista haya razonado bien: el plan se escribe con el modelo base.

**Evidencia de la Entrega 3.** La ablación `no_plan`, que quita ese plan, obtiene 0,812 frente a 0,453 de `full` (medias corregidas). Ahí, quitar contexto mejoró al sistema.

El adapter se entrenó con pares *enunciado → formulación*. Un prompt con un plan erróneo delante es una entrada fuera de su distribución, y el modelo ajustado pierde parte de lo que aprendió.

## 3. Cuando el adapter ignora el contexto, repite su respuesta de una llamada

En varios casos, el texto final del sistema es **idéntico o casi idéntico** al del QLoRA solo. La columna "igual al QLoRA" del [índice](casos/README.md) lo mide:
- **Sin thinking:** [`opt_10`](casos/opt_10.md) y [`opt_11`](casos/opt_11.md), idénticos (1,00); [`opt_04`](casos/opt_04.md), 0,90.
- **E3:** [`opt_06`](casos/opt_06.md), [`opt_07`](casos/opt_07.md) y [`opt_11`](casos/opt_11.md), entre 0,96 y 0,98.

En esos casos, el adapter vuelve a la plantilla que memorizó para la familia (la curva de pérdida cae cerca de 0, ver el informe) y la nota es la del QLoRA. Es decir:
- Cuando el adapter **sigue** el contexto del sistema, el plan base lo arrastra al error.
- Cuando lo **ignora**, el sistema no aporta nada sobre el QLoRA solo.

Por eso ningún sistema de agentes lo supera.

## 4. El Verificador no cierra el ciclo

El Verificador sigue siendo Qwen2.5 base, igual que en la Entrega 3, y **nunca acepta**.
- En todas las corridas responde con títulos y viñetas en lugar de la línea `ACCION:`. Por eso los 30 casos terminan en `fallo_formato` o `presupuesto_agotado`, y el juez puntúa el último borrador.
- Cuando sí pide una revisión, puede empeorar el texto. En [`opt_11`](casos/opt_11.md), la versión de la E3 es la del QLoRA más una restricción $\sum_u y_u = 1$, que contradice el límite de "como máximo dos universidades".

## 5. Dónde gana el prompt directo

En [`opt_01`](casos/opt_01.md), [`opt_02`](casos/opt_02.md), [`opt_03`](casos/opt_03.md), [`opt_06`](casos/opt_06.md) y [`opt_13`](casos/opt_13.md), el modelo base sin ajuste obtiene la mejor nota.
- **Por qué:** son problemas pequeños, y el modelo escribe el modelo con los números concretos ($4x_1+7x_2+5x_3\ge 60$…), así que no tiene que construir índices.
- **Qué pasa con el QLoRA:** escribe siempre en forma paramétrica, como en su corpus, y a veces omite una familia de restricciones. En `opt_01` falta el máximo de inserciones por medio: 3,67 frente a 4,85.
- **En los problemas estructurales es al revés:** turnos, localización o selección con matrícula fija, que son los de la falla de la Entrega 1. Ahí el prompt directo saca 0 y el QLoRA es el único que acierta ([`opt_05`](casos/opt_05.md): 0 frente a 5,00).

## 6. Conclusión

| Pregunta | Respuesta |
|---|---|
| ¿El thinking en el Analista mejora el sistema? | No. Mejora el análisis (10/15 frente a 1/15 al primer intento), pero no la formulación (Δ −0,13, IC con 0), triplica el tiempo y puede perder un caso por sintaxis. |
| ¿Cambiar el Analista a Qwen3 ayuda? | Sí, frente a la E3: +0,349, IC [0,093; 0,634]. Es la única diferencia cuyo IC excluye 0. |
| ¿Por qué ningún sistema supera al QLoRA solo? | Porque el Formulador afinado recibe un plan escrito por el modelo base. Si lo sigue, hereda sus errores; si lo ignora, repite su respuesta de una llamada. |
| ¿Qué aportó el fine-tuning que el prompting no? | La estructura de las familias difíciles: `opt_05` (5,00 frente a 0 del prompt directo) y el caso oftalmológico (0,65 → 3,85). |

## 7. Qué haríamos después

1. **Quitar el plan del modelo base, o generarlo con el adapter encendido.** La E3 ya mostró que `no_plan` mejora.
2. **Afinar el Formulador con el formato que recibe en el sistema** (análisis + enunciado → formulación), no solo con el enunciado.
3. **Decodificación restringida a JSON en el Analista**, para que un `]` olvidado no pierda un caso, como en `opt_06`.
4. **Un Verificador que sí produzca la línea `ACCION:`**, ya sea con decodificación restringida o con un ajuste para su rol.

## Nota sobre el juez

Con el candidato vacío, el juez FOM-5 evalúa la formulación de referencia y le pone nota: 4,3 en `opt_14` de la E3 y 3,85 en `opt_06`. Se aplicó la regla "respuesta vacía = 0" a todas las filas. Los detalles están en la [bitácora](bitacora.md) (29-11) y en `results/evaluation/summary.json`.
