# opt_03 · Paquetes escolares con tres composiciones

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 1,95 |
| 1 · QLoRA, una llamada (E2) | 0,00 |
| 2 · Tres agentes (E3) | 0,00 |
| 3 · Qwen3 sin thinking | 0,00 |
| 4 · Qwen3 con thinking | 0,00 |

## Enunciado

Una cooperativa dispone de cuadernos, carpetas y lápices para armar tres tipos de paquetes escolares. Cada paquete debe ensamblarse completo; no se venden fracciones ni se reemplazan insumos faltantes. La cooperativa puede dejar artículos sin usar, pero no comprar más antes de la campaña. Sus acuerdos comerciales fijan una demanda máxima para cada tipo de paquete y un compromiso mínimo para el paquete básico.

Hay 180 cuadernos, 120 carpetas y 170 lápices. El paquete básico requiere 2 cuadernos, 1 carpeta y 2 lápices y deja un margen de 25 unidades monetarias. El paquete de actividades utiliza 1 cuaderno, 2 carpetas y 2 lápices y deja un margen de 30. El paquete avanzado consume 3 cuadernos, 1 carpeta y 1 lápiz y deja un margen de 35. Se pueden vender como máximo 40 paquetes básicos, 35 de actividades y 45 avanzados. Una escuela ya encargó al menos 20 paquetes básicos, incluidos dentro del límite de venta de ese producto.

La cooperativa quiere elegir cuántos paquetes de cada clase armar para maximizar el margen total. Debe respetar las tres existencias, el pedido mínimo y los máximos de venta. Formule las variables como cantidades enteras y refleje la distinta composición de cada paquete en cada restricción de inventario.

## Formulación de referencia (solo la ve el juez)

$I=\{C,F,L\}$ representa cuadernos, carpetas y lápices; $K=\{B,A,V\}$ representa paquetes básico, actividades y avanzado. $a_{ik}$ es la cantidad del insumo $i$ en el paquete $k$, $s_i$ la existencia, $p_k$ el margen unitario y $u_k$ la demanda máxima. $x_k\in\mathbb Z_{\geq0}$ es el número de paquetes.

$$
\max\sum_{k\in K}p_kx_k\quad\text{s.a.}\quad
\sum_{k\in K}a_{ik}x_k\leq s_i\ (i\in I),\quad
x_B\geq20,\quad 0\leq x_k\leq u_k,\ x_k\in\mathbb Z\ (k\in K).
$$

Requisitos que revisa el juez:

- **R1** (objective): Maximizar margen total de paquetes.
- **R2** (constraint): Restricciones de inventario separadas por cada insumo.
- **R3** (constraint): Máximos de demanda por paquete.
- **R4** (constraint): Mínimo de paquetes básicos.
- **R5** (domain): Variables enteras no negativas.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): La cooperativa quiere elegir cuántos paquetes de cada clase armar para maximizar el margen total
- **U2** (constraint): Respetar las tres existencias
- **U3** (constraint): Respetar el pedido mínimo
- **U4** (constraint): Respetar los máximos de venta
- **U5** (constraint): No se venden fracciones ni se reemplazan insumos faltantes
- **U6** (constraint): No comprar más antes de la campaña
- **U7** (constraint): No superar las existencias de cuadernos
- **U8** (constraint): No superar las existencias de carpetas
- **U9** (constraint): No superar las existencias de lápices
- **U10** (domain): Paquetes enteros y no negativos

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{Maximize} \sum_{i=1}^{3} m_i x_i
U2 -> \sum_{i=1}^{3} s_i x_i \le S
U3 -> \sum_{i=1}^{3} t_i x_i \le T
U4 -> \sum_{i=1}^{3} u_i x_i \le U
U5 -> \sum_{i=1}^{3} v_i x_i \le V
U6 -> \sum_{i=1}^{3} w_i x_i \le W
U7 -> \sum_{i=1}^{3} z_i x_i \le Z
U8 -> x_i \ge 0 \quad \forall i \in [1, 3]

DECISION: aclarar
El enunciado indica que "Se pueden vender como máximo 40 paquetes básicos", pero no especifica si deben ser únicamente de uno o múltiples. Asegúrate de tener en cuenta esta condición cuando formules las restricciones.
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_03-25d96848.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_03-25d96848.jsonl)

## Analista Qwen3 con thinking

