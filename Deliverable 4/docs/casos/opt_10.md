# opt_10 · Selección de exploraciones con conflictos

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 0,00 |
| 1 · QLoRA, una llamada (E2) | 1,60 |
| 2 · Tres agentes (E3) | 1,30 |
| 3 · Qwen3 sin thinking | 1,60 |
| 4 · Qwen3 con thinking | 1,25 |

## Enunciado

Una empresa evaluará exactamente cuatro emplazamientos de exploración entre ocho sitios candidatos, S1 a S8. La exploración de cada sitio es una decisión indivisible y su costo se paga una sola vez. Además del límite numérico de proyectos, ciertas combinaciones están prohibidas por interferencias técnicas y la empresa quiere representar distintas zonas geográficas en su plan final.

Los costos de S1 a S8 son, respectivamente, 14, 18, 16, 20, 17, 13, 22 y 15 unidades monetarias. Si se exploran simultáneamente S1 y S7, no se puede explorar S8; elegir solo uno de los dos no impide S8. Explorar S3 impide S5, y explorar S4 también impide S5. Se debe seleccionar por lo menos uno entre S2 y S6 para cubrir la zona interior. De los sitios costeros S1, S3, S5 y S7 se permite elegir como máximo dos, debido a la capacidad de supervisión del equipo ambiental.

La empresa necesita identificar los cuatro lugares de menor costo que satisfagan todas las reglas. Distinga la condición que se activa por elegir conjuntamente S1 y S7 de las dos incompatibilidades individuales con S5; una traducción incorrecta de ese «y» cambiaría el conjunto de soluciones factibles.

La representación geográfica es una condición adicional al presupuesto: un sitio barato no puede reemplazar por sí solo la presencia obligatoria de una exploración interior, y el cupo costero cuenta sitios seleccionados, no unidades monetarias.

## Formulación de referencia (solo la ve el juez)

$I=\{1,\ldots,8\}$ son sitios, $c_i$ costos y $y_i\in\{0,1\}$ decisiones de exploración.

$$
\min\sum_{i\in I}c_iy_i\quad\text{s.a.}\quad
\sum_{i\in I}y_i=4,\quad
y_1+y_7+y_8\leq2,\quad
y_3+y_5\leq1,\quad y_4+y_5\leq1,\quad
y_2+y_6\geq1,\quad
y_1+y_3+y_5+y_7\leq2,\quad y_i\in\{0,1\}.
$$

Requisitos que revisa el juez:

- **R1** (objective): Minimizar costo de exactamente cuatro sitios seleccionados.
- **R2** (constraint): Si S1, S7 y S8 quedarían seleccionados simultáneamente, prohibir esa combinación.
- **R3** (constraint): Incompatibilidad S3-S5 e incompatibilidad S4-S5.
- **R4** (constraint): Seleccionar al menos uno entre S2 y S6.
- **R5** (constraint): Como máximo dos sitios costeros entre S1,S3,S5,S7.
- **R6** (domain): Variables binarias.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): La empresa necesita identificar los cuatro lugares de menor costo que satisfagan todas las reglas
- **U2** (constraint): No se puede explorar S8 si se exploran simultáneamente S1 y S7
- **U3** (constraint): Explorar S3 impide S5 y explorar S4 también impide S5
- **U4** (constraint): Se debe seleccionar por lo menos uno entre S2 y S6 para cubrir la zona interior
- **U5** (constraint): De los sitios costeros S1, S3, S5 y S7 se permite elegir como máximo dos
- **U6** (domain): Hectáreas continuas y no negativas

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_10-8739e9dd.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_10-8739e9dd.jsonl)

## Analista Qwen3 con thinking

Razonó 1514 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Minimizar el costo total
- **U2** (constraint): Total de sitios seleccionados es 4
- **U3** (constraint): No se puede explorar S8 si se exploran S1 y S7
- **U4** (constraint): No se puede explorar S8 si solo se elige uno de S1 y S7
- **U5** (constraint): No se puede explorar S5 si se elige S3 o S4
- **U6** (constraint): Se debe seleccionar al menos S2 o S6
- **U7** (constraint): Máximo dos de S1, S3, S5, S7 son elegibles
- **U8** (constraint): Distinga la condición de S1 y S7 de las incompatibilidades individuales
- **U9** (constraint): La representación geográfica es una condición adicional
- **U10** (constraint): Un sitio barato no puede reemplazar la presencia obligatoria de una exploración interior
- **U11** (constraint): El cupo costero cuenta sitios seleccionados, no unidades monetarias

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_10-109e79f0.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_10-109e79f0.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 0,00

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema, necesitamos seguir varios pasos:

