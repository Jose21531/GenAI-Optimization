# opt_14 · Flujo máximo en una red de abastecimiento

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 0,00 |
| 1 · QLoRA, una llamada (E2) | 0,30 |
| 2 · Tres agentes (E3) | 0,00 |
| 3 · Qwen3 sin thinking | 0,30 |
| 4 · Qwen3 con thinking | 0,30 |

## Enunciado

Un organismo de emergencia transporta agua desde una estación S hacia un depósito final T por una red dirigida. Puede repartir el caudal entre distintas rutas y los nodos intermedios A, B y C no consumen agua: todo lo que entra en ellos debe salir. La cantidad que llegará a T no está predeterminada; el objetivo es transportarla tan grande como lo permita la capacidad conjunta de los arcos. No existen costos de uso de los enlaces.

Desde S puede enviarse hasta 25 unidades hacia A y 20 hacia B. Desde A se permiten hasta 10 unidades hacia B, 15 hacia C y 10 directamente hacia T. Desde B pueden enviarse hasta 15 hacia C y 10 hacia T. Finalmente, el arco C hacia T tiene capacidad 25. Estos son todos los arcos disponibles y cada capacidad restringe su propio enlace, con independencia de las cantidades enviadas por otros arcos.

Se solicita formular el máximo flujo que puede salir de S y entrar a T, determinando simultáneamente el caudal de cada arco. Debe mantenerse la conservación en A, B y C y respetarse las capacidades individuales. Evite fijar de antemano una cantidad de entrega, porque precisamente esa cantidad es el valor que la organización quiere maximizar.

## Formulación de referencia (solo la ve el juez)

$N=\{S,A,B,C,T\}$, $E$ son arcos disponibles, $u_{ij}$ su capacidad, $x_{ij}\geq0$ el caudal y $F\geq0$ el flujo total.

$$
\max F\quad\text{s.a.}\quad
\sum_{j:(i,j)\in E}x_{ij}-\sum_{j:(j,i)\in E}x_{ji}
=\begin{cases}F&i=S,\\-F&i=T,\\0&i\in\{A,B,C\},\end{cases}\quad
0\leq x_{ij}\leq u_{ij}\ ((i,j)\in E),\quad F\geq0.
$$

Requisitos que revisa el juez:

- **R1** (objective): Maximizar el flujo total de S a T.
- **R2** (constraint): Conservación de flujo en nodos intermedios.
- **R3** (constraint): El flujo total debe coincidir con salida neta de S y entrada neta de T.
- **R4** (constraint): Capacidad individual y no negatividad en cada arco.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): Se solicita formular el máximo flujo que puede salir de S y entrar a T, determinando simultáneamente el caudal de cada arco
- **U2** (constraint): La cantidad que llegará a T no está predeterminada; el objetivo es transportarla tan grande como lo permita la capacidad conjunta de los arcos
- **U3** (constraint): No existen costos de uso de los enlaces
- **U4** (domain): Conservación en A, B y C; capacidades individuales

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{No hay información sobre el objetivo específico}
U2 -> \text{La cantidad que llegará a T no está predeterminada; el objetivo es transportarla tan grande como lo permite la capacidad conjunta de los arcos}
U3 -> \text{No existen costos de uso de los enlaces}
U4 -> \text{Conservación en A, B y C; capacidades individuales}
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_14-f9947226.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_14-f9947226.jsonl)

## Analista Qwen3 con thinking