Razonó 524 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Maximizar el margen total
- **U2** (constraint): No exceder cuadernos disponibles
- **U3** (constraint): No exceder carpetas disponibles
- **U4** (constraint): No exceder lámparas disponibles
- **U5** (constraint): Máximo 40 paquetes básicos
- **U6** (constraint): Máximo 35 paquetes de actividades
- **U7** (constraint): Máximo 45 paquetes avanzados
- **U8** (constraint): Mínimo 20 paquetes básicos
- **U9** (domain): Paquetes enteros y no negativos

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> max \sum_{P} (g_P - 25) x_P
U2 -> \sum_{P} w_P x_P \le 180
U3 -> \sum_{P} l_P x_P \le 120
U4 -> \sum_{P} c_P x_P \le 170
U5 -> x_P + y_P + z_P \le 40 \quad \forall P \in \{B, A, V\}
U6 -> x_B + y_A + z_V \ge 20
U7 -> x_B + y_A + z_V \le 45
U8 -> x_B + y_A + z_V \le 35
U9 -> x_P, y_P, z_P \in \mathbb{Z} \quad \forall P \in \{B, A, V\}
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_03-ad65b085.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_03-ad65b085.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 1,95

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema, primero definiremos las variables:

- \( x_1 \): número de paquetes básicos que se van a producir.
- \( x_2 \): número de paquetes de actividades que se van a producir.
- \( x_3 \): número de paquetes avanzados que se van a producir.

Luego, estableceremos las restricciones basadas en las necesidades mínimas y máximas de cada tipo de paquete, así como las limitaciones de inventarios:

1. **Paquetes Básicos:**
   - Necesidad mínima: 20 paquetes básicos (incluido el pedido)
   - Máximo permitido: 40 paquetes básicos

2. **Paquetes de Actividades:**
   - Necesidad mínima: Ninguna (no hay restricción específica mencionada)
   - Máximo permitido: 35 paquetes de actividades

3. **Paquetes Avanzados:**
   - Necesidad mínima: Ninguna (no hay restricción específica mencionada)
   - Máximo permitido: 45 paquetes avanzados

4. **Inventario de Cuadernos:**
   - Necesidad mínima: 180 cuadernos
   - Máximo permitido: 180 cuadernos

5. **Inventario de Carpetas:**
   - Necesidad mínima: 120 carpetas
   - Máximo permitido: 120 carpetas

6. **Inventario de Lápices:**
   - Necesidad mínima: 170 lápices
   - Máximo permitido: 170 lápices

Ahora, formulemos las ecuaciones de restricción utilizando estas variables y las condiciones proporcionadas:

### Inventario de Cuadernos:
\[ 2x_1 + x_2 + 3x_3 \geq 180 \]

### Inventario de Carpetas:
\[ x_1 + 2x_2 + x_3 \geq 120 \]

### Inventario de Lápices:
\[ 2x_1 + 2x_2 + x_3 \geq 170 \]

### Paquetes Básicos:
\[ x_1 \geq 20 \]

### Paquetes de Actividades:
\[ x_2 \geq 0 \]

### Paquetes Avanzados:
\[ x_3 \geq 0 \]

### Margen Total:
\[ 25x_1 + 30x_2 + 35x_3 \]

### Maximización del Margen Total:
\[ \text{Maximize} \quad 25x_1 + 30x_2 + 35x_3 \]

### Restricciones:
1. \( 2x_1 + x_2 + 3x_3 \geq 180 \)
2. \( x_1 + 2x_2 + x_3 \geq 120 \)
3. \( 2x_1 + 2x_2 + x_3 \geq 170 \)
4. \( x_1 \geq 20 \)
5. \( x_2 \geq 0 \)
6. \( x_3 \geq 0 \)

### Solución:
Primero, resolvamos las primeras dos restricciones para obtener una solución inicial:

1. \( 2x_1 + x_2 + 3x_3 = 180 \)
2. \( x_1 + 2x_2 + x_3 = 120 \)

Resolviendo estos sistemas de ecuaciones simultáneamente es complicado directamente, por lo que usaremos un método iterativo o programación lineal para encontrar una solución óptima.

Finalmente, verificaremos si esta solución cumple con todas las restricciones y maximiza el margen total. Si no, ajustaremos las variables para cumplir con todas las restricciones y maximizar el margen total.