1) **Identificar las restricciones**: 
   - No se pueden explorar S1 y S7 simultáneamente.
   - No se pueden explorar S3 ni S4 sin explorar S5.
   - No se pueden explorar S2 ni S6 sin explorar S5.
   - Solo se pueden explorar S1, S3, S5 o S7 si se permiten hasta dos sitios costeros.

2) **Ordenar los costos**: Los costos de los sitios son:
   - S1: 14
   - S2: 13
   - S3: 18
   - S4: 16
   - S5: 17
   - S6: 20
   - S7: 15
   - S8: 22

3) **Elegir los sitios**:
   - Primero, debemos considerar los sitios costeros (S1, S3, S5, S7).
   - Luego, elegimos uno más dentro de la zona interior (S2, S6).

4) **Considerar las restricciones**:
   - No podemos explorar S1 y S7 simultáneamente.
   - No podemos explorar S3 ni S4 sin explorar S5.
   - No podemos explorar S2 ni S6 sin explorar S5.
   - Solo podemos explorar S1, S3, S5 o S7 si se permiten hasta dos sitios costeros.

5) **Resolver el problema**:
   - Debido a las restricciones, la mejor solución sería explorar S1, S3, S5 y S7.
   - Esto cumple con todos los requisitos:
     - No se pueden explorar S1 y S7 simultáneamente.
     - No se pueden explorar S3 ni S4 sin explorar S5.
     - No se pueden explorar S2 ni S6 sin explorar S5.
     - Solo se pueden explorar S1, S3, S5 o S7 si se permiten hasta dos sitios costeros.

Por lo tanto, los cuatro lugares de menor costo que satisfacen todas las condiciones son S1, S3, S5 y S7.
```

</details>

Errores según el juez:

- No se proporcionó una formulación matemática válida. La respuesta candidata describe un procedimiento y una solución numérica, pero no incluye una formulación de programación lineal o entera con variables, objetivo y restricciones matemáticas.

### 1 · QLoRA, una llamada (E2) · 1,60

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(U\): sitios candidatos.
\(K\): restricciones numéricas.
\(A\): restricciones de interconjuntos.

Parámetros:
\(c_u\): costo unitario del sitio \(u\).
\(b_k\in\{0,1\}\): vale 1 si la exploración de \(u\) y de \(v\) no se puede hacer juntas.
\(u_a\le u_b\): vale 1 si \(u\) requiere más recursos que \(b\).

Variables de decisión:
\(x_u\in\{0,1\}\): vale 1 si se realiza la exploración del sitio \(u\).

Función objetivo:
\[
\min \sum_{u\in U}c_u x_u
\]

Restricciones:
\[
\sum_{u\in U}b_{ku}x_u\le1 \qquad \forall k\in K
\]
\[
\sum_{u\in U}u_ax_u\le u_b \qquad \forall b\in B,\ \forall u\in U
\]
\[
\sum_{u\in U}x_u\ge1
\]
\[
x_u+x_v\le1 \qquad \forall(u,v)\in A
\]
```

</details>

Errores según el juez:

- Las restricciones no están correctamente formuladas ni identificadas. Las incompatibilidades (R2, R3, R4, R5) no se representan adecuadamente. Se usan conjuntos y parámetros no definidos en el enunciado, lo que hace que la formulación no sea específica del problema dado.

### 2 · Tres agentes (E3) · 1,30

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(U\): restricciones.
\(S\): sitios candidatos.
\(C\): costo de explorar \(s\in S\).
\(B\): presupuesto.

Parámetros:
\(c_s\): costo de explorar \(s\).
\(u_{ij}\in\{-1,1\}\): vale +1 si \(i\) y \(j\) no pueden ser seleccionados juntos, -1 si no hay restricción y 0 si no hay información sobre ellas.
\(b\): presupuesto.

