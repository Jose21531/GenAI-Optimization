# opt_05 · Dotación semanal con descansos consecutivos

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 0,00 |
| 1 · QLoRA, una llamada (E2) | 5,00 |
| 2 · Tres agentes (E3) | 0,00 |
| 3 · Qwen3 sin thinking | 0,00 |
| 4 · Qwen3 con thinking | 0,00 |

## Enunciado

Una tienda opera de lunes a domingo y necesita decidir cuántos vendedores comienzan su jornada semanal cada día. Quien inicia un día trabaja cinco días consecutivos y luego descansa los dos siguientes; el ciclo continúa de una semana a otra. Por ejemplo, una persona que empieza el sábado atiende sábado, domingo, lunes, martes y miércoles. Cada vendedor sigue exactamente uno de los siete patrones posibles, identificado por su día de inicio.

Los mínimos de vendedores presentes de lunes a domingo son 14, 18, 20, 25, 30, 28 y 22. El costo semanal por vendedor es de 500 unidades monetarias si inicia de lunes a viernes y de 550 si inicia sábado o domingo, considerando el suplemento correspondiente. La tienda puede contratar hasta 45 vendedores en total; cualquier exceso de cobertura en un día está permitido. No existen empleados compartidos con otras sucursales y las cantidades contratadas deben ser enteras.

La gerencia busca determinar cuántas personas asignar a cada patrón de inicio para cumplir los siete mínimos diarios con el menor costo semanal. La cobertura de un día debe sumar solamente a quienes efectivamente trabajan ese día, incluidos los turnos que comenzaron durante la semana anterior y cruzan el límite entre domingo y lunes.

## Formulación de referencia (solo la ve el juez)

$D=\{1,\ldots,7\}$ enumera lunes a domingo. $a_{ds}=1$ si el patrón que empieza el día $s$ trabaja el día $d$ dentro de un ciclo de siete días (cinco días consecutivos), y 0 en otro caso. $r_d$ es el mínimo diario, $c_s$ el costo por empleado y $H=45$ el máximo contratado. $x_s\in\mathbb Z_{\geq0}$ indica personas que inician en $s$.

$$
\min\sum_{s\in D}c_sx_s\quad\text{s.a.}\quad
\sum_{s\in D}a_{ds}x_s\geq r_d\ (d\in D),\quad
\sum_{s\in D}x_s\leq H,\quad x_s\in\mathbb Z_{\geq0}\ (s\in D).
$$

Requisitos que revisa el juez:

- **R1** (objective): Minimizar costo semanal de vendedores por patrón de inicio.
- **R2** (constraint): Cobertura mínima cada día considerando patrón cíclico de 5 días trabajados y 2 libres.
- **R3** (constraint): Máximo total de vendedores.
- **R4** (domain): Variables enteras no negativas por patrón.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): La gerencia busca determinar cuántas personas asignar a cada patrón de inicio para cumplir los siete mínimos diarios con el menor costo semanal
- **U2** (constraint): Mínimos de vendedores presentes de lunes a domingo son 14, 18, 20, 25, 30, 28 y 22
- **U3** (constraint): Cada vendedor sigue exactamente uno de los siete patrones posibles, identificado por su día de inicio
- **U4** (constraint): El costo semanal por vendedor es de 500 unidades monetarias si inicia de lunes a viernes y de 550 si inicia sábado o domingo, considerando el suplemento correspondiente
- **U5** (constraint): La tienda puede contratar hasta 45 vendedores en total; cualquier exceso de cobertura en un día está permitido
- **U6** (constraint): No existen empleados compartidos con otras sucursales y las cantidades contratadas deben ser enteras
- **U7** (domain): Cuantos vendedores asignar a cada patrón de inicio deben ser enteros y no negativos

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{Gerencia busca minimizar coste semanal}
U2 -> 14 \leq V_1 \leq 18
U3 -> 18 \leq V_2 \leq 20
U4 -> 20 \leq V_3 \leq 25
U5 -> 25 \leq V_4 \leq 30
U6 -> 30 \leq V_5 \leq 28
U7 -> 28 \leq V_6 \leq 22
U8 -> \sum_{i=1}^{6} V_i = 45
U9 -> V_i \in \mathbb{Z}^+ \quad \forall i \in [1, 6]
U10 -> \sum_{i=1}^{6} x_i = 45
U11 -> x_i \in \mathbb{Z}^+ \quad \forall i \in [1, 6]

DECISION: aclarar
U1 -> "El costo semanal por vendedor" debería especificarse más claramente.
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_05-a307f623.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_05-a307f623.jsonl)

## Analista Qwen3 con thinking

