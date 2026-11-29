# opt_02 · Producción con horas extraordinarias

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 1,30 |
| 1 · QLoRA, una llamada (E2) | 0,00 |
| 2 · Tres agentes (E3) | 0,00 |
| 3 · Qwen3 sin thinking | 0,00 |
| 4 · Qwen3 con thinking | 0,00 |

## Enunciado

Una fábrica produce tres artículos A, B y C en una semana. Debe decidir las cantidades fabricadas y si utiliza horas extraordinarias de mano de obra. Los artículos consumen simultáneamente horas de trabajo, horas de máquina y materia prima; una hora extraordinaria aumenta exclusivamente la disponibilidad de trabajo. Las ganancias unitarias indicadas ya descuentan los costos ordinarios de fabricación, mientras que las horas extraordinarias se pagan por separado.

Por unidad, A deja una contribución de 35 y requiere 2 horas de trabajo, 1 de máquina y 3 unidades de materia prima. B deja 50 y consume 3, 2 y 2 unidades de esos recursos, respectivamente. C deja 42 y consume 1, 3 y 4. Existen 140 horas ordinarias de trabajo, 120 horas de máquina y 210 unidades de materia prima. Pueden contratarse hasta 20 horas extraordinarias, a 10 unidades monetarias cada una. La demanda permite vender como máximo 30 unidades de A, 28 de B y 32 de C. Además, la fábrica tiene comprometida la entrega de al menos 10 unidades de C.

Se busca maximizar la ganancia semanal neta, después de pagar las horas extraordinarias, sin exceder ninguna capacidad ni los topes de ventas. Las cantidades de artículos se pueden planificar de manera continua para efectos de este modelo; las horas extraordinarias también pueden fraccionarse.

## Formulación de referencia (solo la ve el juez)

Sean $I=\{A,B,C\}$ los productos y $R=\{L,M,P\}$ los recursos trabajo, máquina y materia prima. $p_i$ es contribución, $a_{ri}$ consumo unitario, $b_r$ disponibilidad ordinaria, $d_i$ máximo de ventas, $O=20$ máximo de horas extra y $q=10$ costo por hora extra. $x_i\geq0$ es producción y $h\geq0$ son horas extraordinarias.

$$
\max\sum_{i\in I}p_ix_i-qh\quad\text{s.a.}\quad
\sum_i a_{Li}x_i\leq b_L+h,\quad
\sum_i a_{Mi}x_i\leq b_M,\quad
\sum_i a_{Pi}x_i\leq b_P,\quad
0\leq h\leq O,\quad x_C\geq10,\quad
0\leq x_i\leq d_i\ (i\in I).
$$

Requisitos que revisa el juez:

- **R1** (objective): Maximizar contribución de producción menos costo de horas extra.
- **R2** (constraint): Capacidad de trabajo ordinaria ampliable únicamente por horas extra.
- **R3** (constraint): Capacidades de máquina y materia prima.
- **R4** (constraint): 0 <= horas extra <= máximo permitido.
- **R5** (constraint): Topes de venta por producto y mínimo comprometido de C.
- **R6** (domain): Producción y horas extra continuas no negativas.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): Se busca maximizar la ganancia semanal neta, después de pagar las horas extraordinarias, sin exceder ninguna capacidad ni los topes de ventas
- **U2** (constraint): No exceder la demanda de A
- **U3** (constraint): No exceder la demanda de B
- **U4** (constraint): No exceder la demanda de C
- **U5** (constraint): No exceder la tierra disponible
- **U6** (constraint): No exceder las horas de trabajo disponibles
- **U7** (constraint): No exceder las horas de máquina disponibles
- **U8** (constraint): No exceder las unidades de materia prima disponibles
- **U9** (domain): Hectáreas continuas y no negativas
- **U10** (domain): Horas extraordinarias continuas

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{ganancia\_neta} = 35A + 50B + 42C - 10H
U2 -> A \le 30
U3 -> B \le 28
U4 -> C \le 32
U5 -> C \ge 10
U6 -> 2A + 3B + 4C \le 140
U7 -> 3A + 2B + 3C \le 120
U8 -> 3A + 2B + 4C \le 210
U9 -> A, B, C, H \ge 0
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_02-4ede59d1.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_02-4ede59d1.jsonl)

## Analista Qwen3 con thinking

