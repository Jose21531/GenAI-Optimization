# opt_13 · Camino de inspección obligatoria

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 2,93 |
| 1 · QLoRA, una llamada (E2) | 1,80 |
| 2 · Tres agentes (E3) | 1,54 |
| 3 · Qwen3 sin thinking | 2,25 |
| 4 · Qwen3 con thinking | 1,80 |

## Enunciado

Un vehículo debe viajar desde el depósito A hasta el terminal E por una red de caminos dirigidos. Hay tres nodos intermedios, B, C y D, y todos los costos de arco son positivos. Antes de llegar al terminal, el vehículo debe detenerse en C para realizar una inspección técnica. Puede pasar por otros nodos, pero no puede recorrer una vía en sentido contrario ni utilizar una conexión que no figure entre las opciones disponibles.

Las conexiones permitidas y sus costos son: A hacia B cuesta 4; A hacia C cuesta 7; B hacia C cuesta 2; B hacia D cuesta 6; C hacia D cuesta 3; C hacia E cuesta 8; y D hacia E cuesta 2. Cada tramo se paga una vez cuando se selecciona. La red no contiene ciclos dirigidos. La inspección se realiza exactamente una vez al atravesar C, sin un cargo adicional, y el costo del recorrido corresponde solo a los arcos utilizados.

La empresa necesita seleccionar un camino conectado de A a E que pase por C y minimice el costo de viaje. La formulación debe imponer salida del origen, llegada al destino y continuidad en los nodos intermedios, además de la visita obligatoria. Indique decisiones binarias por arco, manteniendo el requisito de inspección separado de la conservación ordinaria del flujo.

## Formulación de referencia (solo la ve el juez)

$N=\{A,B,C,D,E\}$, $\mathcal A$ es el conjunto de arcos dirigidos descritos, $c_{ij}$ es su costo y $x_{ij}\in\{0,1\}$ indica uso. Se define $b_A=1$, $b_E=-1$ y $b_i=0$ en los otros nodos.

$$
\min\sum_{(i,j)\in\mathcal A}c_{ij}x_{ij}\quad\text{s.a.}\quad
\sum_{j:(i,j)\in\mathcal A}x_{ij}-\sum_{j:(j,i)\in\mathcal A}x_{ji}=b_i\ (i\in N),\quad
\sum_{i:(i,C)\in\mathcal A}x_{iC}=1,\quad
x_{ij}\in\{0,1\}\ ((i,j)\in\mathcal A).
$$

Requisitos que revisa el juez:

- **R1** (objective): Minimizar costo de arcos seleccionados.
- **R2** (constraint): Formar un camino dirigido de A a E mediante conservación de flujo.
- **R3** (constraint): Pasar obligatoriamente por C exactamente una vez.
- **R4** (constraint): Usar solo arcos disponibles.
- **R5** (domain): Decisiones binarias por arco.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): Un vehículo debe viajar desde el depósito A hasta el terminal E por una red de caminos dirigidos
- **U2** (objective): Hay tres nodos intermedios, B, C y D, y todos los costos de arco son positivos
- **U3** (objective): Antes de llegar al terminal, el vehículo debe detenerse en C para realizar una inspección técnica
- **U4** (objective): Puede pasar por otros nodos, pero no puede recorrer una vía en sentido contrario ni utilizar una conexión que no figure entre las opciones disponibles
- **U5** (objective): Las conexiones permitidas y sus costos son: A hacia B cuesta 4; A hacia C cuesta 7; B hacia C cuesta 2; B hacia D cuesta 6; C hacia D cuesta 3; C hacia E cuesta 8; y D hacia E cuesta 2
- **U6** (objective): Cada tramo se paga una vez cuando se selecciona
- **U7** (objective): La red no contiene ciclos dirigidos
- **U8** (objective): La inspección se realiza exactamente una vez al atravesar C, sin un cargo adicional, y el costo del recorrido corresponde solo a los arcos utilizados
- **U9** (constraint): La empresa necesita seleccionar un camino conectado de A a E que pase por C y minimice el costo de viaje
- **U10** (constraint): La formulación debe imponer salida del origen, llegada al destino y continuidad en los nodos intermedios, además de la visita obligatoria
- **U11** (domain): Decisiones binarias por arco, manteniendo el requisito de inspección separado de la conservación ordinaria del flujo

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> U2 -> U3 -> U4 -> U5 -> U6 -> U7 -> U8 -> U9 -> U10 -> U11
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_13-c8b530ea.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_13-c8b530ea.jsonl)