Razonó 3995 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Maximizar el flujo total
- **U2** (constraint): Conservación en A
- **U3** (constraint): Conservación en B
- **U4** (constraint): Conservación en C
- **U5** (constraint): Capacidad de S a A (25)
- **U6** (constraint): Capacidad de A a B (10)
- **U7** (constraint): Capacidad de A a C (15)
- **U8** (constraint): Capacidad de A a T (10)
- **U9** (constraint): Capacidad de B a C (15)
- **U10** (constraint): Capacidad de B a T (10)
- **U11** (constraint): Capacidad de C a T (25)
- **U12** (constraint): Total flujo a T (xAT + xBT + xCT)
- **U13** (domain): Hectáreas continuas y no negativas

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{Maximize } \sum_{i=1}^{N} \left( \sum_{j=1}^{N} SA[i] x_{S,i,j} + \sum_{j=1}^{N} SB[i] x_{S,i,j} \right) - \sum_{j=1}^{N} AB[j] x_{A,j,b} - \sum_{j=1}^{N} AC[j,a] x_{A,j,c} - \sum_{j=1}^{N} AT[a,t] x_{A,a,t}
U2 -> \sum_{b=1}^{N} x_{B,b,a} + \sum_{c=1}^{N} x_{C,c,a} = 10
U3 -> \sum_{t=1}^{N} x_{T,t,a} = 10
U4 -> \sum_{a=1}^{N} x_{A,a,b} + \sum_{b=1}^{N} x_{B,b,c} + \sum_{c=1}^{N} x_{C,c,t} = 25
U5 -> \sum_{a=1}^{N} x_{A,a,b} \le 15
U6 -> \sum_{a=1}^{N} x_{A,a,c} \le 10
U7 -> \sum_{a=1}^{N} x_{A,a,t} \le 10
U8 -> \sum_{b=1}^{N} x_{B,b,c} \le 15
U9 -> \sum_{b=1}^{N} x_{B,b,t} \le 10
U10 -> \sum_{c=1}^{N} x_{C,c,t} \le 25
U11 -> x_{S,i,j} > 0 \quad \forall i,j \in N
U12 -> x_{A,a,b}, x_{A,a,c}, x_{A,a,t}, x_{B,b,c}, x_{B,b,t}, x_{C,c,t} > 0 \quad \forall a,b,c,t \in N
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_14-55ec8bfe.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_14-55ec8bfe.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 0,00

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema de flujo máximo, podemos utilizar el algoritmo del Máximo Flujos-Mínimo Rutas (Max-Flow Min-Cut). Este algoritmo permite encontrar el máximo flujo posible entre dos nodos sin necesidad de predecir cuánto fluye exactamente.

### Paso 1: Identificar los Nodos y Arcos

Nodos:
- S (origen)
- A, B, C (intermediarios)
- T (destino)

Arcos:
- S-A: 25 unidades
- S-B: 20 unidades
- A-B: 10 unidades
- A-C: 15 unidades
- B-T: 15 unidades
- C-T: 25 unidades

### Paso 2: Crear la Matriz de Capacidades

|   | S | A | B | C | T |
|---|---|---|---|---|---|
| **S** | - | 25 | 0 | 0 | 0 |
| **A** | 0 | - | 10 | 15 | 0 |
| **B** | 0 | 0 | - | 15 | 10 |
| **C** | 0 | 0 | 0 | - | 25 |
| **T** | 0 | 0 | 0 | 0 | - |

### Paso 3: Implementar el Algoritmo Max-Flow Min-Cut

El algoritmo Max-Flow Min-Cut utiliza un conjunto de cortes para dividir el grafo en dos partes. El corte óptimo minimiza el flujo total mientras que el max-flow es el flujo máximo posible.

#### Paso 3.1: Primera Iteración

Primero, identificamos un corte óptimo. Un corte óptimo es aquel que divide el grafo en dos partes tales que el flujo mínimo entre ellas sea igual al flujo máximo posible.

En este caso, podemos considerar el corte que separa S y T. Esto divide el grafo en dos partes:

- Parte 1: {S, A, B}
- Parte 2: {C, T}

El flujo mínimo entre estas dos partes sería 10 + 15 = 25 unidades (el flujo máximo posible entre estos dos grupos).

#### Paso 3.2: Actualización del Grafo