Variables de decisión:
\(x_s\in\{0,1\}\): vale 1 si se selecciona \(s\).

Función objetivo:
\[
\min \sum_{s\in S}c_s x_s
\]

Restricciones:
\[
\sum_{s\in S}u_{is}x_s\le0 \qquad \forall i\in U
\]
\[
\sum_{s\in S}c_s x_s\le B
\]
\[
x_i+x_j\le1 \qquad \forall(i,j)\in U\times U\setminus\{(i,i):\ i\in U\}
\]
\[
x_s+b\le1 \qquad \forall s\in S,\ q\in B:\ (s,q-b)\in U
\]
\[
\sum_{s\in S}u_{is}x_s\le2 \qquad \forall i\in S,\ q\in B:\ (i,q-2)\in U
\]
```

</details>

Errores según el juez:

- La formulación contiene restricciones genéricas y no específicas al problema, lo que hace que no se cumplan las restricciones R2, R3, R4 y R5. La representación mediante parámetros como u_{ij} y B no corresponde al problema original, y las restricciones no están correctamente definidas ni enlazadas a las condiciones del enunciado.

### 3 · Qwen3 sin thinking · 1,60

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(U\): sitios candidatos.
\(K\): restricciones numéricas.
\(A\): restricciones de interconjuntos.

Parámetros:
\(c_u\): costo unitario del sitio \(u\).
\(b_k\in\{0,1\}\): vale 1 si la exploración de \(u\) y de \(v\) no se puede hacer juntas.
\(u_a\le u_b\): vale 1 si \(u\) requiere más recursos que \(b\).

Variables de decisión:
\(x_u\in\{0,1\}\): vale 1 si se realiza la exploración del sitio \(u\).

Función objetivo:
\[
\min \sum_{u\in U}c_u x_u
\]

Restricciones:
\[
\sum_{u\in U}b_{ku}x_u\le1 \qquad \forall k\in K
\]
\[
\sum_{u\in U}u_ax_u\le u_b \qquad \forall b\in B,\ \forall u\in U
\]
\[
\sum_{u\in U}x_u\ge1
\]
\[
x_u+x_v\le1 \qquad \forall(u,v)\in A
\]
```

</details>

Errores según el juez:

- Las restricciones no están correctamente formuladas ni identificadas. Las incompatibilidades (R2, R3, R4, R5) no se representan adecuadamente. Se usan conjuntos y parámetros no definidos en el enunciado, lo que hace que la formulación no sea específica del problema dado.

### 4 · Qwen3 con thinking · 1,25

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(U\): sitios candidatos.
\(K\): restricciones numéricas.
\(A\): restricciones de interconjuntos.

Parámetros:
\(c_u\): costo unitario del sitio \(u\).
\(b_{ku}\in\{0,1\}\): vale 1 si la exploración de \(u\) y de \(v\) no se puede hacer juntas.
\(u_a\le u_b\): vale 1 si \(u\) requiere más recursos que \(b\).

Variables de decisión:
\(x_u\in\{0,1\}\): vale 1 si se realiza la exploración del sitio \(u\).

Función objetivo:
\[
\min \sum_{u\in U}c_u x_u
\]

Restricciones:
\[
\sum_{u\in U}b_{ku}x_u\le1 \qquad \forall k\in K
\]
\[
\sum_{u\in U}u_ax_u\le u_b \qquad \forall b\in B,\ \forall u\in U
\]
\[
\sum_{u\in U}x_u\ge1
\]
\[
x_u+x_v\le1 \qquad \forall(u,v)\in A
\]
\[
\sum_{u\in U}x_u\ge4
\]
\[
\sum_{u\in U}x_u\ge2s \qquad \forall s\in\{1,3\}
\]
\[
\sum_{u\in U}x_u\le2c \qquad \forall c\in\{1,7\}
\]
```

</details>

Errores según el juez:

- Restricciones lógicas incorrectas o incompletas: R2, R3, R4, R5 no se representan correctamente. La formulación introduce parámetros y conjuntos no definidos en el enunciado, lo que invalida la lógica de las restricciones.