Razonó 2245 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Minimizar el costo semanal total
- **U2** (constraint): Lunes tiene al menos 14 vendedores
- **U3** (constraint): Martes tiene al menos 18 vendedores
- **U4** (constraint): Miércoles tiene al menos 20 vendedores
- **U5** (constraint): Jueves tiene al menos 25 vendedores
- **U6** (constraint): Viernes tiene al menos 30 vendedores
- **U7** (constraint): Sábado tiene al menos 28 vendedores
- **U8** (constraint): Domingo tiene al menos 22 vendedores
- **U9** (domain): Vendedores enteros y no negativos

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \min \sum_{D=1}^{7} 500 x_D + \sum_{D=1}^{7} 550 (1 - x_D) * (D % 2 == 0)
U2 -> x_D \ge 14 \quad \forall D = 1, 2, ..., 7
U3 -> x_D \ge 18 \quad \forall D = 2, 3, ..., 7
U4 -> x_D \ge 20 \quad \forall D = 3, 4, ..., 7
U5 -> x_D \ge 25 \quad \forall D = 4, 5, ..., 7
U6 -> x_D \ge 30 \quad \forall D = 5, 6, 7
U7 -> x_D \ge 28 \quad \forall D = 6, 7
U8 -> x_D \ge 22 \quad \forall D = 7
U9 -> x_D \in \{0, 1\} \quad \forall D = 1, 2, ..., 7
U10 -> \sum_{D=1}^{7} x_D \le 45
U11 -> x_D \ge 0 \quad \forall D = 1, 2, ..., 7
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_05-1bd7b975.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_05-1bd7b975.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 0,00

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema, necesitamos seguir estos pasos:

1) **Definición del Problema**: 
   - Hay 7 patrones de inicio (lunes a viernes vs sábado/domingo).
   - Se requiere cubrir al menos 7 días laborables.
   - Coste por vendedor:
     - $500 por día de lunes a viernes.
     - $550 por día de sábado/domingo.
   - Máximo número de vendedores: 45.

2) **Análisis de Datos**:
   - Mínimos de vendedores por día: 14, 18, 20, 25, 30, 28, 22.
   - Costo por vendedor: $500 (lunes a viernes), $550 (sábado/domingo).

3) **Modelo Matemático**:
   - Definiremos variables como `x` para el número de vendedores que inician el día lunes a viernes y `y` para los que iniciaran el día sábado/domingo.
   - La ecuación general sería: `500(x + y) = 45`.

4) **Restricciones**:
   - Total de vendedores: `x + y <= 45`.
   - Algunos mínimos de vendedores: `min(x) >= 14`, `min(y) >= 18`, `min(x + y) >= 20`, `min(2 * x) >= 25`, `min(2 * y) >= 30`, `min(3 * x) >= 28`, `min(3 * y) >= 22`.

5) **Solución**:
   - Primero resolvemos la ecuación matemática básica: `x + y = 9`.
   - Luego aplicamos las restricciones de mínimos de vendedores.

6) **Implementación**:
   - Utilizaremos un programa de optimización lineal para resolver esta situación.

### Ejemplo de Implementación

```python
from scipy.optimize import linprog

# Coeficientes de la función objetivo
c = [-500, -550]

# Restricciones
A_eq = [[1, 1], [1, 0], [0, 1]]  # x + y = 9
b_eq = [45]  # Máximo 45 vendedores

# Mínimos de vendedores
A_ineq = [[-1, 1], [-1, 0], [0, -1], [-1, 0], [0, -1], [0, -1], [-1, 0]]
b_ineq = [14, 18, 20, 25, 30, 28, 22]

# Resolver el problema
res = linprog(c, A_eq=A_eq, b_eq=b_eq, A_ub=A_ineq, b_ub=b_ineq)

print("Número de vendedores:", int(res.x[0]), "vendedores lunes a viernes")
print("Número de vendedores:", int(res.x[1]), "vendedores sábado/domingo")
```

Este código utiliza `scipy.optimize.linprog` para resolver el problema de optimización lineal. Los parámetros `c`, `A_eq`, `b_eq`, `A_ineq`, y `b_ineq` se utilizan para definir la función objetivo y las restricciones del problema.

El resultado proporcionará el número mínimo de vendedores necesarios para cumplir con todos los requisitos y minimizar el costo semanal.
```

</details>

Errores según el juez:

- La formulación no existe. El candidato propuso un modelo incorrecto que no representa el problema original, incluyendo variables incorrectas (x e y en lugar de x_s por patrón), restricciones inválidas y una función objetivo incorrecta.

### 1 · QLoRA, una llamada (E2) · 5,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(D\): días de la semana.
\(K\): patrones de inicio.

Parámetros:
\(m_d\): mínimo de vendedores requeridos el día \(d\).
\(c_k\): costo de un vendedor con patrón \(k\).
\(a_{dk}\in\{0,1\}\): vale 1 si el patrón \(k\) trabaja el día \(d\).

Variables de decisión:
\(x_k\in\mathbb Z_{\ge0}\): número de vendedores asignados al patrón \(k\).

Función objetivo:
\[
\min \sum_{k\in K}c_kx_k
\]

Restricciones:
\[
\sum_{k\in K}a_{dk}x_k\ge m_d \qquad \forall d\in D
\]
```