Después de aplicar el corte, actualizamos la matriz de capacidades:

|   | S | A | B | C | T |
|---|---|---|---|---|---|
| **S** | - | 25 | 0 | 0 | 0 |
| **A** | 0 | - | 10 | 15 | 0 |
| **B** | 0 | 0 | - | 15 | 10 |
| **C** | 0 | 0 | 0 | - | 25 |
| **T** | 0 | 0 | 0 | 0 | - |

Ahora, el flujo máximo entre S y T es 25 unidades.

### Paso 4: Determinar el Flujo Múltiple

Como hemos encontrado el flujo máximo entre S y T, ahora debemos determinar cómo distribuirlo entre los diferentes arcos.

- S-A: 25 unidades
- A-B: 10 unidades
- A-C: 15 unidades
- B-T: 10 unidades
- C-T: 0 unidades

Estos son los valores máximos que pueden ser transportados por cada arco, manteniendo la conservación en A, B y C.

### Resultado Final

- **Flujo máximo:** 25 unidades
- **Flujo por arcos:**
  - S-A: 25 unidades
  - A-B: 10 unidades
  - A-C: 15 unidades
  - B-T: 10 unidades
  - C-T: 0 unidades

Este resultado asegura que el flujo máximo posible entre S y T se ha alcanzado, cumpliendo con todas las restricciones dadas.
```

</details>

Errores según el juez:

- No se proporcionó una formulación matemática válida. La respuesta contiene un algoritmo y una solución numérica, lo cual no cumple con el requisito de formular el problema como una programación lineal o entera.

### 1 · QLoRA, una llamada (E2) · 0,30

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(N\): nodos.
\(E\subseteq N\times N\): aristas dirigidas.
\(s\in N\): origen.
\(t\in N\): destino.

Parámetros:
\(u_{ij}\): capacidad del arco \((i,j)\in E\).

Variables de decisión:
\(x_{ij}\ge0\): flujo por el arco \((i,j)\).

Función objetivo:
\[
\max \sum_{(i,j)\in E}x_{ij}
\]

Restricciones:
\[
\sum_{j:(i,j)\in E}x_{ij}-\sum_{j:(j,i)\in E}x_{ji}=u_{ij}
\qquad \forall i\in N\setminus\{s,t\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}=u_{sj}
\qquad \forall j\in N\setminus\{t\}
\]
\[
\sum_{i:(i,j)\in E}x_{ij}=u_{jt}
\qquad \forall j\in N\setminus\{t\}
\]
```

</details>

Errores según el juez:

- La función objetivo está mal definida: no se maximiza el flujo desde S a T, sino la suma de todos los arcos, lo cual no tiene sentido. Las restricciones de conservación de flujo están incorrectas y no reflejan la lógica del problema. Las restricciones de capacidad no se aplican correctamente, ya que se igualan a u_ij en lugar de limitar x_ij.

### 2 · Tres agentes (E3) · 0,00

<details><summary>Ver respuesta</summary>

```text
(respuesta vacía)
```

</details>

Errores según el juez:

- La restricción R3 no fue formulada correctamente. No se incluyó la relación entre la salida neta de S y la entrada neta de T, que debe ser igual al flujo total F.

### 3 · Qwen3 sin thinking · 0,30

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(N\): nodos.
\(E\subseteq N\times N\): arcos dirigidos.
\(s\in N\): nodo origen.
\(t\in N\): nodo destino.

