# opt_12 · Reducción de vertimientos en un río

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 0,00 |
| 1 · QLoRA, una llamada (E2) | 0,00 |
| 2 · Tres agentes (E3) | 0,00 |
| 3 · Qwen3 sin thinking | 0,00 |
| 4 · Qwen3 con thinking | 0,00 |

## Enunciado

Tres plantas industriales descargan residuos en un río donde la autoridad controla la calidad del agua en tres puntos aguas abajo. Cada planta puede instalar un tratamiento local y reducir una cantidad de residuos, hasta su descarga máxima. La instalación de un tratamiento genera un costo fijo y, mientras opere, debe retirar al menos 10 unidades; además tiene un costo variable por unidad retirada. La mejora observada en cada punto resulta de sumar los efectos de los tratamientos activados.

Las plantas 1, 2 y 3 descargan como máximo 50, 40 y 60 unidades y tienen costos fijos de 30, 40 y 25, con costos variables de 4, 5 y 3 por unidad retirada. Por cada unidad removida en las plantas 1, 2 y 3, las mejoras en el punto de control A son 1, 1 y 1; en B son 2, 0,5 y 1; y en C son 0,5, 2 y 1. La autoridad exige mejoras de al menos 50 en A, 55 en B y 45 en C. Ninguna planta puede retirar más residuos de los que descarga.

La autoridad quiere encontrar el plan de menor costo que satisfaga simultáneamente los tres estándares. Se requiere decidir qué tratamientos instalar y cuánto reducir en cada planta, distinguiendo claramente el costo fijo de activación de los costos proporcionales y vinculando cada reducción a su instalación.

## Formulación de referencia (solo la ve el juez)

$J=\{1,2,3\}$ son plantas y $I=\{A,B,C\}$ puntos de control. $p_j$ descarga máxima, $f_j$ costo fijo, $c_j$ costo variable, $a_{ij}$ mejora en $i$ por unidad removida en $j$ y $b_i$ mejora mínima. $x_j\geq0$ es cantidad removida y $y_j\in\{0,1\}$ indica instalación.

$$
\min\sum_{j\in J}(c_jx_j+f_jy_j)\quad\text{s.a.}\quad
\sum_{j\in J}a_{ij}x_j\geq b_i\ (i\in I),\quad
10y_j\leq x_j\leq p_jy_j\ (j\in J),\quad
x_j\geq0,\ y_j\in\{0,1\}.
$$

Requisitos que revisa el juez:

- **R1** (objective): Minimizar costos fijos de tratamiento más costos variables de remoción.
- **R2** (constraint): Cumplir mejora mínima en cada punto de control.
- **R3** (constraint): Remoción solo si el tratamiento está instalado.
- **R4** (constraint): Si se instala, remover al menos 10 y no más que la descarga máxima.
- **R5** (domain): Remoción continua no negativa y activación binaria.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): Maximizar la ganancia total
- **U2** (constraint): No superar tierra disponible
- **U3** (constraint): No superar agua disponible
- **U4** (domain): Hectáreas continuas y no negativas

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{Maximize } z = \sum_{i=1}^{3} \sum_{j=1}^{3} c_i x_{ij}
U2 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U3 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U4 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U5 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U6 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U7 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U8 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U9 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U10 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U11 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U12 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U13 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U14 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U15 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U16 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U17 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U18 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U19 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U20 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U21 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U22 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U23 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U24 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U25 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U26 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U27 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U28 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le 50 + 40 + 60
U29 -> \sum_{i=1}^{3} \sum_{j=1}^{3} x_{ij} \le
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_12-489d956c.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_12-489d956c.jsonl)

## Analista Qwen3 con thinking