Este proceso generalmente requiere software de optimización lineal para resolverlo exhaustivamente. Sin embargo, puedes utilizar herramientas como Excel Solver, Python con SciPy, o cualquier otro programa de optimización para realizarlo.
```

</details>

Errores según el juez:

- Las restricciones de inventario están formuladas como desigualdades de tipo >= en lugar de <=, lo cual es fundamentalmente incorrecto. Las restricciones deben reflejar que los insumos utilizados no pueden exceder las existencias disponibles.

### 1 · QLoRA, una llamada (E2) · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): tipos de paquetes.
\(K\): existencias disponibles.
\(M\): margen monetario disponible.

Parámetros:
\(s_i\): cantidad requerida del tipo \(i\) de paquete.
\(u_{ik}\): disponibilidad del tipo \(i\) en la existencia \(k\).
\(c_{ijk}\): costo unitario del tipo \(i\), cantidad \(k\) del tipo \(j\).
\(b_i\): pedido mínimo del tipo \(i\).
\(B_i\): límite de venta del tipo \(i\).

Variables de decisión:
\(x_{ik}\in\mathbb Z_{\ge0}\): número del tipo \(i\) del paquete \(k\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{k\in K}c_{ijk}x_{ik}
\]

Restricciones:
\[
\sum_{i\in I}x_{ik}\le B_k \qquad \forall k\in K
\]
\[
\sum_{k\in K}s_ix_{ik}\le M(b_i-x_{ik})+b_i \qquad \forall i\in I,\ x_{ik}\ge b_i
\]
\[
\sum_{k\in K}u_{ik}x_{ik}\le M(B_i-x_{ik})+B_i \qquad \forall i\in I,\ x_{ik}\ge B_i
\]
```

</details>

Errores según el juez:

- La formulación presenta múltiples errores en la definición de conjuntos, parámetros, variables y restricciones. La función objetivo no refleja el margen de los paquetes, las restricciones de inventario están mal definidas, y no se respetan los requisitos de mínimos y máximos por paquete. La notación y la estructura son inconsistentes con el enunciado.

### 2 · Tres agentes (E3) · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(B\): paquetes básicos.
\(A\): actividades.
\(V\): avanzados.

Parámetros:
\(I_b\): cuadernos disponibles para \(b\in B\).
\(I_a\): carpetas disponibles para \(a\in A\).
\(I_v\): lápices disponibles para \(v\in V\).
\(D_b\): demanda máxima del paquete \(b\).
\(s_b\): margen mínimo del paquete \(b\).
\(C_{ba}\): cantidad requerida del insumo \(a\) para una unidad del paquete \(b\).
\(C_{bv}\): cantidad requerida del insumo \(v\) para una unidad del paquete \(b\).

Variables de decisión:
\(x_b\in\mathbb Z_{\ge s_b}:\) paquetes de tipo \(b\) a producir.
\(u_a\in\mathbb Z_{\ge0}:\) carpetas disponibles del insumo \(a\).
\(u_v\in\mathbb Z_{\ge0}:\) lápices disponibles del insumo \(v\).

Función objetivo:
\[
\max \sum_{b\in B}C_{ba}x_b
\]

Restricciones:
\[
I_bx_b+I_ax_a+I_vx_v\le I_b+s_bD_b
\qquad \forall b\in B
\]
\[
u_a+C_{ba}x_b\ge D_b-s_bD_b
\qquad \forall a\in A,\ \forall b\in B
\]
\[
u_v+C_{bv}x_b\ge D_b-s_bD_b
\qquad \forall v\in V,\ \forall b\in B
\]
\[
x_b\ge s_bu_b
\qquad \forall b\in B
\]
\[
u_a+u_v\le I_a+s_aD_a
\qquad \forall a\in A
\]
\[
x_b\le u_b+s_bD_b
\qquad \forall b\in B
\]
\[
u_a,u_v\in\{0,I_a,s_aD_a\}
\qquad \forall a\in A
\]
```

</details>

Errores según el juez:

- La función objetivo está definida incorrectamente, usando C_{ba}x_b en lugar del margen unitario multiplicado por x_k.
- Las restricciones de inventario no están correctamente formuladas, mezclando variables de decisión y parámetros de forma inconsistente.
- No se refleja la composición de los paquetes en las restricciones de inventario, ni se usa la notación adecuada para los insumos.
- La variable de decisión u_a y u_v no son necesarias y no están definidas correctamente en el contexto del problema.
- La restricción de mínimo de paquetes básicos (R4) no se cumple, ya que no se incluye x_B >= 20.

### 3 · Qwen3 sin thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): tipos de paquetes.
\(K\): estados de inventario disponibles.

Parámetros:
\(s_i\): cantidad requerida del ítem \(i\) en el paquete básico.
\(u_i\): cantidad requerida del ítem \(i\) en el paquete no básico.
\(w_i\): cantidad requerida del ítem \(i\) en el paquete avanzado.
\(c_{ik}\): costo del ítem \(i\) en el estado \(k\).
\(b_k\): oferta mínima del ítem \(i\) en el estado \(k\).
\(B\): monto disponible.

Variables de decisión:
\(x_{ik}\in\mathbb Z_{\ge0}\): número del paquete \(i\) vendido en el estado \(k\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{k\in K}(c_{ik}x_{ik})
\]

Restricciones:
\[
\sum_{i\in I}x_{ik}\le B \qquad \forall k\in K
\]
\[
\sum_{k\in K}s_ix_{ik}\le S \qquad \forall i\in I
\]
\[
\sum_{k\in K}u_ix_{ik}\le U \qquad \forall i\in I
\]
\[
\sum_{k\in K}w_ix_{ik}\le W \qquad \forall i\in I
\]
\[
\sum_{i\in I}x_{ik}-\sum_{i\in I}x_{ik-1}\le b_k-B \qquad \forall i\in I,\ \forall k\in K
\]
\[
x_{ik}\ge b_k-x_{ik-1}+B \qquad \forall i\in I,\ \forall k\in K
\]
\[
\sum_{i\in I}x_{ik}-S_i \le 0 \qquad \forall i\in I
\]
\[
\sum_{i\in I}x_{ik}-U_i \le 0 \qquad \forall i\in I
\]
\[
\sum_{i\in I}x_{ik}-W_i \le 0 \qquad \forall i\in I
\]
\[
x_{ik} \in \mathbb{Z}_{\ge 0} \qquad \forall i\in I,\ \forall k\in K
\]
```