Razonó 358 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Maximizar ganancia semanal neta
- **U2** (constraint): No exceder 140 horas de trabajo
- **U3** (constraint): No exceder 120 horas de máquina
- **U4** (constraint): No exceder 210 unidades de materia prima
- **U5** (constraint): No exceder 30 unidades de A
- **U6** (constraint): No exceder 28 unidades de B
- **U7** (constraint): No exceder 32 unidades de C
- **U8** (constraint): Entregar al menos 10 unidades de C
- **U9** (domain): Hectáreas continuas y no negativas
- **U10** (domain): Horas extraordinarias continuas

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \max \sum_{A,B,C} g[A,B,C] x[A,B,C]
U2 -> \sum_{A,B,C} w[A,B,C] x[A,B,C] + y[A,B,C] \le 140
U3 -> \sum_{A,B,C} m[A,B,C] x[A,B,C] + y[A,B,C] \le 120
U4 -> \sum_{A,B,C} p[A,B,C] x[A,B,C] + y[A,B,C] \le 210
U5 -> \sum_{A,B,C} x[A,B,C] \le 30
U6 -> \sum_{A,B,C} x[A,B,C] \le 28
U7 -> \sum_{A,B,C} x[A,B,C] \le 32
U8 -> \sum_{C} x[C] \ge 10
U9 -> x[A,B,C], y[A,B,C] \ge 0 \quad \forall A, B, C
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_02-22eb2883.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_02-22eb2883.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 1,30

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema, vamos a seguir estos pasos:

1) **Definición de Variables:**
   - X_A = cantidad de artículo A producida (en unidades)
   - X_B = cantidad de artículo B producida (en unidades)
   - X_C = cantidad de artículo C producida (en unidades)
   - Y = número de horas extraordinarias utilizadas

2) **Restricciones:**

   - Horas de trabajo:
     \[ 2X_A + 3X_B + Y \leq 140 \]
   
   - Horas de máquina:
     \[ X_A + 2X_B + 3Y \leq 120 \]
   
   - Unidades de materia prima:
     \[ 3X_A + 2X_B + 4Y \leq 210 \]

   - Demanda máxima de A:
     \[ X_A \leq 30 \]

   - Demanda máxima de B:
     \[ X_B \leq 28 \]

   - Demanda máxima de C:
     \[ X_C \leq 32 \]

   - Firma obligatoria de C:
     \[ X_C \geq 10 \]

   - Horas extraordinarias:
     \[ 0 \leq Y \leq 20 \]

3) **Ganancias Unitarias:**
   - Ganancia de A: $35
   - Ganancia de B: $50
   - Ganancia de C: $42

4) **Costo de horas extraordinarias:**
   - Costo de una hora extraordinaria: $10

5) **Maximización de Gananza Semanal Neta:**
   \[ \text{Maximize} \quad Z = 35X_A + 50X_B + 42X_C \]

6) **Formulación del Modelo:**
   Usando el método de optimización lineal, podemos escribir la función objetivo y las restricciones como sigue:

   \[
   \begin{align*}
   &\text{Maximize} \quad Z = 35X_A + 50X_B + 42X_C \\
   &\text{s.t.} \\
   &2X_A + 3X_B + Y \leq 140 \\
   &X_A + 2X_B + 3Y \leq 120 \\
   &3X_A + 2X_B + 4Y \leq 210 \\
   &X_A \leq 30 \\
   &X_B \leq 28 \\
   &X_C \leq 32 \\
   &X_C \geq 10 \\
   &0 \leq Y \leq 20 \\
   &X_A, X_B, X_C, Y \geq 0
   \end{align*}
   \]

7) **Resolución del Modelo:**
   Este es un problema de programación lineal con múltiples variables y restricciones. Para su resolución, podríamos utilizar software de programación lineal o procedimientos numéricos como simplex.

8) **Interpretación del Resultado:**
   Una vez obtenido el valor óptimo de Z, interpretaremos cómo deben ser las cantidades de A, B y C para maximizar la ganancia semanal neta, considerando además las horas extraordinarias y sus costos.