## Analista Qwen3 con thinking

Razonó 618 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Minimizar el costo total
- **U2** (constraint): Salida del origen A
- **U3** (constraint): Llegada al destino E
- **U4** (constraint): Continuidad en nodos intermedios
- **U5** (constraint): Visita obligatoria en C
- **U6** (constraint): No recorrer vías en sentido inverso
- **U7** (constraint): No ciclos dirigidos
- **U8** (domain): Decisiones binarias por arco

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \min \sum_{(i,j) \in \text{costos}} c_{ij} x_{ij}
U2 -> \sum_{i \in \{A, B, C, D, E\}} x_i = 1
U3 -> \sum_{i \in \{B, C, D, E\}} x_i - \sum_{i \in \{A, B, C, D, E\}} x_i = 1
U4 -> \sum_{i \in \{C, D, E\}} x_i - \sum_{i \in \{A, B, C, D, E\}} x_i = 1
U5 -> \sum_{i \in \{A, B, C, D, E\}} x_i \le 1
U6 -> \sum_{i \in \{A, B, C, D, E\}} x_i \ge 1
U7 -> \sum_{i \in \{A, B, C, D, E\}} x_i = 1
U8 -> x_i \in \{0, 1\} \quad \forall i \in \{A, B, C, D, E\}

DECISION: aclarar
El enunciado menciona que "la inspección se realiza exactamente una vez al atravesar C", lo cual podría implicar que hay una condición adicional que no está incluida en el análisis actual. Para completar la formulación, necesitaríamos agregar una restricción que asegure que solo se realiza la inspección en C una vez.
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_13-13e59866.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_13-13e59866.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 2,93

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema de optimización de ruta, podemos usar un algoritmo de programación lineal o un algoritmo genético, dependiendo de la complejidad y el tamaño de la red. Aquí te presento cómo podrías estructurar tu modelo matemático:

### Variables Binarias:
- \( x_{ij} \): Variable binaria que indica si hay una ruta directa desde nodo i hasta nodo j.
- \( y_c \): Variable binaria que indica si se realiza la inspección en el nodo C (1 si realiza, 0 si no).

### Restricciones:
1. **Salida del Origen**:
   - Siempre hay una salida desde el nodo A.
     \[
     \sum_{i \in N} x_{Ai} = 1
     \]
     Donde \(N\) es el conjunto de nodos.

2. **Llegada al Destino**:
   - Siempre hay una llegada al nodo E.
     \[
     \sum_{j \in N} x_{Ej} = 1
     \]

3. **Continuidad en Nodos Intermedios**:
   - Para cada nodo i diferente de A y E, siempre hay una entrada y una salida.
     \[
     \sum_{j \in N} x_{Aj} + \sum_{j \in N} x_{i,j} = 1 \quad \text{para todo } i \neq A, E
     \]

4. **Visita Obligatoria en C**:
   - Se realiza la inspección en C.
     \[
     y_c = 1
     \]

5. **Costo Minimizado**:
   - El costo total de la ruta es la suma de los costos de los arcos utilizados.
     \[
     \min \sum_{(i,j) \in E} w_{ij} x_{ij}
     \]
     donde \(w_{ij}\) es el costo del arco (A->B=4, A->C=7, B->C=2, B->D=6, C->D=3, C->E=8, D->E=2).

### Modelo Matemático

