# opt_09 · Desarrollo habitacional con cuota social

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 0,00 |
| 1 · QLoRA, una llamada (E2) | 0,00 |
| 2 · Tres agentes (E3) | 0,00 |
| 3 · Qwen3 sin thinking | 0,00 |
| 4 · Qwen3 con thinking | 0,00 |

## Enunciado

Una constructora planifica viviendas de tres tipos: casas, departamentos y condominios. Cada tipo puede edificarse como unidad de precio protegido o como unidad estándar. Las cantidades deben ser enteras y pueden dejarse recursos sin utilizar. Un convenio público exige que al menos una cuarta parte de todas las viviendas construidas corresponda a la categoría de precio protegido, independientemente del tipo físico elegido.

Una casa ocupa 120 m², cuesta 90 unidades monetarias de construcción y deja un margen de 20 si es protegida o 45 si es estándar. Un departamento ocupa 70 m², cuesta 65 y deja márgenes de 15 y 35, respectivamente. Un condominio ocupa 100 m², cuesta 110 y deja márgenes de 25 y 50. El terreno admite como máximo 10.000 m² edificados y el presupuesto de construcción es 9.000. Por permisos urbanísticos, pueden edificarse a lo sumo 50 casas, 100 departamentos y 30 condominios. La iniciativa debe contemplar al menos 20 casas y 80 viviendas en total.

Se desea decidir cuántas unidades construir de cada combinación de tipo y categoría para maximizar el margen total. La cuota protegida debe expresarse respecto del total de viviendas realmente construido y los costos de construcción deben imputarse al presupuesto, sin volver a descontarlos de los márgenes ya informados.

## Formulación de referencia (solo la ve el juez)

$I=\{\text{casa, departamento, condominio}\}$, $K=\{P,E\}$ categorías protegida y estándar. $a_i$ área, $c_i$ costo de construcción, $m_{ik}$ margen y $u_i$ máximo por tipo. $x_{ik}\in\mathbb Z_{\geq0}$ es número construido.

$$
\max\sum_{i\in I}\sum_{k\in K}m_{ik}x_{ik}\quad\text{s.a.}\quad
\sum_{i,k}a_ix_{ik}\leq10000,\quad
\sum_{i,k}c_ix_{ik}\leq9000,\quad
\sum_{i,k}x_{ik}\geq80,\quad
\sum_kx_{\text{casa},k}\geq20,\quad
\sum_kx_{ik}\leq u_i\ (i\in I),\quad
4\sum_i x_{iP}\geq\sum_{i,k}x_{ik},\quad x_{ik}\in\mathbb Z_{\geq0}.
$$

Requisitos que revisa el juez:

- **R1** (objective): Maximizar margen total de viviendas por tipo y categoría.
- **R2** (constraint): Restricciones de área y presupuesto de construcción.
- **R3** (constraint): Máximos por tipo físico.
- **R4** (constraint): Mínimo de casas y mínimo total de viviendas.
- **R5** (constraint): Al menos 25% del total construido debe ser protegido.
- **R6** (domain): Variables enteras no negativas.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): Se desea maximizar el margen total
- **U2** (constraint): Al menos una cuarta parte de todas las viviendas construidas corresponda a la categoría de precio protegido
- **U3** (constraint): Las cantidades deben ser enteras y pueden dejarse recursos sin utilizar
- **U4** (constraint): No superar 10.000 m² edificados
- **U5** (constraint): No superar 9.000 unidades monetarias de construcción
- **U6** (constraint): No superar 50 casas
- **U7** (constraint): No superar 100 departamentos
- **U8** (constraint): No superar 30 condominios
- **U9** (constraint): Al menos 20 casas
- **U10** (constraint): Al menos 80 viviendas en total
- **U11** (domain): Hectáreas continuas y no negativas
- **U12** (domain): Márgenes continuos

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{No hay información sobre objetivo específico}
U2 -> \frac{\text{Total viviendas}}{4} \ge \text{Viviendas protegidas}
U3 -> x_i, x_j, x_k \in \mathbb{Z} \quad \forall i, j, k
U4 -> \sum_{i=1}^{10000} x_i \le 10000
U5 -> \sum_{i=1}^{9000} c_i x_i \le 9000
U6 -> \sum_{i=1}^{50} x_i \le 50
U7 -> \sum_{i=1}^{100} x_i \le 100
U8 -> \sum_{i=1}^{30} x_i \le 30
U9 -> \text{Al menos 20 casas}
U10 -> \text{Al menos 80 viviendas en total}
U11 -> x_i, x_j, x_k \ge 0 \quad \forall i, j, k
U12 -> Margenes continuos
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_09-2b026980.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_09-2b026980.jsonl)