Este proceso debe realizarse utilizando un programa de optimización lineal o un sistema de cálculo avanzado para obtener resultados precisos.
```

</details>

Errores según el juez:

- La función objetivo no resta el costo de las horas extraordinarias, lo cual es esencial según R1. Además, las restricciones de recursos (R2 y R3) están incorrectamente formuladas: la materia prima y las horas de máquina no dependen de las horas extraordinarias, pero en la respuesta se incluyen términos con Y en estas restricciones.

### 1 · QLoRA, una llamada (E2) · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): tipos de artículo.
\(M\): recursos: trabajo, máquina, materia prima.
\(K\): disponibilidad extra de mano de obra.

Parámetros:
\(p_i\): precio unitario del artículo \(i\).
\(c_{mi}\): costo unitario del recurso \(m\) proporcionado por un horizonte extra de mano de obra.
\(a_{ik}\): requerimiento del recurso \(m\) por unidad del artículo \(i\).
\(b_k\): disponibilidad extra de mano de obra disponible para uso con el artículo \(i\).

Variables de decisión:
\(x_i\ge0\): cantidad del artículo \(i\) producida.
\(y_k\in[0,1]\): vale 1 si se utilizan \(k\) horas extras de mano de obra.

Función objetivo:
\[
\max \sum_{i\in I} p_i x_i - \sum_{i\in I}\sum_{k=0}^{K} c_{mk}y_k
\]

Restricciones:
\[
\sum_{i\in I} a_{im}x_i\le b_m \qquad \forall m\in M
\]
\[
\sum_{i\in I}a_{ik}x_i\le b_k+y_k \qquad \forall i\in I,\ \forall k\in K
\]
\[
x_i\le b_k y_k \qquad \forall i\in I,\ \forall k\in K
\]
\[
\sum_{i\in I}x_i\le s
\]
```

</details>

Errores según el juez:

- La formulación presenta múltiples errores esenciales en la lógica de las restricciones, en la definición de variables y en la relación entre horas extraordinarias y recursos. La función objetivo no representa correctamente la ganancia neta, y las restricciones no reflejan las condiciones del problema original.

### 2 · Tres agentes (E3) · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(U\): tipos de artículo.
\(B\): recursos: trabajo, máquina, materia prima.
\(C\): topes de venta.

Parámetros:
\(c_u^{(b)}\): costo unitario no extraordinario de producción de \(u\) en \(b\).
\(h^{(b)}\): costo extraordinario de una hora de trabajo extra en \(b\).
\(w_b\): disponibilidad del recurso \(b\).
\(p_u\): ganancia unitaria de \(u\).
\(M\): constante suficientemente grande para manejar horas extras fraccionarias.

Variables de decisión:
\(x_{ub}\ge 0\): cantidad producida del tipo \(u\) en el recurso \(b\).
\(y_b\in\{0,1\}\): vale 1 si se utilizan horas extras en el recurso \(b\).
\(z_u\in\{0,1\}\): vale 1 si se produce un unidad del artículo \(u\).

Función objetivo:
\[
\max \sum_{u\in U}\sum_{b\in B}(c_u^{(b)}x_{ub}-h^{(b)}y_b)p_u
\]