\[
\begin{align*}
& \text{Minimize} & & \sum_{(i,j) \in E} w_{ij} x_{ij} \\
& \text{Subject to} & & \sum_{j \in N} x_{Aj} + \sum_{j \in N} x_{i,j} = 1 \quad \forall i \neq A, E \\
& & & \sum_{j \in N} x_{Ai} = 1 \quad \forall i \neq A \\
& & & \sum_{j \in N} x_{Ej} = 1 \quad \forall j \neq E \\
& & & y_c = 1 \\
& & & x_{ij} \in \{0, 1\} \quad \forall (i,j) \in E \\
& & & y_c \in \{0, 1\}
\end{align*}
\]

Donde:
- \(x_{ij}\) indica si existe una ruta directa desde i hasta j.
- \(y_c\) indica si se realiza la inspección en C.

Este modelo proporciona una forma algebraica de representar el problema y permite su resolución utilizando técnicas como el método simplex o heurísticas como el algoritmo genético.
```

</details>

Errores según el juez:

- La formulación no impone correctamente la continuidad de flujo (R2) ni la visita obligatoria a C (R3). Las restricciones de continuidad son incorrectas y la variable y_c no está vinculada al flujo.

### 1 · QLoRA, una llamada (E2) · 1,80

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(N\): nodos.
\(E\subseteq N\times N\): aristas dirigidas.
\(s\in N\): origen.
\(t\in N\): destino.

Parámetros:
\(c_{ij}\): costo de la arista \((i,j)\in E\).

Variables de decisión:
\(x_{ij}\in\{0,1\}\}: vale 1 si se utiliza la arista \((i,j)\).
\(y_i\in\{0,1\}\): vale 1 si se visita el nodo \(i\).

Función objetivo:
\[
\min \sum_{(i,j)\in E}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{j:(i,j)\in E}x_{ij}=1 \qquad \forall i\in N
\]
\[
\sum_{i:(i,j)\in E}x_{ij}=1 \qquad \forall j\in N
\]
\[
x_{sj}=1,\ x_{tn}=1
\]
\[
y_i-y_j+|N|x_{ij}\le |N|-1 \qquad \forall(i,j)\in E,\ i\ne j
\]
\[
y_i+y_j-|N|x_{ij}\le |N|-1 \qquad \forall(i,j)\in E,\ i=j
\]
```

</details>

Errores según el juez:

- La formulación incluye variables de decisión adicionales (y_i) que no están en el gold y no resuelven el requisito de visita obligatoria en C. Las restricciones de flujo no son correctas y no garantizan un camino único de A a E. La restricción de pasar por C exactamente una vez no está presente.

### 2 · Tres agentes (E3) · 1,54

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(N\): nodos.
\(C=\{(i,j)\in N\times N:i<j\}\): arcos bidireccionados.
\(s\in N\): origen.
\(t\in N\): destino.

Parámetros:
\(c_{ij}\): costo de la arista \((i,j)\in C\).

Variables de decisión:
\(x_{ij}\in\{0,1\}\): vale 1 si se utiliza la arista \((i,j)\).
\(u_i\in\mathbb Z_{\ge0}\): número de veces que \(i\) se visita.