## Analista Qwen3 con thinking

Razonó 4120 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Maximizar el margen total
- **U2** (constraint): Al menos 20 casas
- **U3** (constraint): Total de viviendas ≥ 80
- **U4** (constraint): Área ≤ 10.000 m²
- **U5** (constraint): Presupuesto ≤ 9.000
- **U6** (constraint): Número de casas ≤ 50
- **U7** (constraint): Número de departamentos ≤ 100
- **U8** (constraint): Número de condominios ≤ 30
- **U9** (constraint): Categoría protegida ≥ 1/4 del total

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{Maximize } \sum_{H=1}^{50} \sum_{A=1}^{100} \sum_{C=1}^{30} \left( x_H + y_A + z_C \right) \cdot \text{margin}[H][A][C]
U2 -> \sum_{H=1}^{50} x_H + \sum_{A=1}^{100} y_A + \sum_{C=1}^{30} z_C \ge 20
U3 -> \sum_{H=1}^{50} x_H + \sum_{A=1}^{100} y_A + \sum_{C=1}^{30} z_C \ge 80
U4 -> \sum_{H=1}^{50} 120 x_H + \sum_{A=1}^{100} 70 y_A + \sum_{C=1}^{30} 100 z_C \le 10000
U5 -> 9000 \times \left( \sum_{H=1}^{50} x_H + \sum_{A=1}^{100} y_A + \sum_{C=1}^{30} z_C \right) \le 9000
U6 -> x_H \ge 0 \quad \forall H \in \{1, 2, ..., 50\}
U7 -> y_A \ge 0 \quad \forall A \in \{1, 2, ..., 100\}
U8 -> z_C \ge 0 \quad \forall C \in \{1, 2, ..., 30\}

DECISION: aclarar
La restricción U6 necesita especificar cómo se calcula el "total" de viviendas construidas para aplicar la condición de que la cantidad de viviendas protegidas sea al menos la cuarta parte del total.
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_09-9e02ab29.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_09-9e02ab29.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 0,00

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema, vamos a seguir estos pasos:

1) Definimos variables:
   - x = número de casas protegidas
   - y = número de casas estándar
   - z = número de departamentos protegidos
   - w = número de departamentos estándar
   - t = número de condominios protegidos
   - u = número de condominios estándar

2) Creamos ecuaciones basadas en las restricciones dadas:
   - Total de viviendas: x + y + z + w + t + u >= 20 (al menos 20 casas)
   - Total de viviendas totales: x + y + z + w + t + u <= 50 (50 casas)
   - Total de departamentos: z + w + t <= 100 (100 departamentos)
   - Total de condominios: t + u <= 30 (30 condominios)
   - Presupuesto: 90x + 65y + 110z + 65w + 110t + 110u <= 9000 (presupuesto de 9000)

3) Maximizamos el margen total:
   Margen total = 20 * 20 + 15 * 15 + 15 * 15 + 25 * 25 + 50 * 50 + 25 * 25
                = 400 + 225 + 225 + 625 + 2500 + 625
                = 4000

4) Resolvemos el sistema de ecuaciones con Python usando la librería PuLP:

```python
from pulp import *

# Crear el modelo
prob = LpProblem("Maximize_Vivienda", LpMaximize)

# Variables
x = LpVariable('x', lowBound=0, cat='Integer')
y = LpVariable('y', lowBound=0, cat='Integer')
z = LpVariable('z', lowBound=0, cat='Integer')
w = LpVariable('w', lowBound=0, cat='Integer')
t = LpVariable('t', lowBound=0, cat='Integer')
u = LpVariable('u', lowBound=0, cat='Integer')

# Objetivo
prob += 20*20 + 15*15 + 15*15 + 25*25 + 50*50 + 25*25, "Margen_total"

# Restricciones
prob += x + y + z + w + t + u >= 20, "Minutos_casa"
prob += x + y + z + w + t + u <= 50, "Total_casas"
prob += z + w + t <= 100, "Departamentos"
prob += t + u <= 30, "Condominios"
prob += 90*x + 65*y + 110*z + 65*w + 110*t + 110*u <= 9000, "Presupuesto"

# Resolver el modelo
status = prob.solve()

# Imprimir resultados
print(f"Status: {LpStatus[status]}")
for v in prob.variables():
    print(v.name, "=", v.varValue)
```

