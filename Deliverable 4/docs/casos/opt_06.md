# opt_06 · Dos alimentos y existencias compartidas

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 2,60 |
| 1 · QLoRA, una llamada (E2) | 1,45 |
| 2 · Tres agentes (E3) | 0,80 |
| 3 · Qwen3 sin thinking | 2,35 |
| 4 · Qwen3 con thinking | 0,00 |

## Enunciado

Un molino prepara dos fórmulas de alimento, una para ganado y otra para aves, usando maíz, soya y harina mineral. La producción se mezcla en kilogramos y puede fraccionarse. Las dos fórmulas compiten por las mismas existencias de ingredientes, por lo que no basta con optimizar cada receta por separado. Los requisitos de proteína y fibra se evalúan como proporciones del peso final de cada fórmula.

El molino debe entregar exactamente 80 kg de alimento para ganado y 60 kg de alimento para aves. Hay disponibles 70 kg de maíz, 90 de soya y 100 de harina mineral. Sus costos por kilogramo son 4, 3 y 2, respectivamente. El maíz aporta 30 % de proteína y 5 % de fibra; la soya, 20 % de proteína y 10 % de fibra; y la harina mineral, 10 % de proteína y 2 % de fibra. El alimento para ganado requiere al menos 20 % de proteína y como máximo 8 % de fibra. El alimento para aves requiere al menos 16 % de proteína y como máximo 7 % de fibra.

Se solicita decidir cuánto de cada ingrediente incorporar a cada alimento para minimizar el costo total de los 140 kg entregados. El modelo debe controlar por separado la calidad de las dos fórmulas y, a la vez, limitar el consumo agregado de cada ingrediente.

## Formulación de referencia (solo la ve el juez)

$I=\{M,S,H\}$ son maíz, soya y harina mineral; $P=\{G,A\}$ son alimentos para ganado y aves. $c_i$ es costo, $s_i$ inventario, $D_p$ pedido, $v_i$ proporción de proteína, $f_i$ de fibra, $V_p$ proteína mínima y $F_p$ fibra máxima. $x_{ip}\geq0$ es masa del ingrediente $i$ destinada al alimento $p$.

$$
\min\sum_{i\in I}\sum_{p\in P}c_ix_{ip}\quad\text{s.a.}\quad
\sum_i x_{ip}=D_p\ (p\in P),\quad
\sum_p x_{ip}\leq s_i\ (i\in I),\quad
\sum_i v_ix_{ip}\geq V_pD_p\ (p\in P),\quad
\sum_i f_ix_{ip}\leq F_pD_p\ (p\in P),\quad x_{ip}\geq0.
$$

Requisitos que revisa el juez:

- **R1** (objective): Minimizar costo total de ingredientes.
- **R2** (constraint): Cantidad exacta requerida de cada alimento.
- **R3** (constraint): Inventario agregado de cada ingrediente compartido entre alimentos.
- **R4** (constraint): Proteína mínima por alimento.
- **R5** (constraint): Fibra máxima por alimento.
- **R6** (domain): Variables continuas no negativas por ingrediente y alimento.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): Se solicita decidir cuánto de cada ingrediente incorporar a cada alimento para minimizar el costo total de los 140 kg entregados
- **U2** (constraint): El molino debe entregar exactamente 80 kg de alimento para ganado y 60 kg de alimento para aves
- **U3** (constraint): Hay disponibles 70 kg de maíz, 90 de soya y 100 de harina mineral
- **U4** (constraint): Sus costos por kilogramo son 4, 3 y 2, respectivamente
- **U5** (constraint): El maíz aporta 30 % de proteína y 5 % de fibra; la soya, 20 % de proteína y 10 % de fibra; y la harina mineral, 10 % de proteína y 2 % de fibra
- **U6** (constraint): El alimento para ganado requiere al menos 20 % de proteína y como máximo 8 % de fibra
- **U7** (constraint): El alimento para aves requiere al menos 16 % de proteína y como máximo 7 % de fibra
- **U8** (domain): Hectáreas continuas y no negativas

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{Minimizar } z = 4x_1 + 3x_2 + 2x_3
U2 -> x_1 + x_2 = 80
U3 -> x_3 = 60
U4 -> 0.3x_1 + 0.2x_2 + 0.1x_3 = 0.2x_1 + 0.1x_2 + 0.02x_3 \ge 0.2 \times 80
U5 -> 0.05x_1 + 0.1x_2 + 0.02x_3 = 0.1x_1 + 0.07x_2 + 0.002x_3 \le 0.1 \times 60
U6 -> x_1, x_2, x_3 \ge 0
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_06-2861b6bc.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_06-2861b6bc.jsonl)

## Analista Qwen3 con thinking

Razonó 2971 tokens antes de responder (primer intento).
**No entregó un análisis válido**: el caso termina sin formulación.

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_06-160262ee.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_06-160262ee.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 2,60

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema, podemos utilizar un método matemático llamado "modelización de problemas de programación lineal" (PPL). Esta técnica nos permitirá encontrar una solución óptima que cumpla con todos los requisitos establecidos.

### Paso 1: Definición de Variables

