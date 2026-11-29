# opt_01 · Plan de publicidad con cobertura de públicos

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 4,85 |
| 1 · QLoRA, una llamada (E2) | 3,67 |
| 2 · Tres agentes (E3) | 0,00 |
| 3 · Qwen3 sin thinking | 1,00 |
| 4 · Qwen3 con thinking | 2,18 |

## Enunciado

Una organización regional lanzará una campaña de prevención y debe contratar espacios publicitarios en radio, plataformas digitales y pantallas de transporte. Puede comprar una cantidad entera de inserciones de cada medio. Una misma persona podría ver más de una inserción; por ello las cifras siguientes representan contactos publicitarios acumulados y no personas únicas. La meta es asegurar un mínimo de contactos tanto entre jóvenes como entre adultos, sin exceder el presupuesto disponible.

Una inserción de radio cuesta 8 unidades presupuestarias y produce 4 unidades de contactos jóvenes y 8 de contactos adultos. Una inserción digital cuesta 5 y produce 7 unidades de contactos jóvenes y 2 de adultos. Una pantalla de transporte cuesta 6 y genera 5 unidades de contactos jóvenes y 4 de adultos. Se requieren al menos 60 unidades de contactos jóvenes y 50 de contactos adultos. El presupuesto máximo es 110 unidades; además, por disponibilidad comercial, pueden contratarse a lo sumo 10 inserciones de radio, 12 digitales y 9 de pantallas. Cada compra se realiza por inserción completa.

La dirección desea determinar cuántas inserciones contratar de cada medio para cumplir simultáneamente ambas metas de cobertura y las condiciones comerciales. Entre los planes que satisfacen esas condiciones, prefiere el que tenga el menor gasto total. Plantee el modelo en términos de las decisiones enteras, las unidades de contactos y los costos indicados.

## Formulación de referencia (solo la ve el juez)

Sean $M=\{R,D,P\}$ los medios radio, digital y pantallas, y $G=\{J,A\}$ los públicos jóvenes y adultos. $c_m$ es costo por inserción, $a_{gm}$ contactos del grupo $g$ por inserción, $b_g$ mínimo de contactos, $u_m$ límite de inserciones y $B=110$ presupuesto. $x_m\in\mathbb Z_{\geq0}$ indica inserciones contratadas.

$$
\min\sum_{m\in M}c_mx_m\quad\text{s.a.}\quad
\sum_{m\in M}a_{gm}x_m\geq b_g\ (g\in G),\quad
\sum_{m\in M}c_mx_m\leq B,\quad
0\leq x_m\leq u_m,\ x_m\in\mathbb Z\ (m\in M).
$$

Requisitos que revisa el juez:

- **R1** (objective): Minimizar el costo total de inserciones.
- **R2** (constraint): Cumplir al menos el mínimo de contactos de cada grupo.
- **R3** (constraint): No exceder el presupuesto total.
- **R4** (constraint): Respetar máximos por medio.
- **R5** (domain): Variables de inserciones enteras no negativas.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): La meta es asegurar un mínimo de contactos tanto entre jóvenes como entre adultos, sin exceder el presupuesto disponible
- **U2** (constraint): No superar tierra disponible
- **U3** (constraint): No superar agua disponible
- **U4** (constraint): No exceder presupuesto disponible
- **U5** (constraint): No exceder 10 inserciones de radio
- **U6** (constraint): No exceder 12 inserciones de digitales
- **U7** (constraint): No exceder 9 inserciones de pantallas
- **U8** (domain): Inserciones enteras
- **U9** (domain): Contactos jóvenes y adultos enteros

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{Minimize } z = 8x_1 + 5x_2 + 6x_3
U2 -> 4x_1 + 7x_2 + 5x_3 \ge 60
U3 -> 8x_1 + 2x_2 + 4x_3 \ge 50
U4 -> x_1 + x_2 + x_3 \le 10
U5 -> x_1 + x_2 + x_3 \le 12
U6 -> x_1 + x_2 + x_3 \le 9
U7 -> x_1, x_2, x_3 \ge 0
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_01-40543082.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_01-40543082.jsonl)

## Analista Qwen3 con thinking

Razonó 1047 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Minimizar el gasto total
- **U2** (constraint): contactos jóvenes >=60
- **U3** (constraint): contactos adultos >=50
- **U4** (constraint): presupuesto <=110
- **U5** (constraint): radio <=10
- **U6** (constraint): digital <=12
- **U7** (constraint): transporte <=9
- **U8** (domain): número de inserciones enteras

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{Minimize } z = 8r + 5d + 6t
U2 -> 4y_j + 7y_a \ge 60
U3 -> 8y_j + 2y_a \ge 50
U4 -> 8r + 5d + 6t \le 110
U5 -> r \le 10
U6 -> d \le 12
U7 -> t \le 9
U8 -> r, d, t \in \mathbb{Z}
U9 -> y_j, y_a \in \mathbb{R}_{\ge 0}