</details>

Errores según el juez:

- La función objetivo está definida como maximizar el costo en lugar del margen, lo cual es incorrecto.
- Las variables de decisión están definidas de manera confusa y no reflejan correctamente los paquetes y sus componentes.
- Las restricciones de inventario no están correctamente formuladas y no reflejan la composición de los paquetes.
- No se incluyen las restricciones de demanda máxima ni el mínimo de paquetes básicos.
- Las variables no están correctamente definidas como enteras no negativas.

### 4 · Qwen3 con thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): tipos de paquetes.
\(K\): estados de inventario: \(g\), "gratuito"; \(w\), "usual"; \(l\), "limitado"; \(c\), "conjuntos".
\(S\): tipos de insumos disponibles: cuadernos, carpetas, lápices.

Parámetros:
\(u_i\): disponibilidad máxima del paquete \(i\).
\(a_{isk}\): requerimiento del paquete \(i\) en estado \(s\).
\(b_i\): oferta mínima del paquete \(i\).
\(C\): margen monetario disponible.
\(M^{max}\): cota máxima para las variables de decisión.

Variables de decisión:
\(x_{iks}\ge0\): número del paquete \(i\) a producir en estado \(s\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{s\in S}a_{is}x_{is}
\]

Restricciones:
\[
\sum_{i\in I}x_{iks}\le u_k \qquad \forall k\in K
\]
\[
\sum_{i\in I}a_{is}x_{iks}\ge b_i \qquad \forall i\in I,\ s\in S
\]
\[
\sum_{i\in I}x_{iks}\le u_k+C \qquad \forall k\in K,\ i\in\{g,w,l,c\}
\]
\[
\sum_{i\in I}x_{gs}+\sum_{i\in I}x_{ws}+\sum_{i\in I}x_{ls}+\sum_{i\in I}x_{lc}\le40 \qquad \forall s\in S
\]
\[
\sum_{i\in I}x_{bg}+\sum_{i\in I}x_{aw}+\sum_{i\in I}x_{vl}\ge20
\]
\[
\sum_{i\in I}x_{bg}+\sum_{i\in I}x_{aw}+\sum_{i\in I}x_{vl}\le45
\]
\[
\sum_{i\in I}x_{bc}+\sum_{i\in I}x_{ab}+\sum_{i\in I}x_{vl}\le35
\]
\[
x_{gs}\le M^{max},\ x_{ws}\le M^{max},\ x_{ls}\le M^{max},\ x_{lc}\le M^{max}
\]
```

</details>

Errores según el juez:

- La función objetivo está definida como la suma de los requerimientos de insumos, no como el margen total de los paquetes. Esto es incorrecto y no refleja el objetivo de maximizar el margen.
- Las restricciones de inventario no están correctamente formuladas. No se reflejan las cantidades de insumos consumidas por cada tipo de paquete, ni se relacionan con las existencias disponibles.
- Las restricciones de demanda máxima no están correctamente definidas. Se usan índices y conjuntos que no coinciden con los del enunciado, y no se reflejan los límites de 40, 35 y 45 paquetes.
- La restricción de mínimo de paquetes básicos está mal formulada. No se refiere correctamente a los paquetes básicos y no se enuncia como una restricción de tipo '≥ 20'.
- Las variables de decisión no están correctamente definidas. Se usan índices y conjuntos que no coinciden con los del enunciado, y no se especifica que las variables deben ser enteras no negativas.