Este código resuelve el problema utilizando la biblioteca PuLP de Python. Al ejecutarlo, obtendremos el valor óptimo para cada variable y el status del problema.
```

</details>

Errores según el juez:

- La respuesta no contiene una formulación matemática válida. En su lugar, se presenta un código de resolución numérica y una explicación textual, lo que hace que has_formulation sea falso.

### 1 · QLoRA, una llamada (E2) · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): tipos de viviendas.
\(C\): categorías de precios.
\(K\): tipos físicos disponibles.

Parámetros:
\(a_i\): superficie requerida por una vivienda de tipo \(i\).
\(c_i\): costo unitario de una vivienda de tipo \(i\).
\(d_{ik}\): margen disponible de la categoría \(k\) de la vivienda de tipo \(i\).
\(B\): superficie disponible.
\(U\): presupuesto disponible.
\(L_i\): límite de número de viviendas de tipo \(i\).

Variables de decisión:
\(x_{ik}\in\{0,1\}\): vale 1 si se construye una vivienda de tipo \(i\) y categoría \(k\).
\(y_i\ge L_i x_{ik}\): número real de viviendas de tipo \(i\) construidas.

Función objetivo:
\[
\max \sum_{i\in I}\sum_{k\in K}d_{ik}x_{ik}
\]

Restricciones:
\[
\sum_{i\in I}x_{ik}\le L_i \qquad \forall k\in K
\]
\[
\sum_{i\in I}a_ix_{ik}\le B
\]
\[
\sum_{i\in I}cx_{ik}\le U
\]
\[
x_{ik}\le y_i \qquad \forall i\in I,\ \forall k\in K
\]
```

</details>

Errores según el juez:

- Variables de decisión definidas incorrectamente (x_{ik} binarias y y_i como cantidad, lo cual no se alinea con el problema).
- La función objetivo no considera la cantidad de viviendas construidas, solo si se construye o no.
- Las restricciones de área y presupuesto están mal formuladas (usando x_{ik} en lugar de y_i).
- La restricción de cuota protegida no se incluye.
- Dominios de variables incorrectos (x_{ik} ∈ {0,1} en lugar de enteros no negativos).

### 2 · Tres agentes (E3) · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): tipos de viviendas.
\(P\): categorías de precios.

Parámetros:
\(p_i\): costo unitario de la vivienda \(i\).
\(c_{ip}\): costo adicional del precio \(p\) de la vivienda \(i\) siendo protegida.
\(a_{ij}\): capacidad del terreno ocupada por una unidad de la vivienda \(i\) de categoría \(p\).
\(b_{jp}\): presupuesto disponible para la vivienda \(i\) de categoría \(p\).
\(u\): capacidad máxima de terreno.
\(v\): presupuesto máximo de construcción.

Variables de decisión:
\(x_{ij}\ge0\): número de viviendas de la vivienda \(i\) de categoría \(p\) que se construyen protegidas.
\(y_{ij}\ge0\): número de viviendas de la vivienda \(i\) de categoría \(p\) que se construyen estandarizadas.
\(z_i\ge0\): número total de viviendas de la vivienda \(i\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{p\in P}(p_i-c_{ip}x_{ip}-b_{ip}y_{ip})z_i
\]

