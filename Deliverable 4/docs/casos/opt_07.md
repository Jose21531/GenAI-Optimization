# opt_07 · Portafolio con desembolsos por año

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 0,00 |
| 1 · QLoRA, una llamada (E2) | 0,80 |
| 2 · Tres agentes (E3) | 0,80 |
| 3 · Qwen3 sin thinking | 0,30 |
| 4 · Qwen3 con thinking | 2,93 |

## Enunciado

Una empresa evalúa cuatro proyectos indivisibles, A, B, C y D, que podrían ejecutarse durante un horizonte de tres años. Para seleccionar un proyecto es necesario comprometer todos sus desembolsos futuros; no se permite ejecutar solo una parte. La empresa dispone de presupuestos separados para los años 1, 2 y 3. Los beneficios estimados corresponden al valor presente de los ingresos atribuibles a cada proyecto y sirven para comparar el portafolio.

El proyecto A requiere desembolsos de 40, 10 y 0 en los años 1, 2 y 3 y entrega un beneficio de 80. B requiere 20, 30 y 5 y entrega 70. C requiere 0, 35 y 20 y entrega 75. D requiere 15, 0 y 30 y entrega 60. Los presupuestos disponibles son 70 en el año 1, 60 en el 2 y 50 en el 3. El proyecto C solo puede ejecutarse si también se selecciona A porque utilizará su infraestructura; B y D utilizan el mismo equipo técnico y no pueden coexistir.

Se desea seleccionar el conjunto de proyectos que maximice la suma de beneficios presentes, respetando cada presupuesto anual y ambas relaciones lógicas. No debe sustituirse la restricción de presupuesto de cada año por una sola suma para todo el horizonte.

## Formulación de referencia (solo la ve el juez)

$I=\{A,B,C,D\}$, $T=\{1,2,3\}$. $a_{ti}$ es desembolso del proyecto $i$ en el año $t$, $b_t$ presupuesto del año y $v_i$ beneficio presente. $y_i\in\{0,1\}$ indica selección.

$$
\max\sum_{i\in I}v_iy_i\quad\text{s.a.}\quad
\sum_{i\in I}a_{ti}y_i\leq b_t\ (t\in T),\quad
y_C\leq y_A,\quad y_B+y_D\leq1,\quad y_i\in\{0,1\}\ (i\in I).
$$

Requisitos que revisa el juez:

- **R1** (objective): Maximizar beneficio presente total de proyectos seleccionados.
- **R2** (constraint): Presupuesto separado para cada año.
- **R3** (constraint): Precedencia lógica C implica A.
- **R4** (constraint): Incompatibilidad entre B y D.
- **R5** (domain): Variables binarias de selección.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): Se desea seleccionar el conjunto de proyectos que maximice la suma de beneficios presentes
- **U2** (constraint): No se permite ejecutar solo una parte de un proyecto
- **U3** (constraint): Presupuesto anual no puede superar el límite asignado
- **U4** (constraint): Presupuesto anual no puede ser negativo
- **U5** (constraint): C solo puede ejecutarse si A también se selecciona
- **U6** (constraint): B y D no pueden coexistir
- **U7** (domain): Beneficios presentes deben ser positivos

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{Maximize} \sum_{i=1}^{4} \sum_{t=1}^{3} b_i t
U2 -> \sum_{i=1}^{4} d_i t \le S_t \quad \forall t = 1, 2, 3
U3 -> \sum_{i=1}^{4} s_i t \le P_t \quad \forall t = 1, 2, 3
U4 -> \sum_{i=1}^{4} r_i t \le R_t \quad \forall t = 1, 2, 3
U5 -> \sum_{i=1}^{4} p_i t \le T_t \quad \forall t = 1, 2, 3
U6 -> \sum_{i=1}^{4} q_i t \le Q_t \quad \forall t = 1, 2, 3
U7 -> b_i > 0 \quad \forall i = 1, 2, 3, 4
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_07-59273601.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_07-59273601.jsonl)

## Analista Qwen3 con thinking