Razonó 3858 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Minimizar el costo total
- **U2** (constraint): x1 ≤ 50
- **U3** (constraint): x2 ≤ 40
- **U4** (constraint): x3 ≤ 60
- **U5** (constraint): x1 + x2 + x3 ≥ 50
- **U6** (constraint): x1 + x2 + x3 ≥ 55
- **U7** (constraint): x1 + x2 + x3 ≥ 45
- **U8** (domain): x1, x2, x3 ≥ 0
- **U9** (domain): y1, y2, y3 ∈ {0,1}

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \min \sum_{i=1}^{3} \sum_{m=1}^{3} c_i x_{im}
U2 -> x_1 \le 50
U3 -> x_2 \le 40
U4 -> x_3 \le 60
U5 -> x_1 + x_2 + x_3 \ge 50
U6 -> x_1 + x_2 + x_3 \ge 55
U7 -> x_1 + x_2 + x_3 \ge 45
U8 -> x_1, x_2, x_3 \ge 0
U9 -> y_1, y_2, y_3 \in \{0,1\}
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_12-09e863a8.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_12-09e863a8.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 0,00

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema, necesitamos utilizar un método matemático para minimizar el costo total de los tratamientos mientras se cumplen todas las restricciones. Aquí hay una descripción detallada de cómo podemos proceder:

### Paso 1: Definición de Variables

- **x1**: Tratamiento de la planta 1 (si es aplicado o no)
- **x2**: Tratamiento de la planta 2 (si es aplicado o no)
- **x3**: Tratamiento de la planta 3 (si es aplicado o no)

### Paso 2: Formulación del Problema

El objetivo es minimizar el costo total:
\[ \text{Minimize} \quad Z = 30x_1 + 40x_2 + 25x_3 + c_{\text{costo}}(x_1) + c_{\text{costo}}(x_2) + c_{\text{costo}}(x_3) \]

Donde \(c_{\text{costo}}\) representa el costo variable por unidad retirada.

### Paso 3: Restricciones

#### Residuos Descargados
- Planta 1: \(50 - x_1 \leq 0\)
- Planta 2: \(40 - x_2 \leq 0\)
- Planta 3: \(60 - x_3 \leq 0\)

#### Mejoras Obtenidas
- Punto A: \(1 + 2x_1 + 0.5x_2 + 0.5x_3 \geq 50\)
- Punto B: \(1 + 0.5x_2 + x_3 \geq 55\)
- Punto C: \(0.5 + 2x_3 + x_1 \geq 45\)

#### Costo Fijo
- Si se aplica un tratamiento, se gasta un costo fijo específico para ese tratamiento.

### Paso 4: Implementación de la Solución

Primero, resolvemos las restricciones para obtener las cantidades mínimas de residuos que deben ser eliminadas:
- Planta 1: \(x_1 = 50\)
- Planta 2: \(x_2 = 40\)
- Planta 3: \(x_3 = 60\)

Luego, calculamos las mejoras obtenidas en cada punto:
- Punto A: \(1 + 2*50 + 0.5*40 + 0.5*60 = 1 + 100 + 20 + 30 = 151\)
- Punto B: \(1 + 0.5*40 + 60 = 1 + 20 + 60 = 81\)
- Punto C: \(0.5 + 2*60 + 50 = 0.5 + 120 + 50 = 170.5\)

Finalmente, calculamos el costo total:
\[ Z = 30*50 + 40*40 + 25*60 + 30*50 + 40*40 + 25*60 + 151 + 81 + 170.5 = 1500 + 1600 + 1500 + 151 + 81 + 170.5 = 6102.5 \]

### Conclusion

El costo mínimo para satisfacer todos los requisitos es **$6102.5**. Esto se logra si se instalan tratamientos en las siguientes condiciones:
- Planta 1: Tratamiento activado (Costo fijo: $30)
- Planta 2: Tratamiento activado (Costo fijo: $40)
- Planta 3: Tratamiento activado (Costo fijo: $25)