Restricciones:
\[
\sum_{i\in I}\sum_{p\in P}x_{ip}+\sum_{i\in I}\sum_{p\in P}y_{ip}=z_i
\qquad \forall i\in I
\]
\[
\sum_{i\in I}\sum_{p\in P}a_{ip}x_{ip}+\sum_{i\in I}\sum_{p\in P}b_{ip}y_{ip}\le u
\qquad \forall p\in P
\]
\[
\sum_{i\in I}\sum_{p\in P}a_{ip}x_{ip}+\sum_{i\in I}\sum_{p\in P}b_{ip}y_{ip}\le v
\qquad \forall p\in P
\]
\[
\sum_{i\in I}x_{ip}+\sum_{i\in I}y_{ip}\ge z_i
\qquad \forall p\in P
\]
\[
\sum_{i\in I}z_i=v
\]
\[
\sum_{i\in I}x_{ip}\ge u/4 \qquad \forall p\in P
\]
\[
\sum_{i\in I}y_{ip}\ge (v-u)/4
\qquad \forall p\in P
\]
\[
\sum_{i\in I}z_i\ge20
\qquad \sum_{i\in I}z_i\ge80
\]
```

</details>

Errores según el juez:

- La formulación presenta múltiples errores esenciales en la definición de variables, parámetros y restricciones. Las variables de decisión no están correctamente definidas ni relacionadas con el problema original. La función objetivo no refleja el margen total correctamente, sino que parece mezclar costos y presupuestos de forma incorrecta. Las restricciones de área y presupuesto están mal formuladas y no reflejan las condiciones del problema. La restricción de al menos 25% de viviendas protegidas está completamente mal formulada. Las variables no están definidas como enteras no negativas, violando R6.

### 3 · Qwen3 sin thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): tipos de viviendas.
\(K\): categorías de protección.

Parámetros:
\(a_i\): área ocupada por una unidad \(i\).
\(c_i\): costo unitario de una unidad \(i\).
\(d_{ik}\): margen disponible de la categoria \(k\) de la vivienda \(i\).
\(B\): presupuesto de construcción.
\(L\): superficie máxima disponible.

Variables de decisión:
\(x_i\in\{0,1\}\): vale 1 si se construye una unidad \(i\).
\(u_k\in\mathbb Z\): número de viviendas de la categoria \(k\) protegidas.

Función objetivo:
\[
\max \sum_{i\in I}\sum_{k\in K}(d_{ik}u_kc_i)
\]

Restricciones:
\[
\sum_{i\in I}x_i=B
\]
\[
\sum_{i\in I}a_ix_i\le B
\]
\[
\sum_{i\in I}d_{ik}ux_k\ge\frac IB
\qquad \forall k\in K
\]
\[
\sum_{i\in I}x_i\ge L
\]
\[
\sum_{i\in I}a_ix_i\le B
\]
\[
\sum_{i\in I}d_{ik}ux_k\ge\frac BL
\qquad \forall k\in K
\]
\[
0\le u_k\le Lx_k \qquad \forall k\in K
\]
```

</details>

Errores según el juez:

- La formulación no representa correctamente las variables de decisión, usando x_i binarias y u_k en lugar de x_{ik} enteras no negativas.
- La función objetivo está mal definida, multiplicando incorrectamente d_{ik}, u_k y c_i, en lugar de sumar d_{ik}x_{ik} para maximizar el margen total.
- Las restricciones no reflejan correctamente las limitaciones de área, presupuesto, mínimos por tipo y la cuota de viviendas protegidas.
- La formulación no incluye las variables de decisión ni parámetros necesarios para representar el problema original.

### 4 · Qwen3 con thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): tipos de viviendas.
\(J\): categorías de protección.
\(K\): superficies disponibles.

Parámetros:
\(p_i\): costo unitario.
\(c_i\): beneficio por unidad.
\(a_{ik}\): margen disponible de la categoria \(j\) de la vivienda \(i\).
\(B\): presupuesto.
\(L\): superficie máxima.

Variables de decisión:
\(x_i\in\mathbb Z_{\ge0}\): número de viviendas de tipo \(i\).
\(y_j\in\mathbb Z_{\ge0}\): número de viviendas de categoria \(j\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{j\in J}(p_ix_i+c_jy_j)a_{ij}
\]

Restricciones:
\[
\sum_{i\in I}x_i=\sum_{i\in I}Lx_i
\]
\[
\sum_{i\in I}p_ix_i\le B
\]
\[
\sum_{i\in I}a_{ik}x_i\ge Ly_k \qquad \forall k\in K
\]
```

</details>

Errores según el juez:

- La formulación presenta errores esenciales en la definición de variables, en la función objetivo y en las restricciones. Las variables de decisión no representan correctamente las combinaciones de tipo y categoría, la función objetivo no refleja el margen total correctamente, y las restricciones no capturan adecuadamente las limitaciones del problema.