Primero, definiremos las variables:

- \( x_1 \): Kilogramos de maíz para ganado.
- \( x_2 \): Kilogramos de maíz para aves.
- \( x_3 \): Kilogramos de soya para ganado.
- \( x_4 \): Kilogramos de soya para aves.
- \( x_5 \): Kilogramos de harina mineral para ganado.
- \( x_6 \): Kilogramos de harina mineral para aves.

### Paso 2: Formulación de Ecuaciones

Seguimos formulando las ecuaciones basadas en los requisitos:

1. **Producción**: 
   - Para ganado: \( x_1 + x_3 = 80 \)
   - Para aves: \( x_2 + x_4 = 60 \)

2. **Consumo de Ingredientes**:
   - Maíz: \( x_1 + x_3 \leq 70 \)
   - Soya: \( x_2 + x_4 \leq 90 \)
   - Harina Mineral: \( x_5 + x_6 \leq 100 \)

3. **Costo Total**:
   - Costo de maíz: \( 4x_1 + 3x_2 + 2x_5 \)
   - Costo de soya: \( 3x_3 + 2x_4 + 2x_6 \)
   - Costo de harina mineral: \( 2x_5 + 2x_6 \)

   Necesitamos minimizar el costo total: \( C = 4x_1 + 3x_2 + 2x_3 + 2x_4 + 2x_5 + 2x_6 \)

### Paso 3: Implementación de Restricciones

Asumiendo que queremos maximizar la cantidad de cada ingrediente utilizada, las restricciones serían:

1. **Restricción de Proteínas**:
   - Ganado: \( 0.3x_1 + 0.2x_3 \geq 0.2 \times 80 \)
   - Aves: \( 0.2x_2 + 0.1x_4 \geq 0.16 \times 60 \)

2. **Restricción de Fibra**:
   - Ganado: \( 0.05x_1 + 0.1x_3 \leq 0.08 \times 80 \)
   - Aves: \( 0.1x_2 + 0.02x_4 \leq 0.07 \times 60 \)

### Paso 4: Resolución del Problema

Usaremos un programa de optimización lineal para resolver este sistema de ecuaciones y restricciones. Aquí te proporciono un ejemplo básico de cómo podrías hacerlo utilizando Python y la biblioteca `scipy.optimize.linprog`:

```python
from scipy.optimize import linprog

# Coeficientes del costo
costs = [4, 3, 2, 2, 2, 2]

# Coeficientes de las restricciones
constraints = [
    [-1, -1, 1, 1, 0, 0], # Maíz para ganado
    [-1, 0, 0, 1, 1, 0], # Soya para ganado
    [0, -1, 0, 0, 1, 1]   # Harina mineral para ganado
]

# Restricciones de proteínas
protein_constraints = [
    [0.3, 0.2, 0, 0, 0, 0], # Ganado
    [0, 0.2, 0.1, 0, 0, 0]  # Aves
]

# Restricciones de fibra
fiber_constraints = [
    [0.05, 0.1, 0, 0, 0, 0], # Ganado
    [0, 0.1, 0.02, 0, 0, 0]   # Aves
]

# Función objetivo (minimizar el costo total)
fun = lambda x: sum(costs[i] * x[i] for i in range(len(x)))

# Solución inicial
bnds = [(0, None), (0, None)] * len(constraints) + [(0, None)]

# Ejecutar el algoritmo
result = linprog(-costs, A_ub=constraints, b_ub=bounds, bounds=bnds, method='highs')

print("Optimal solution:")
for i in range(len(result.x)):
    print(f"x{i+1} = {result.x[i]}")
```

Este código genera una solución que minimiza el costo total mientras cumplen todas las restricciones dadas. Recuerda ajustar los coeficientes según tus necesidades específicas.

### Consideraciones Adicionales

- **Limitaciones de Ingrediente**: Si hay más restricc
```

</details>

Errores según el juez:

- La restricción R2 (cantidad exacta requerida de cada alimento) está formulada incorrectamente: se usan variables incorrectas (x1, x3 para ganado, x2, x4 para aves) y no se enlazan correctamente con los ingredientes. La restricción R3 (inventario agregado) también está incorrecta: se usan variables incorrectas y no se enlazan correctamente con los ingredientes.

### 1 · QLoRA, una llamada (E2) · 1,45

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): ingredientes.
\(P\): proteínas.
\(F\): fibras.
\(C\): recursos.
\(K\): tipos de alimentos.

Parámetros:
\(p_i\): precio del unidad del ingrediente \(i\in I\).
\(c_{ki}\): requerimiento del ingrediente \(i\) de la formula \(k\in K\).
\(a_{ki}\): disponibilidad del ingrediente \(i\) de la formula \(k\).
\(u_k\): requisito mínimo de proteínas de la formula \(k\).
\(v_k\): requisito máximo de fibras de la formula \(k\).

Variables de decisión:
\(x_{ik}\ge0\): cantidad del ingrediente \(i\) utilizado en la formula \(k\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{k\in K}p_i x_{ik}
\]

Restricciones:
\[
\sum_{i\in I}x_{ik}=80 \qquad \forall k\in K
\]
\[
\sum_{i\in I}c_{ki}x_{ik}\le60 \qquad \forall k\in K
\]
\[
\frac{\sum_{i\in I}a_{ki}x_{ik}}{\sum_{i\in I}p_i x_{ik}}\ge u_k \qquad \forall k\in K
\]
\[
\frac{\sum_{i\in I}a_{ki}x_{ik}}{\sum_{i\in I}p_i x_{ik}}\le v_k \qquad \forall k\in K
\]
\[
\sum_{k\in K}x_{ik}\le70,\qquad \sum_{k\in K}x_{ik}\le90,\qquad \sum_{k\in K}x_{ik}\le100 \qquad \forall i\in I
\]
```