Estas acciones permiten que las tres plantas cumplan con sus respectivas limitaciones de residuos y mejoren los niveles de contaminación en los puntos de control A, B y C según lo especificado.
```

</details>

Errores según el juez:

- La respuesta no contiene una formulación matemática válida. En su lugar, se presenta una solución numérica completa con cálculos específicos, lo que viola el requisito de formular el problema sin resolverlo numéricamente.

### 1 · QLoRA, una llamada (E2) · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): plantas.
\(J\): puntos de medición.

Parámetros:
\(f_i\): costo fijo de instalar el tratamiento en \(i\).
\(c_{ij}\): costo unitario de retirar \(j\) de \(i\).
\(u_i\): capacidad máxima de la planta.
\(a_{ij}\): mejora obtenida en \(j\) de instalar el tratamiento en \(i\).

Variables de decisión:
\(y_i\in\{0,1\}\): vale 1 si se instala el tratamiento en \(i\).
\(x_{ij}\ge0\): cantidad de residuo retirado de \(j\) de \(i\).

Función objetivo:
\[
\min \sum_{i\in I}f_i y_i+\sum_{i\in I}\sum_{j\in J}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{i\in I}x_{ij}\le u_i \qquad \forall j\in J
\]
\[
\sum_{j\in J}a_{ij}x_{ij}\ge u_i-50 \qquad \forall i\in I
\]
\[
\sum_{j\in J}a_{ij}x_{ij}\ge u_i-55 \qquad \forall i\in I
\]
\[
\sum_{j\in J}a_{ij}x_{ij}\ge u_i-45 \qquad \forall i\in I
\]
```

</details>

Errores según el juez:

- La formulación presenta múltiples errores esenciales: conjuntos y parámetros mal definidos, variables decisionales incorrectas, restricciones lógicas inválidas y objetivo mal formulado. La formulación no representa el problema original de manera correcta.

### 2 · Tres agentes (E3) · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): plantas.
\(J\): puntos de control.

Parámetros:
\(C_{ij}\): costo fijo de instalar el tratamiento en \(i\)-ma planta y \(j\)-punto de control.
\(D_j\): costo variable por unidad retirada del tratamiento en \(i\)-ma planta en \(j\)-punto de control.
\(E_j\): beneficio observable del tratamiento en \(i\)-ma planta en \(j\)-punto de control.
\(F_j\): costo fijo de instalar el tratamiento en \(i\)-ma planta y \(j\)-punto de control.
\(G_{ij}\): costo variable por unidad retirada del tratamiento en \(i\)-ma planta en \(j\)-punto de control.
\(H_{ij}\): beneficio observable del tratamiento en \(i\)-ma planta en \(j\)-punto de control.
\(I_{ij}\): costo fijo de instalar el tratamiento en \(i\)-ma planta y \(j\)-punto de control.
\(J_{ij}\): beneficio observable del tratamiento en \(i\)-ma planta en \(j\)-punto de control.
\(K_{ij}\): costo variable por unidad retirada del tratamiento en \(i\)-ma planta en \(j\)-punto de control.
\(L_{ij}\): beneficio observable del tratamiento en \(i\)-ma planta en \(j\)-punto de control.
\(x_{ij}\in\{0,1\}\): vale 1 si se instala el tratamiento en \(i\)-ma planta y \(j\)-punto de control.

Variables de decisión:
\(y_i\in\{0,1\}\): vale 1 si se instala el tratamiento en la planta \(i\).
\(u_{ij}\ge0\): cantidad de residuos retirados de la planta \(i\) en el punto de control \(j\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{j\in J}(C_{ij}y_i+D_ju_{ij})
\]