Razonó 1797 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Maximizar la suma de beneficios presentes
- **U2** (constraint): Presupuesto año 1: total desembolsos ≤ 70
- **U3** (constraint): Presupuesto año 2: total desembolsos ≤ 60
- **U4** (constraint): Presupuesto año 3: total desembolsos ≤ 50
- **U5** (constraint): C solo si A es seleccionado
- **U6** (constraint): B y D no pueden coexistir
- **U7** (domain): Variables binarias (0/1)

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> obj = sum(beneficio[P]*x[P])
U2 -> sum(costo[P]*x[P]) <= presupuesto[1]
U3 -> sum(costo[P]*x[P]) <= presupuesto[2]
U4 -> sum(costo[P]*x[P]) <= presupuesto[3]
U5 -> if x[A] then x[C] else x[C] = 0
U6 -> x[B] + x[D] = 0
U7 -> x[P] in {0, 1} for all P in {A, B, C, D}
U8 -> x[A] and x[B] or x[C] and x[D]
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_07-ac48855d.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_07-ac48855d.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 0,00

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema, vamos a seguir estos pasos:

1) **Definición del Problema**: Se necesita elegir un conjunto de proyectos que maximice la suma de beneficios presentes, teniendo en cuenta las limitaciones de presupuesto anual y las relaciones entre los proyectos.

2) **Restricciones**:
   - Presupuesto anual: 
     - Año 1: $70
     - Año 2: $60
     - Año 3: $50
   - Relación entre proyectos:
     - C solo puede ejecutarse si A está seleccionado.
     - B y D no pueden coexistir.

3) **Beneficios Presentes**:
   - A: $80 (V.P. = 80)
   - B: $70 (V.P. = 70)
   - C: $75 (V.P. = 75)
   - D: $60 (V.P. = 60)

4) **Evaluación de Posibles Soluciones**:

### Primera solución posible:
- Año 1: A ($70)
- Año 2: B ($60)
- Año 3: C ($50)

Suma total de beneficios presentes: $70 + $60 + $50 = $180

### Segunda solución posible:
- Año 1: A ($70)
- Año 2: D ($60)
- Año 3: B ($50)

Suma total de beneficios presentes: $70 + $60 + $50 = $180

### Tercera solución posible:
- Año 1: B ($60)
- Año 2: A ($70)
- Año 3: C ($50)

Suma total de beneficios presentes: $60 + $70 + $50 = $180

### Cuarta solución posible:
- Año 1: D ($60)
- Año 2: B ($50)
- Año 3: C ($40)

Suma total de beneficios presentes: $60 + $50 + $40 = $150

### Quinta solución posible:
- Año 1: C ($50)
- Año 2: B ($40)
- Año 3: D ($30)

Suma total de beneficios presentes: $50 + $40 + $30 = $120

### Sexta solución posible:
- Año 1: C ($50)
- Año 2: D ($30)
- Año 3: B ($20)

Suma total de beneficios presentes: $50 + $30 + $20 = $100

### Sétima solución posible:
- Año 1: B ($40)
- Año 2: D ($30)
- Año 3: A ($10)

Suma total de beneficios presentes: $40 + $30 + $10 = $80

### Osea, la mejor solución sería la primera opción con sumatoria de $180, ya que todas las soluciones anteriores tienen un valor inferior o igual a esa suma.

Por lo tanto, la solución óptima es elegir el proyecto A en el año 1, el proyecto B en el año 2, y el proyecto C en el año 3. Esto maximiza la suma de beneficios presentes dentro de las limitaciones de presupuesto anual y las relaciones entre los proyectos.
```

</details>

Errores según el juez:

- No se proporcionó una formulación matemática válida. La respuesta contiene soluciones numéricas y análisis de casos, pero no una formulación de programación lineal o entera con variables de decisión, funciones objetivo y restricciones matemáticas.

### 1 · QLoRA, una llamada (E2) · 0,80

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): proyectos.
\(T\): períodos o años.

Parámetros:
\(c_i^t\): costo del proyecto \(i\) en el período \(t\).
\(v_i^t\): beneficio del proyecto \(i\) en el período \(t\).
\(B_t\): presupuesto disponible en el período \(t\).

Variables de decisión:
\(x_i\in\{0,1\}\): vale 1 si se selecciona el proyecto \(i\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{t\in T}v_i^t x_i
\]

Restricciones:
\[
\sum_{i\in I}c_i^tx_i\le B_t \qquad \forall t\in T
\]
\[
x_a+x_b\le x_c \qquad \forall(a,b)\in\{(1,3),(2,3)\}
\]
```