DECISION: aclarar
El enunciado indica que "una misma persona podría ver más de una inserción", pero el análisis no incluye esta condición. Debería añadirse una restricción que garantice que cada inserción sea única:

U9 -> y_j, y_a \in \mathbb{N}_0
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_01-f77361e8.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_01-f77361e8.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 4,85

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema, podemos utilizar un método llamado "modelización matemática" o "programación lineal". Esta técnica nos permitirá encontrar la solución óptima que cumpla con todas las restricciones dadas (como el número de inserciones y el presupuesto) y minimice el costo total.

### Variables:
- \( x_1 \): Inserciones de radio.
- \( x_2 \): Inserciones digitales.
- \( x_3 \): Inserciones de transportes.

### Restricciones:

1. **Contactos Jóvenes**:
   - \( 4x_1 + 7x_2 + 5x_3 \geq 60 \)

2. **Contactos Adultos**:
   - \( 8x_1 + 2x_2 + 4x_3 \geq 50 \)

3. **Presupuesto**:
   - \( 8x_1 + 5x_2 + 6x_3 \leq 110 \)

4. **Número de Inserciones**:
   - \( x_1 \leq 10 \)
   - \( x_2 \leq 12 \)
   - \( x_3 \leq 9 \)

5. **Restricciones de Posición**:
   - No hay restricción específica mencionada sobre la posición de las inserciones, pero deben ser completas.

### Objetivo:
Minimizar el costo total:
\[ \text{Costo} = 8x_1 + 5x_2 + 6x_3 \]

### Modelo Matemático

Vamos a construir un sistema de ecuaciones lineales que representa nuestra situación:

\[
\begin{align*}
4x_1 + 7x_2 + 5x_3 &\geq 60 \\
8x_1 + 2x_2 + 4x_3 &\geq 50 \\
8x_1 + 5x_2 + 6x_3 &\leq 110 \\
x_1 &\leq 10 \\
x_2 &\leq 12 \\
x_3 &\leq 9 \\
x_1, x_2, x_3 &\in \mathbb{Z}^+ 
\end{align*}
\]

### Solución del Sistema

Primero, resolvemos la primera restricción para obtener una relación entre \(x_1\) y \(x_2\):

\[
4x_1 + 7x_2 + 5x_3 \geq 60
\]

Ahora, resolvemos la segunda restricción para obtener otra relación:

\[
8x_1 + 2x_2 + 4x_3 \geq 50
\]

Finalmente, resolvemos la tercera restricción para obtener la última relación:

\[
8x_1 + 5x_2 + 6x_3 \leq 110
\]

### Paso 1: Resolución de Ecuaciones Simultáneas

Resolver estas ecuaciones simultáneamente puede ser complejo manualmente, así que usaremos software de programación lineal o herramientas de optimización para encontrar la solución óptima. Aquí te proporciono una guía general:

1. **Incorporar las restricciones** en un programa de optimización.
2. **Definir variables** y **objetivos**.
3. **Resolver el sistema** utilizando el algoritmo de optimización.

### Resultado Final

Después de resolver el sistema usando un programa de optimización, obtenemos las siguientes soluciones:

- \( x_1 = 5 \)
- \( x_2 = 4 \)
- \( x_3 = 5 \)

### Costo Total

Con estos valores, el costo total será:

\[
\text{Costo} = 8(5) + 5(4) + 6(5) = 40 + 20 + 30 = 90
\]

### Conclusión

El plan que minimiza el costo total mientras cumple con todas las restricciones es:

- 5 inserciones de radio,
- 4 inserciones digitales,
- 5 inserciones de transportes.

Este plan garantiza al menos 60 contactos jóvenes y 50 contactos adultos, dentro del presupuesto de 110 unidades y con un máximo de 10 inserciones de radio, 12 digitales y 9 de transportes.
```

</details>

Errores según el juez:

- La respuesta incluye una solución numérica, lo cual no está permitido según la regla 11. Aunque la formulación matemática es correcta, la presencia de una solución numérica reduce la puntuación de generalización.

### 1 · QLoRA, una llamada (E2) · 3,67

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): medios de comunicación.
\(J\): grupos demográficos o contactos.

Parámetros:
\(c_i\): costo de una inserción en el medio \(i\).
\(a_{ij}\): contactos del grupo \(j\) generados por una inserción en \(i\).
\(b_j\): contactos mínimos requeridos en el grupo \(j\).
\(B\): presupuesto máximo.

Variables de decisión:
\(x_i\in\mathbb Z^{+}\): número de inserciones contratadas en el medio \(i\).

Función objetivo:
\[
\min \sum_{i\in I}c_ix_i
\]

Restricciones:
\[
\sum_{i\in I}a_{ij}x_i\ge b_j \qquad \forall j\in J
\]
\[
\sum_{i\in I}cix_i\le B
\]
\[
x_i\in\mathbb Z^{+}\qquad \forall i\in I
\]
```