Restricciones:
\[
\sum_{i\in I}y_i\le1 \qquad \forall j\in J
\]
\[
\sum_{i\in I}\sum_{j\in J}D_ju_{ij}\le50
\]
\[
\sum_{i\in I}\sum_{j\in J}E_ju_{ij}\le40
\]
\[
\sum_{i\in I}\sum_{j\in J}F_ju_{ij}\le60
\]
\[
\sum_{i\in I}\sum_{j\in J}G_{ij}y_i+H_{ij}\ge50
\]
\[
\sum_{i\in I}\sum_{j\in J}I_{ij}u_{ij}+J_{ij}\ge55
\]
\[
\sum_{i\in I}\sum_{j\in J}K_{ij}y_i+L_{ij}\ge45
\]
\[
x_{ij}\ge u_{ij}-y_i \qquad \forall i\in I,\ \forall j\in J
\]
\[
x_{ij}\ge0 \qquad \forall i\in I,\ \forall j\in J
\]
```

</details>

Errores según el juez:

- La formulación presenta múltiples errores esenciales: conjuntos y parámetros definidos incorrectamente, variables de decisión mal definidas, función objetivo incorrecta, restricciones lógicas y algebraicas inválidas. La formulación no refleja el problema original ni cumple con los requisitos establecidos.

### 3 · Qwen3 sin thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): plantas.
\(J\): puntos de control.

Parámetros:
\(c_i\): costo fijo de instalar el tratamiento en \(i\).
\(w_{ij}\): costo variable por unidad retirada del tratamiento en \(i\) en el punto \(j\).
\(u_i\): capacidad máxima de la planta \(i\).
\(d_j\): mejoría requerida en el punto \(j\).
\(a_{ij}\): beneficio del tratamiento en \(i\) en el punto \(j\).

Variables de decisión:
\(x_{ij}\in\mathbb Z_{\ge0}\): cantidad del tratamiento instalado en \(i\) y en \(j\).
\(y_i\in\{0,1\}\): vale 1 si se instala el tratamiento en \(i\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{j\in J}(c_i w_{ij}+d_j a_{ij})x_{ij}
\]

Restricciones:
\[
\sum_{i\in I}x_{ij}\le u_i \qquad \forall j\in J
\]
\[
\sum_{j\in J}x_{ij}=d_j \qquad \forall i\in I
\]
\[
\sum_{i\in I}x_{ij}\le (1+y_i)u_i \qquad \forall j\in J
\]
\[
\sum_{i\in I}x_{ij}\le (1-y_i)d_j \qquad \forall j\in J
\]
```

</details>

Errores según el juez:

- La formulación presenta errores esenciales en la definición de variables, parámetros, función objetivo y restricciones. Las variables de decisión están mal definidas (x_ij en lugar de x_j y y_j), la función objetivo no representa el costo total correctamente, y las restricciones no reflejan las condiciones del problema (como la relación entre instalación y remoción).

### 4 · Qwen3 con thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): plantas.
\(J\): puntos de control.

Parámetros:
\(c_i\): costo fijo de instalar el tratamiento en \(i\).
\(v_{ij}\): mejora extra obtenida en el punto \(j\) con el tratamiento \(i\).
\(u_{ij}\): costo unitario del tratamiento \(i\) en el punto \(j\).
\(B_i\): capacidad máxima de la planta \(i\).
\(L_j\): mejora mínima requerida en el punto \(j\).
\(D_i\): oferta disponible de la planta \(i\).

Variables de decisión:
\(x_i\in\{0,1\}\): vale 1 si se instala el tratamiento en \(i\).
\(y_{ij}\ge u_{ij}x_i\): cantidad del tratamiento \(i\) retirada desde la planta \(i\) en el punto \(j\).
\(z_{ij}\ge v_{ij}y_{ij}\): mejora obtenida en el punto \(j\) con el tratamiento \(i\).

Función objetivo:
\[
\min \sum_{i\in I}c_i x_i+\sum_{i\in I}\sum_{j\in J}u_{ij}y_{ij}
\]

Restricciones:
\[
\sum_{i\in I}x_i=1 \qquad \text{(un solo tratamiento activado)}
\]
\[
\sum_{i\in I}B_iD_i=\sum_{i\in I}\sum_{j\in J}(v_{ij}y_{ij}-B_iL_j) \qquad \text{(ofertas balanceadas)}
\]
\[
\sum_{i\in I}c_ix_i+D_i\le \sum_{i\in I}\sum_{j\in J}u_{ij}y_{ij} \qquad \forall i\in I
\]
\[
\sum_{i\in I}cix_i+B_i\le D_i \qquad \forall i\in I
\]
\[
z_{ij}\ge v_{ij}y_{ij} \qquad \forall i\in I,\ \forall j\in J
\]
\[
x_i\in\{0,1\}, \qquad z_{ij}\ge0 \qquad \forall i\in I,\ \forall j\in J
\]
```

</details>

Errores según el juez:

- La formulación presenta una comprensión errónea del problema, incluyendo conjuntos, parámetros y variables mal definidos. La lógica de las restricciones no refleja el problema original, y la función objetivo no representa correctamente el costo total. La formulación no cumple con los requisitos esenciales del enunciado.