Restricciones:
\[
\sum_{u\in U}x_{ub}\le C_u z_u \qquad \forall b\in B
\]
\[
\sum_{u\in U}x_{ub}\le M y_b z_u \qquad \forall b\in B
\]
\[
\sum_{b\in B}x_{ub}\le w_b z_u \qquad \forall u\in U
\]
\[
\sum_{b\in B}x_{ub}+y_b\le C_u+z_u
\qquad \forall u\in U
\]
\[
\sum_{b\in B}x_{ub}\le C_u z_u
\qquad \forall u\in U
\]
\[
\sum_{b\in B}x_{ub}\le w_b z_u
\qquad \forall u\in U
\]
\[
\sum_{b\in B}x_{ub}\le C_u
\qquad \forall u\in U
\]
\[
\sum_{b\in B}x_{ub}\le w_b z_u
\qquad \forall u\in U
\]
\[
\sum_{b\in B}x_{ub}\le C_u+z_u
\qquad \forall u\in U
\]
\[
\sum_{b\in B}x_{ub}\le C_u
\qquad \forall u\in U
\]
```

</details>

Errores según el juez:

- La formulación presenta variables y restricciones redundantes e incorrectas, incluyendo variables binarias no justificadas y restricciones repetidas. La función objetivo no representa correctamente la maximización de la ganancia neta, sino una expresión inválida. No se cumplen los requisitos de la tarea.

### 3 · Qwen3 sin thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): tipos de artículo.
\(K\): estado de la máquina.
\(H\): disponibilidad de mano de obra extraordinaria.

Parámetros:
\(c_i\): ganancia unitaria del artículo \(i\).
\(a_{ik}\): requerimiento del recurso \(k\) de un artículo \(i\).
\(b_k\): disponibilidad del recurso \(k\).
\(u_i\): oferta máxima del artículo \(i\).
\(p\): costo unitario de una hora extraordinaria.
\(L,H\): límites inferior y superior de disponibilidad de mano de obra.

Variables de decisión:
\(x_i\ge0\): cantidad del artículo \(i\).
\(y_k\in\mathbb Z_{\ge0}\): horas de mano de obra extraordinaria asignadas al recurso \(k\).

Función objetivo:
\[
\max \sum_{i\in I}c_ix_i
\]

Restricciones:
\[
\sum_{i\in I}a_{ik}x_i\le b_k \qquad \forall k\in K
\]
\[
\sum_{i\in I}a_{ik}x_i\le u_i-L+y_k \qquad \forall i\in I,\ \forall k\in K
\]
\[
x_i\le L \qquad \forall i\in I
\]
\[
\sum_{i\in I}a_{ik}x_i+\frac{py_k}{10}\le b_k \qquad \forall k\in K
\]
```

</details>

Errores según el juez:

- La formulación no incluye la reducción del costo de horas extraordinarias en la función objetivo
- No se modela correctamente la relación entre horas extraordinarias y disponibilidad de trabajo
- Las restricciones no reflejan adecuadamente los límites de recursos y demanda
- La variable de horas extraordinarias está mal definida y usada de forma inconsistente
- Falta la restricción de mínimo de producción para C

### 4 · Qwen3 con thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): tipos de artículo.
\(C\): recursos: trabajo, máquina, materia prima.
\(K\): precios adicionales por hora extraordinaria.

Parámetros:
\(g_i\): ganancia unitaria del artículo \(i\in I\).
\(w_i\): costo unitario normal de fabricación del artículo \(i\).
\(m_i\): costo unitario de la máquina del artículo \(i\).
\(p_i\): costo unitario de la materia prima del artículo \(i\).
\(u_i\): disponibilidad máxima del recurso \(i\) no ajustada.
\(v_i\): oferta máxima del artículo \(i\).
\(h\): número máximo de horas extraordinarias disponibles.
\(c\): precio unitario de una hora extraordinaria.

Variables de decisión:
\(x_{ik}\ge0\): cantidad del artículo \(i\) empleando la máquina \(k\).
\(y_{ik}\ge0\): horas extraordinarias empleadas con la máquina \(k\).
\(z_i\ge0\): cantidad del artículo \(i\) a producir.

Función objetivo:
\[
\max \sum_{i\in I}\sum_{k\in K}(g_i-w_ix_{ik}-my_{ik})z_i
\]

Restricciones:
\[
\sum_{i\in I}x_{ik}\le v_i \qquad \forall k\in K
\]
\[
\sum_{i\in I}mx_{ik}+hy_{ik}\le u_k+z_i \qquad \forall k\in K,\ i\in I
\]
\[
\sum_{i\in I}x_{ik}\le u_i \qquad \forall k\in K
\]
\[
\sum_{i\in I}x_{ik}\le hz_i \qquad \forall k\in K
\]
\[
\sum_{i\in I}z_i\le u
\]
\[
x_{ik},y_{ik}\ge0 \qquad \forall i\in I,\ k\in K
\]
\[
z_i\ge c(y_{ik}) \qquad \forall i\in I,\ k\in K
\]
```

</details>

Errores según el juez:

- La formulación presenta variables y parámetros no definidos en el enunciado (como 'K', 'm', 'u_i', 'c', etc.).
- La función objetivo no representa correctamente la maximización de la ganancia neta menos el costo de horas extraordinarias.
- Las restricciones no reflejan las capacidades de recursos, los límites de producción o la relación entre horas extraordinarias y disponibilidad de trabajo.
- La formulación incluye ecuaciones contradictorias o sin sentido (ej: 'mx_{ik} + hy_{ik} <= u_k + z_i') y no se alinea con el enunciado original.