Parámetros:
\(u_i\): capacidad individual del arco \((i,i')\in E\).
\(b_i\): oferta máxima del arco \((i,i')\).

Variables de decisión:
\(x_{ij}\ge0\): flujo por el arco \((i,i')\).

Función objetivo:
\[
\max \sum_{(i,i')\in E}x_{ii'}
\]

Restricciones:
\[
\sum_{i'}x_{si}=b_s
\]
\[
\sum_{i}x_{ii'}=b_{i'}
\qquad \forall i\in N\setminus\{s,t\}
\]
\[
x_{ij}\le u_jx_{i'j}
\qquad \forall(i,i')\in E,\ \forall j\in N\setminus\{s,t\}
\]
```

</details>

Errores según el juez:

- La función objetivo está mal definida: no representa el flujo neto desde S a T, sino la suma de todos los arcos, lo cual no tiene sentido en un problema de flujo máximo. Las restricciones de conservación de flujo están incorrectas y no reflejan la lógica del problema. La restricción de capacidad está mal formulada y no se relaciona correctamente con las variables de decisión.

### 4 · Qwen3 con thinking · 0,30

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(N\): nodos.
\(S\): origen.
\(T\): destino.
\(A\), \(B\), \(C\): nodos intermedios.

Parámetros:
\(SA[i]\): capacidad del arco \(si\).
\(SB[i]\): capacidad del arco \(si\).
\(AB[j]\): capacidad del arco \(aj\).
\(AC[j]\): capacidad del arco \(aj\).
\(AT[a]\): capacidad del arco \(ta\).

Variables de decisión:
\(x_{S,i,j}\ge0\): flujo por el arco \((i,j)\in S\times N\).
\(x_{A,a,b}\ge0\): flujo por el arco \((a,b)\in A\times N\).
\(x_{B,b,c}\ge0\): flujo por el arco \((b,c)\in B\times N\).
\(x_{C,c,t}\ge0\): flujo por el arco \((c,t)\in C\times N\).

Función objetivo:
\[
\max \sum_{i\in N}\sum_{j\in N}SA[i]x_{S,i,j}+\sum_{i\in N}\sum_{j\in N}SB[i]x_{S,i,j}-\sum_{j\in N}AB[j]x_{A,j,b}-\sum_{j\in N}AC[j]x_{A,j,c}-\sum_{j\in N}AT[a]x_{A,a,t}
\]

Restricciones:
\[
\sum_{j\in N}x_{S,i,j}=\sum_{b\in A}x_{A,a,b}+\sum_{c\in B}x_{B,b,c}+\sum_{t\in C}x_{C,c,t}=10 \qquad \forall i\in N
\]
\[
\sum_{a\in A}x_{A,a,b}+\sum_{b\in B}x_{B,b,c}+\sum_{c\in C}x_{C,c,t}=25 \qquad \forall b\in A,\ c\in B,\ t\in C
\]
\[
x_{S,i,j}\le SA[i]x_{A,a,b}+SB[i]x_{A,a,c}+AB[j]x_{B,b,c}+AC[j]x_{B,b,t}+AT[a]x_{C,c,t} \qquad \forall(i,j)\in S\times N,\ \forall(a,b)\in A\times N,\ \forall(b,c)\in B\times N,\ \forall(c,t)\in C\times N
\]
\[
x_{A,a,b}\le SA[i]x_{S,i,j}+AB[j]x_{B,b,c}+AC[j]x_{B,b,t}+AT[a]x_{C,c,t} \qquad \forall(a,b)\in A\times N,\ \forall(j)\in N
\]
\[
x_{B,b,c}\le SB[i]x_{S,i,j}+AB[j]x_{B,b,c}+AC[j]x_{B,b,t}+AT[a]x_{C,c,t} \qquad \forall(b,c)\in B\times N,\ \forall(i)\in N
\]
\[
x_{C,c,t}\le SB[i]x_{S,i,j}+AB[j]x_{B,b,c}+AC[j]x_{B,b,t}+AT[a]x_{C,c,t} \qquad \forall(c,t)\in C\times N,\ \forall(i)\in N
\]
```

</details>

Errores según el juez:

- La función objetivo no representa el flujo total desde S a T, sino una combinación incorrecta de productos entre capacidades y variables. Las restricciones de conservación de flujo y capacidades están mal formuladas y no reflejan el problema descrito.