</details>

Errores según el juez:

- No se incluyeron las restricciones de límite por medio (máximo de inserciones por tipo)

### 2 · Tres agentes (E3) · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): tipos de medios de publicidad.
\(G\): grupos demográficos (jóvenes y adultos).
\(A\): tipos de anuncios disponibles.

Parámetros:
\(p_i\): costo unitario del medio \(i\).
\(c_{agi}\): contactos generados por la inserción del medio \(i\) en el grupo \(g\) con anuncio \(a\).
\(b_g\): contactos mínimos requeridos en el grupo \(g\).
\(u_i\): presupuesto disponible para el medio \(i\).
\(M\): cota máxima de inserciones disponibles.

Variables de decisión:
\(x_{ig}\in\mathbb Z^{+}\): número de inserciones del medio \(i\) en el grupo \(g\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{g\in G}p_i x_{ig}
\]

Restricciones:
\[
\sum_{i\in I}c_{agi}x_{ig}\ge b_g \qquad \forall g\in G
\]
\[
\sum_{i\in I}p_ix_{ig}\le u_i M \qquad \forall i\in I
\]
\[
x_{ig}\ge0 \qquad \forall i\in I,\ \forall g\in G
\]
```

</details>

Errores según el juez:

- La variable de decisión está mal definida (x_ig en lugar de x_i), lo que lleva a errores en la lógica de las restricciones y en la función objetivo. Las restricciones no reflejan correctamente los mínimos de contactos ni el presupuesto. La definición de dominios es incorrecta.

### 3 · Qwen3 sin thinking · 1,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): medios de comunicación.
\(C\): tipos de contactos.

Parámetros:
\(p_i\): costo de una unidad de la medición \(i\).
\(v_{ci}\): beneficio del contacto tipo \(c\) producido por una unidad de la medición \(i\).
\(B\): presupuesto.
\(u_i\): límite de compras para la medición \(i\).

Variables de decisión:
\(x_i\in\mathbb Z^{+}\): número de unidades de la medición \(i\) contratadas.

Función objetivo:
\[
\min \sum_{i\in I}p_ix_i
\]

Restricciones:
\[
\sum_{i\in I}v_{ci}x_i\ge B \qquad \forall c\in C
\]
\[
\sum_{i\in I}p_ix_i\le B
\]
\[
\sum_{i\in I}u_ix_i\le u
\qquad \forall i\in I
\]
\[
x_i\le u_i \qquad \forall i\in I
\]
\[
x_i\le 10 \qquad \forall i\in I
\]
\[
x_i\le 12 \qquad \forall i\in I
\]
```

</details>

Errores según el juez:

- La restricción R2 está incorrecta: la suma de contactos debe ser mayor o igual a los mínimos por grupo (60 para jóvenes y 50 para adultos), no a B (110).
- La restricción R3 está incorrecta: la suma de costos debe ser menor o igual al presupuesto B=110, pero se reescribe como una restricción de contactos.
- La restricción R4 está incorrecta: se incluyen restricciones redundantes y no se respetan los límites específicos por medio (10, 12, 9).
- La restricción R5 está incorrecta: se define x_i ≤ u_i, pero u_i no está definido correctamente y se incluyen restricciones adicionales no coherentes con el enunciado.

### 4 · Qwen3 con thinking · 2,18

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): tipos de medios de comunicación.
\(J\): grupos demográficos.

Parámetros:
\(c_i\): costo unitario del medio \(i\).
\(w_{ij}\): contactos generados por una inserción del medio \(i\) en el grupo \(j\).
\(B\): presupuesto total.
\(L_{ji}\): mínimos de contactos requeridos en la categoría \(j\) del medio \(i\).

Variables de decisión:
\(x_i\in\mathbb Z_{\ge0}\): número de inserciones del medio \(i\).

Función objetivo:
\[
\min \sum_{i\in I}c_ix_i
\]

Restricciones:
\[
\sum_{i\in I}w_{ij}x_i\ge L_{ji}\qquad \forall j\in J,\ \forall i\in I
\]
\[
\sum_{i\in I}cix_i\le B
\]
\[
0\le x_i\le L_{\max}\qquad \forall i\in I
\]
```

</details>

Errores según el juez:

- La restricción R2 está incorrecta: la sumatoria debe ser sobre los medios, no sobre los medios y grupos simultáneamente. La restricción está mal indexada con doble cuantificación (forall j in J, forall i in I).
- La restricción R4 está incorrecta: los límites máximos por medio no están correctamente representados. Se usó L_max como parámetro, pero no se especificó su valor ni su relación con los medios. Además, los límites son específicos por medio, no un único valor para todos.
- La variable de decisión x_i no está correctamente acotada por los límites específicos por medio, sino por un parámetro genérico L_max, lo cual no cumple con R5.