</details>

Errores según el juez:

- La función objetivo está incorrecta: suma de beneficios por período en lugar de valor presente total. Las restricciones lógicas están incorrectas o ausentes (precedencia C→A e incompatibilidad B y D no modeladas correctamente).

### 2 · Tres agentes (E3) · 0,80

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): proyectos.
\(T\): períodos o años.

Parámetros:
\(c_i^t\): costo del proyecto \(i\) en el período \(t\).
\(v_i^t\): beneficio del proyecto \(i\) en el período \(t\).
\(B_t\): presupuesto disponible en el período \(t\).

Variables de decisión:
\(x_i\in\{0,1\}\): vale 1 si se selecciona el proyecto \(i\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{t\in T}v_i^t x_i
\]

Restricciones:
\[
\sum_{i\in I}c_i^tx_i\le B_t \qquad \forall t\in T
\]
\[
x_a+x_b\le x_c \qquad \forall(a,b)\in\{(1,3),(2,3)\}
\]
\[
x_a+x_b\ge x_c+1 \qquad (a,b)=(1,2)
\]
```

</details>

Errores según el juez:

- La función objetivo está incorrecta: suma de beneficios por período en lugar de valor presente total. Las restricciones lógicas son incorrectas o no representan las relaciones descritas (C implica A y B/D incompatibles).

### 3 · Qwen3 sin thinking · 0,30

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): proyectos.
\(T\): períodos presupuestarios.

Parámetros:
\(b_i\): costo del proyecto \(i\).
\(d_i\): beneficio del proyecto \(i\) en el período \(t\).
\(s_i\): presupuesto disponible del proyecto \(i\) en el período \(t\).
\(r_i\): presupuesto disponible del proyecto \(i\) en el período \(t\).
\(p_i\): presupuesto disponible del proyecto \(i\) en el período \(t\).
\(S_t\): presupuesto disponible del período \(t\).
\(P_t\): presupuesto disponible del proyecto \(i\) en el período \(t\).

Variables de decisión:
\(x_i\in\{0,1\}\): vale 1 si se selecciona el proyecto \(i\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{t\in T}b_ix_i
\]

Restricciones:
\[
\sum_{i\in I}d_ix_i\le S_t \qquad \forall t\in T
\]
\[
\sum_{i\in I}s_ix_i\le P_t \qquad \forall t\in T
\]
\[
\sum_{i\in I}r_ix_i\le R_t \qquad \forall t\in T
\]
\[
\sum_{i\in I}p_ix_i\le T_t \qquad \forall t\in T
\]
\[
\sum_{i\in I}dx_i+\sum_{i\in I}px_i\le D_t \qquad \forall t\in T
\]
\[
b_i\ge dx_i+px_i \qquad \forall i\in I,\ \forall t\in T
\]
\[
d_i>p_i \qquad \forall i\in I
\]
```

</details>

Errores según el juez:

- La función objetivo está incorrecta: suma de beneficios no definida correctamente; las restricciones de presupuesto están repetidas y mal definidas; faltan restricciones lógicas C→A y B/D incompatibilidad

### 4 · Qwen3 con thinking · 2,93

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(P\): proyectos.
\(T\): períodos presupuestarios.

Parámetros:
\(v_p\): beneficio del proyecto \(p\).
\(c_{tp}\): costo del proyecto \(p\) en el período \(t\).
\(B_t\): presupuesto disponible en el período \(t\).

Variables de decisión:
\(x_p\in\{0,1\}\): vale 1 si se selecciona el proyecto \(p\).

Función objetivo:
\[
\max \sum_{p\in P}v_p x_p
\]

Restricciones:
\[
\sum_{p\in P}c_{tp}x_p\le B_t \qquad \forall t\in T
\]
\[
x_A+x_C\ge x_B+x_D
\]
\[
x_p\in\{0,1\}\qquad \forall p\in P
\]
```

</details>

Errores según el juez:

- La restricción lógica R3 (C implica A) está formulada incorrectamente como x_A + x_C >= x_B + x_D, lo cual no representa la relación de precedencia C → A. La restricción R4 (incompatibilidad entre B y D) también está formulada incorrectamente como x_A + x_C >= x_B + x_D, lo cual no representa la exclusividad entre B y D.