Función objetivo:
\[
\min \sum_{(i,j)\in C}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{j:(i,j)\in C}x_{ij}=1 \qquad \forall i\in N
\]
\[
\sum_{i:(i,j)\in C}x_{ij}=1 \qquad \forall j\in N
\]
\[
\sum_{i:(i,j)\in C}x_{ij}-\sum_{i:(j,i)\in C}x_{ji}=1-u_j-u_s \qquad \forall j\in N
\]
\[
u_s+u_t-2\sum_{i\in N}x_{si}\le1
\]
\[
u_s+u_t-2\sum_{i\in N}x_{ti}\ge1
\]
\[
\sum_{i\in N}x_{si}+\sum_{i\in N}x_{ti}=1
\]
\[
u_s+u_t-2\sum_{i\in N}x_{ci}\le1
\]
\[
u_s+u_t-2\sum_{i\in N}x_{ci}\ge1
\]
\[
\sum_{i\in N}x_{ci}+\sum_{i\in N}x_{ti}=1
\]
```

</details>

Errores según el juez:

- La formulación presenta restricciones contradictorias y no modela correctamente la conservación de flujo ni la visita obligatoria a C. Además, define arcos como bidireccionales cuando el problema especifica que son dirigidos.

### 3 · Qwen3 sin thinking · 2,25

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(N\): nodos.
\(E\subseteq N\times N\): arcos dirigidos.
\(s\in N\): origen.
\(t\in N\): destino.

Parámetros:
\(c_{ij}\): costo del arco \((i,j)\in E\).

Variables de decisión:
\(x_{ij}\in\{0,1\}\): vale 1 si se utiliza el arco \((i,j)\).
\(u_i\ge0\): número de veces que \(i\) se visita durante la ruta.

Función objetivo:
\[
\min \sum_{(i,j)\in E}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{j:(i,j)\in E}x_{ij}=1 \qquad \forall i\in N
\]
\[
\sum_{i:(i,j)\in E}x_{ij}=1 \qquad \forall j\in N
\]
\[
u_s=1 \qquad u_t=0
\]
\[
u_i-u_j+|N|(x_{ji}-x_{ij})\le |N|-1 \qquad \forall(i,j)\in E,\ i\ne j
\]
\[
\sum_{j:(i,j)\in E}x_{ij}\le1 \qquad \forall i\in\{s,t\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\le1 \qquad \forall j\in\{s,t\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall i\in\{b,c,d\}
\]
\[
\sum_{j:(i,j)\in E}x_{ij}\ge1 \qquad \forall i\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b,c,d\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in\{b
```

</details>

Errores según el juez:

- La formulación contiene restricciones redundantes y no cumple con la lógica de conservación de flujo. La restricción de pasar exactamente por C una vez no está implementada. La formulación incluye variables de decisión adicionales (u_i) que no se mencionan en el enunciado y no están justificadas. La formulación no representa correctamente un camino dirigido de A a E.

### 4 · Qwen3 con thinking · 1,80

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(N\): nodos.
\(E\subseteq N\times N\): aristas dirigidas.
\(s\in N\): origen.
\(t\in N\): destino.
\(C\): nodos intermedios.

Parámetros:
\(c_{ij}\): costo de la arista \((i,j)\in E\).
\(u_i\in\mathbb Z_{\ge0}\): número de veces que \(i\) se visita.

Variables de decisión:
\(x_{ij}\in\{0,1\}\): vale 1 si se utiliza la arista \((i,j)\).
\(u_i\in\mathbb Z_{\ge0}\): número de veces que \(i\) se visita.
\(y_{ij}\in\{0,1\}\): vale 1 si se utiliza la arista \((i,j)\) en el sentido correcto.

Función objetivo:
\[
\min \sum_{(i,j)\in E}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{j:(i,j)\in E}x_{ij}=1 \qquad \forall i\in N
\]
\[
\sum_{i:(i,j)\in E}x_{ij}-\sum_{i:(j,i)\in E}x_{ij}=1 \qquad \forall j\in N
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\le1 \qquad \forall j\in N
\]
\[
\sum_{i:(i,j)\in E}x_{ij}\ge1 \qquad \forall j\in N
\]
\[
u_s=1,\ u_t=0,\ \sum_{i\in N}u_i=1
\]
\[
y_{ij}\le(1-u_i)x_{ij}\qquad \forall(i,j)\in E,\ i\in C
\]
\[
y_{ij}\le(1-u_j)x_{ij}\qquad \forall(i,j)\in E,\ j\in C
\]
```

</details>

Errores según el juez:

- Restricciones de flujo incorrectas y contradictorias; no se garantiza un camino único ni la continuidad en los nodos intermedios. La restricción de pasar exactamente una vez por C no se implementa correctamente.