</details>

Errores según el juez:

- Restricciones de proteína y fibra están mal formuladas (usando parámetros no definidos y con lógica incorrecta). Restricciones de inventario son incorrectas (no limitan el uso por ingrediente, sino que suman sobre alimentos). Restricciones de cantidad exacta de alimento están mal definidas (usando parámetros no definidos y no reflejan los 80 kg y 60 kg requeridos).

### 2 · Tres agentes (E3) · 0,80

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): ingredientes.
\(P\): proteínas.
\(F\): fibras.
\(C\): recursos.
\(K\): tipos de alimentos.

Parámetros:
\(p_i\): precio del unidad del ingrediente \(i\in I\).
\(c_{ki}\): requerimiento del ingrediente \(i\) de la formula \(k\in K\).
\(a_{ki}\): disponibilidad del ingrediente \(i\) de la formula \(k\).
\(u_k\): requisito mínimo de proteínas de la formula \(k\).
\(v_k\): requisito máximo de fibras de la formula \(k\).

Variables de decisión:
\(x_{ik}\ge0\): cantidad del ingrediente \(i\) utilizado en la formula \(k\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{k\in K}p_i x_{ik}
\]

Restricciones:
\[
\sum_{i\in I}x_{ik}=80 \qquad \forall k\in K
\]
\[
\sum_{i\in I}c_{ki}x_{ik}\le60 \qquad \forall k\in K
\]
\[
\frac{\sum_{i\in I}a_{ki}x_{ik}}{\sum_{i\in I}p_i x_{ik}}\ge u_k \qquad \forall k\in K
\]
\[
\frac{\sum_{i\in I}a_{ki}x_{ik}}{\sum_{i\in I}p_i x_{ik}}\le v_k \qquad \forall k\in K
\]
\[
\sum_{k\in K}x_{ik}\le70,\qquad \sum_{k\in K}x_{ik}\le90,\qquad \sum_{k\in K}x_{ik}\le100 \qquad \forall i\in I
\]
\[
\sum_{i\in I}x_{ik}=140 \qquad \forall k\in K
\]
```

</details>

Errores según el juez:

- La formulación presenta múltiples errores en las restricciones: R2 se viola al imponer que la suma de x_ik sea 80 y 60, pero luego se añade una restricción que exige que la suma sea 140, lo cual es contradictorio. R3 está mal formulado al usar parámetros c_ki y a_ki que no están definidos en el enunciado. R4 y R5 usan una relación incorrecta entre proteínas y fibras, usando una fracción que no corresponde a la proporción del peso final del alimento. Además, las variables de decisión no están correctamente definidas ni relacionadas con los ingredientes y alimentos especificados en el enunciado.

### 3 · Qwen3 sin thinking · 2,35

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): ingredientes.
\(P\): proteínas.
\(F\): fibras.

Parámetros:
\(c_i\): costo por unidad del ingrediente \(i\in I\).
\(a_{pi}\): cantidad de proteína en una unidad del ingrediente \(i\) para la fórmula \(p\).
\(b_{fi}\): cantidad de fibra en una unidad del ingrediente \(i\) para la fórmula \(p\).
\(u_p\): disponibilidad total del ingrediente \(i\) para la fórmula \(p\).
\(w_{pi}\): requerimiento mínimo de proteína y máximo de fibra en la fórmula \(p\) de ese ingrediente.

Variables de decisión:
\(x_{ip}\ge0\): cantidad del ingrediente \(i\) usado en la fórmula \(p\).

Función objetivo:
\[
\min \sum_{p\in P}\sum_{i\in I}c_ix_{ip}
\]

Restricciones:
\[
\sum_{i\in I}a_{pi}x_{ip}=u_p \qquad \forall p\in P
\]
\[
\sum_{i\in I}b_{fi}x_{ip}\le w_{pi} \qquad \forall p\in P
\]
```

</details>

Errores según el juez:

- Restricciones R2, R3, R4 y R5 están incorrectamente formuladas o no representan el problema original. Las restricciones de cantidad exacta, uso compartido de ingredientes, proteína mínima y fibra máxima no se modelan correctamente en la respuesta.

### 4 · Qwen3 con thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
(respuesta vacía)
```

</details>

Errores según el juez:

- La restricción R3 está incorrecta: se usó una desigualdad (<=) en lugar de una igualdad (=) para el pedido de cada alimento, y no se incluyó la restricción de inventario compartido entre alimentos.