</details>

Errores según el juez:

- (sin errores fatales)

### 2 · Tres agentes (E3) · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(D\): días de la semana.
\(P\): patrones de inicio disponibles.

Parámetros:
\(c_p\): costo por vendedor según su patrón \(p\).
\(b_d\): mínimo requerimiento de vendedores del día \(d\).
\(u\): máximo número de vendedores a contratar.

Variables de decisión:
\(x_{dp}\in\{0,1\}\): vale 1 si el vendedor \(p\) trabaja el día \(d\).

Función objetivo:
\[
\min \sum_{d\in D}\sum_{p\in P}c_px_{dp}
\]

Restricciones:
\[
\sum_{p\in P}x_{dp}=1 \qquad \forall d\in D
\]
\[
\sum_{d\in D}x_{dp}\ge b_d \qquad \forall p\in P
\]
\[
\sum_{d\in D}x_{dp}\le u \qquad \forall p\in P
\]
\[
\sum_{p\in P}x_{dp}\sum_{k=p+1}^{p+\delta-1}x_{dk}\le u
\qquad \forall d\in D,\ \delta\in\{1,2\}
\]
\[
\sum_{d\in D}x_{dp}\in\mathbb Z
\]
```

</details>

Errores según el juez:

- La variable de decisión está mal definida: x_{dp} indica si un vendedor p trabaja en día d, pero no representa la cantidad de vendedores asignados a un patrón de inicio.
- La función objetivo está definida sobre x_{dp} que no representa la cantidad de vendedores, sino su presencia en un día, lo que hace que el objetivo esté mal formulado.
- Las restricciones no modelan correctamente la relación entre patrones de inicio y cobertura diaria. La restricción que menciona 'sum_{p}x_{dp}=1' es inválida y no tiene sentido en el contexto del problema.
- La variable de decisión no es entera no negativa por patrón, sino binaria y mal definida, violando R4.
- La formulación no modela el ciclo de 5 días trabajados y 2 días libres, esencial para R2.

### 3 · Qwen3 sin thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): días de la semana.
\(S\): siete patrones de inicio disponibles.

Parámetros:
\(c_{is}\): costo por vendedor del patrón \(s\) el día \(i\).
\(b_i\): mínimo requerimiento de vendedores del día \(i\).
\(B\): máximo número de vendedores a contratar.

Variables de decisión:
\(x_{is}\in\{0,1\}\): vale 1 si se contrata el vendedor \(s\) el día \(i\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{s\in S} c_{is}x_{is}
\]

Restricciones:
\[
\sum_{s\in S}x_{is}\ge b_i \qquad \forall i\in I
\]
\[
\sum_{i\in I}x_{is}\le B \qquad \forall s\in S
\]
\[
\sum_{s\in S}x_{is}\le 7 \qquad \forall i\in I
\]
\[
\sum_{i\in I}x_{is}\ge \sum_{s\in S}b_s x_{is} \qquad \forall s\in S
\]
```

</details>

Errores según el juez:

- La variable de decisión está mal definida: x_{is} representa contratar un vendedor en el día i con patrón s, no un vendedor que inicia en s.
- La función objetivo está mal definida: el costo depende del patrón de inicio, no de cada día individual.
- Las restricciones no modelan correctamente la cobertura cíclica de 5 días trabajados y 2 libres.
- La restricción de máximo total de vendedores está mal definida y no corresponde al problema.

### 4 · Qwen3 con thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(D\): días de la semana.
\(K\): patrones de inicio.

Parámetros:
\(c_d\): costo por vendedor para el día \(d\).
\(u_d\): mínimo de vendedores requeridos el día \(d\).
\(b_k\): capacidad máxima de vendedores disponibles para el patrón \(k\).
\(a_{dk}\in\{0,1\}\): vale 1 si el patrón \(k\) trabaja el día \(d\).

Variables de decisión:
\(x_k\in\{0,1\}\): vale 1 si se selecciona el patrón \(k\).

Función objetivo:
\[
\min \sum_{k\in K} c_d x_k u_d
\]

Restricciones:
\[
\sum_{k\in K} a_{dk}x_k\le b_k \qquad \forall d\in D
\]
\[
\sum_{k\in K}x_k=u_D
\]
\[
\sum_{d\in D}a_{dk}x_k\ge u_d \qquad \forall k\in K
\]
```

</details>

Errores según el juez:

- La variable de decisión x_k está definida como binaria (0-1), pero el problema requiere que x_s sea una cantidad entera no negativa de vendedores por patrón, no una selección binaria de patrones.
- La función objetivo está mal definida: no representa el costo total, sino un producto incorrecto entre costo, variable de decisión y requerimiento diario.
- Las restricciones no modelan correctamente la cobertura mínima diaria, la relación entre patrones y días de trabajo, ni el límite máximo de vendedores.
- La notación y la lógica de las restricciones son inconsistentes con el enunciado del problema.
