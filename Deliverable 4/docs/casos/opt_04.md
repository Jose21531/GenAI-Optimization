# opt_04 · Distribución de fruta según calidad promedio

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 0,00 |
| 1 · QLoRA, una llamada (E2) | 0,00 |
| 2 · Tres agentes (E3) | 0,00 |
| 3 · Qwen3 sin thinking | 0,00 |
| 4 · Qwen3 con thinking | 0,00 |

## Enunciado

Una procesadora dispone de naranjas de grado 9 y de grado 6, medidos en una escala donde un valor mayor representa mejor calidad. Puede destinarlas a bolsas de fruta fresca o a la elaboración de jugo. Las naranjas de cada grado pueden dividirse entre ambos destinos y una parte de la cosecha puede quedar sin utilizar. Las exigencias de calidad se aplican al promedio ponderado de las naranjas efectivamente destinadas a cada producto.

Se dispone de hasta 100 toneladas de grado 9 y 120 toneladas de grado 6. Las bolsas de fruta fresca requieren calidad promedio de al menos 8 y dejan una contribución de 80 unidades monetarias por tonelada utilizada. El jugo requiere promedio de al menos 7,5 y deja 50 por tonelada. Por compromisos comerciales deben prepararse al menos 40 toneladas de fruta fresca y 50 de jugo; el equipamiento permite como máximo 130 toneladas de fruta fresca y 120 de jugo. Las contribuciones son independientes del grado de origen una vez cumplida la calidad del producto final.

Se debe decidir cuántas toneladas de cada grado enviar a cada destino para maximizar la contribución total. El modelo debe conservar por separado las disponibilidades de cada grado, las cantidades mínima y máxima de cada producto y las dos condiciones de promedio de calidad, sin imponer que toda la cosecha sea procesada.

## Formulación de referencia (solo la ve el juez)

$G=\{9,6\}$ son grados y $P=\{F,J\}$ productos fruta fresca y jugo. $s_g$ es disponibilidad de grado $g$, $q_g=g$ calidad, $Q_p$ calidad mínima, $l_p,u_p$ producción mínima y máxima y $v_p$ contribución por tonelada. $x_{gp}\geq0$ son toneladas de grado $g$ destinadas a $p$.

$$
\max\sum_{p\in P}v_p\sum_{g\in G}x_{gp}\quad\text{s.a.}\quad
\sum_p x_{gp}\leq s_g\ (g\in G),\quad
l_p\leq\sum_gx_{gp}\leq u_p\ (p\in P),\quad
\sum_g(q_g-Q_p)x_{gp}\geq0\ (p\in P),\quad x_{gp}\geq0.
$$

Requisitos que revisa el juez:

- **R1** (objective): Maximizar contribución total de toneladas destinadas a productos.
- **R2** (constraint): Disponibilidad separada por grado.
- **R3** (constraint): Mínimo y máximo de toneladas por producto.
- **R4** (constraint): Calidad promedio mínima de cada producto correctamente linealizada.
- **R5** (domain): Variables continuas no negativas; no obligar a usar toda la cosecha.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): Maximizar la contribución total
- **U2** (constraint): No superar 100 toneladas de grado 9
- **U3** (constraint): No superar 120 toneladas de grado 6
- **U4** (constraint): Promedio de calidad de las bolsas de fruta fresca ≥ 8
- **U5** (constraint): Promedio de calidad del jugo ≥ 7.5
- **U6** (domain): Hectáreas continuas y no negativas
- **U7** (domain): Toneladas de fruta fresca ≥ 40
- **U8** (domain): Toneladas de jugo ≥ 50
- **U9** (domain): Toneladas de fruta fresca ≤ 130
- **U10** (domain): Toneladas de jugo ≤ 120

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_04-52e64464.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_04-52e64464.jsonl)

## Analista Qwen3 con thinking

Razonó 1167 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Maximizar la contribución total
- **U2** (constraint): Promedio de calidad para fresco ≥ 8
- **U3** (constraint): Promedio de calidad para jugo ≥ 7.5
- **U4** (constraint): Producción de fresco ≥ 40
- **U5** (constraint): Producción de jugo ≥ 50
- **U6** (constraint): Producción de fresco ≤ 130
- **U7** (constraint): Producción de jugo ≤ 120
- **U8** (constraint): Disponibilidad de grado 9 ≤ 100
- **U9** (constraint): Disponibilidad de grado 6 ≤ 120
- **U10** (constraint): Promedio de calidad aplicado a cada producto
- **U11** (domain): Hectáreas continuas y no negativas

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{Maximize } \sum_{G=9}^{6} \left( \frac{x_G^{\text{frisco}} + y_G^{\text{frisco}}}{2} \right) \cdot 80
U2 -> \sum_{G=9}^{6} x_G^{\text{frisco}} + y_G^{\text{frisco}} \le 100
U3 -> \sum_{G=9}^{6} x_G^{\text{jugo}} + y_G^{\text{jugo}} \le 120
U4 -> \sum_{G=9}^{6} x_G^{\text{frisco}} \ge 40
U5 -> \sum_{G=9}^{6} x_G^{\text{jugo}} \ge 50
U6 -> \sum_{G=9}^{6} x_G^{\text{frisco}} + y_G^{\text{frisco}} \le 130
U7 -> \sum_{G=9}^{6} x_G^{\text{jugo}} + y_G^{\text{jugo}} \le 120
U8 -> x_9^{\text{frisco}} + x_9^{\text{jugo}} + x_6^{\text{frisco}} + x_6^{\text{jugo}} \le 100
U9 -> x_9^{\text{frisco}} + x_9^{\text{jugo}} + x_6^{\text{frisco}} + x_6^{\text{jugo}} \le 120
U10 -> \frac{x_9^{\text{frisco}} + y_9^{\text{frisco}}}{2} \ge 8
U11 -> \frac{x_9^{\text{jugo}} + y_9^{\text{jugo}}}{2} \ge 7.5
U12 -> x_9^{\text{frisco}} \ge 0, x_9^{\text{jugo}} \ge 0, x_6^{\text{frisco}} \ge 0, x_6^{\text{jugo}} \ge 0
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_04-43f872fc.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_04-43f872fc.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 0,00

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema, podemos usar un método matemático llamado "Programación Lineal". Esta técnica nos permitirá optimizar nuestra decisión de cómo distribuir las naranjas según los requisitos de calidad y las limitaciones de capacidad.

### Variables:
- \( x_1 \): Toneladas de grado 9 destinadas a frutas frescas.
- \( x_2 \): Toneladas de grado 9 destinadas a jugo.
- \( x_3 \): Toneladas de grado 6 destinadas a frutas frescas.
- \( x_4 \): Toneladas de grado 6 destinadas a jugo.

### Ecuaciones:

1. **Suma de toneladas**: La suma total de las toneladas de naranjas destinadas a frutas frescas y jugo debe ser igual a la cantidad disponible (100 + 120 = 220 toneladas).
   - \( x_1 + x_2 + x_3 + x_4 = 220 \)

2. **Promedio de calidad**: Para frutas frescas, la contribución promedio es 80 unidades monetarias por tonelada. Para jugo, es 50 unidades monetarias por tonelada.
   - \( 8x_1 + 7.5x_3 = 40 \) (para frutas frescas)
   - \( 5x_2 + 50x_4 = 50 \) (para jugo)

3. **Capacidad de producción**: No se pueden producir más de 130 toneladas de frutas frescas ni 120 toneladas de jugo.
   - \( x_1 + x_2 \leq 130 \)
   - \( x_3 + x_4 \leq 120 \)

4. **Restricciones de grado de origen**:
   - \( 9x_1 + 6x_3 \geq 100 \) (grado 9)
   - \( 9x_2 + 6x_4 \geq 120 \) (grado 6)

### Modelo Matemático

La función objetivo es maximizar la contribución total:
\[ \text{Maximize} \quad 80x_1 + 50x_3 + 5x_2 + 50x_4 \]

Con las siguientes restricciones:
1. \( x_1 + x_2 + x_3 + x_4 = 220 \)
2. \( 8x_1 + 7.5x_3 = 40 \)
3. \( 5x_2 + 50x_4 = 50 \)
4. \( x_1 + x_2 \leq 130 \)
5. \( x_3 + x_4 \leq 120 \)
6. \( 9x_1 + 6x_3 \geq 100 \)
7. \( 9x_2 + 6x_4 \geq 120 \)

### Solución

Primero resolvemos las ecuaciones lineales para encontrar valores aproximados para \( x_1, x_2, x_3, x_4 \).

1. Resolvamos \( 8x_1 + 7.5x_3 = 40 \):
   - \( x_1 = \frac{40 - 7.5x_3}{8} \)

2. Resolvamos \( 5x_2 + 50x_4 = 50 \):
   - \( x_2 = \frac{50 - 50x_4}{5} \)

3. Resolvamos \( 9x_1 + 6x_3 \geq 100 \):
   - \( x_3 \geq \frac{100 - 9x_1}{6} \)

4. Resolvamos \( 9x_2 + 6x_4 \geq 120 \):
   - \( x_4 \geq \frac{120 - 9x_2}{6} \)

Ahora, combinamos estas ecuaciones con las restricciones de capacidad y grado de origen para obtener los valores óptimos.

Finalmente, calcularemos los valores de \( x_1, x_2, x_3, x_4 \) utilizando estos cálculos y verificaremos si cumple todas las restricciones.

Este proceso requerirá un programa de programación lineal o software de optimización para realizarlo exactamente. Sin embargo, esta descripción te da una idea general de cómo resolver este tipo de problema.
```

</details>

Errores según el juez:

- La formulación del objetivo es incorrecta: la contribución por tonelada no se aplica correctamente a las variables. La contribución de 80 y 50 se asigna incorrectamente a x3 y x2, respectivamente, y no se considera la contribución de las variables x2 y x4 en el objetivo.
- La restricción de disponibilidad por grado está incorrectamente formulada. Las ecuaciones 9x1 + 6x3 ≥ 100 y 9x2 + 6x4 ≥ 120 no representan la disponibilidad de grados, sino una condición de promedio de calidad.
- Las restricciones de promedio de calidad están incorrectamente formuladas. Las ecuaciones 8x1 + 7.5x3 = 40 y 5x2 + 50x4 = 50 no representan la calidad promedio, sino una ecuación lineal sin sentido en el contexto del problema.
- La restricción de que la suma total de toneladas debe ser igual a 220 es incorrecta y no se menciona en el enunciado. El problema permite que parte de la cosecha no se utilice.
- Las variables decisionales no están correctamente definidas ni separadas por grado y producto, lo que lleva a una formulación incorrecta de todas las restricciones y el objetivo.

### 1 · QLoRA, una llamada (E2) · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): grados de naranja.
\(P\): tipos de producto (fruta fresca, jugo).

Parámetros:
\(b_i\): capacidad disponible del grado \(i\).
\(c_p\): costo unitario del producto \(p\).
\(u_p\): requerimiento mínimo de calidad del producto \(p\).
\(L_{ip},U_{ip}\): límites inferior y superior de disponibilidad del grado \(i\) del producto \(p\).
\(u_{fp},u_{gp}\): límites inferior y superior de producción del producto \(p\).

Variables de decisión:
\(x_{ip}\in\mathbb Z^{+}:\) cantidad del grado \(i\) enviada al producto \(p\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{p\in P}c_px_{ip}
\]

Restricciones:
\[
\sum_{i\in I}x_{ip}\le b_i \qquad \forall p\in P
\]
\[
\frac{\sum_{i\in I}cx_{ip}}{u_p}\ge u_{fp} \qquad \forall p\in P
\]
\[
\frac{\sum_{i\in I}cx_{ip}}{g_p}\ge u_{gp} \qquad \forall p\in P
\]
\[
L_{ip}x_{ip}\le u_{ip}x_{ip}\le U_{ip}x_{ip}\qquad \forall i\in I,\ \forall p\in P
\]
```

</details>

Errores según el juez:

- La formulación presenta múltiples errores esenciales: objetivo incorrecto, restricciones mal formuladas, dominios de variables incorrectos, y condiciones de calidad no linealizadas correctamente.

### 2 · Tres agentes (E3) · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): grados de naranja.
\(J\): tipos de producto (fruta fresca, jugo).

Parámetros:
\(u_i\): capacidad disponible del grado \(i\).
\(p_j\): precio unitario del producto \(j\).
\(a_{ij}\): cantidad del grado \(i\) destinada al producto \(j\).
\(c_{ij}\): requerimiento mínimo de la calidad del grado \(i\) en el producto \(j\).
\(b_j\): oferta mínima del producto \(j\).

Variables de decisión:
\(x_{ij}\ge0\): cantidad del grado \(i\) enviada al producto \(j\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{j\in J}(p_ja_{ij}x_{ij})
\]

Restricciones:
\[
\sum_{i\in I}x_{ij}\le u_i \qquad \forall j\in J
\]
\[
\sum_{j\in J}c_{ij}x_{ij}\ge b_j \qquad \forall i\in I
\]
\[
\sum_{i\in I}x_{ij}\ge b_j \qquad \forall j\in J
\]
\[
\sum_{i\in I}x_{ij}\le u_i \qquad \forall j\in J
\]
\[
\frac{1}{8}\sum_{i\in I}x_{ij}\ge b_j \qquad \forall j\in J
\]
\[
\frac{1}{7.5}\sum_{i\in I}x_{ij}\le b_j \qquad \forall j\in J
\]
```

</details>

Errores según el juez:

- La función objetivo está mal definida: incluye un parámetro 'a_ij' que no está definido y multiplica incorrectamente 'p_j' y 'a_ij' en lugar de simplemente multiplicar por 'p_j'.
- Las restricciones de disponibilidad (R2) están mal formuladas: la suma sobre 'i' no puede ser menor o igual a 'u_i' para cada 'j', ya que 'u_i' es la disponibilidad por grado, no por producto.
- Las restricciones de mínimo y máximo de producción (R3) están mal formuladas: la estructura es incorrecta y no refleja las cantidades mínimas y máximas por producto.
- Las restricciones de calidad promedio (R4) están mal formuladas: no se representa correctamente el promedio ponderado de calidad, y las desigualdades son inválidas o no coherentes con el enunciado.
- Las variables decisionales no están correctamente definidas: 'a_ij' no es una variable de decisión, sino una cantidad destinada, que ya está representada por 'x_ij'.

### 3 · Qwen3 sin thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): grados de naranja.
\(P\): tipos de producto (fruta fresca, jugo).

Parámetros:
\(b_i\): capacidad disponible del grado \(i\).
\(c_p\): costo unitario del producto \(p\).
\(u_p\): requerimiento mínimo de calidad del producto \(p\).
\(L_{ip},U_{ip}\): límites inferior y superior de disponibilidad del grado \(i\) del producto \(p\).
\(u_{fp},u_{gp}\): límites inferior y superior de producción del producto \(p\).
\(L_{ip}',U_{ip}'\): límites inferiores y superiores de calidad del grado \(i\) del producto \(p\).

Variables de decisión:
\(x_{ip}\in\mathbb Z^{+}: \) cantidad del grado \(i\) enviada al producto \(p\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{p\in P}c_px_{ip}
\]

Restricciones:
\[
\sum_{i\in I}x_{ip}\le b_i \qquad \forall p\in P
\]
\[
\frac{\sum_{i\in I}cx_{ip}}{u_p}\ge u_{fp} \qquad \forall p\in P
\]
\[
\frac{\sum_{i\in I}cx_{ip}}{g_p}\ge u_{gp} \qquad \forall p\in P
\]
\[
L_{ip}x_{ip}\le u_{ip}x_{ip}\le U_{ip}x_{ip}\qquad \forall i\in I,\ \forall p\in P
\]
\[
L'_{ip}x_{ip}\le u'_{ip}x_{ip}\le U'_{ip}x_{ip}\qquad \forall i\in I,\ \forall p\in P
\]
```

</details>

Errores según el juez:

- La formulación presenta múltiples errores esenciales: objetivo incorrecto, restricciones mal definidas, condiciones de calidad no linealizadas correctamente, dominios de variables incorrectos y parámetros no coherentes con el enunciado.

### 4 · Qwen3 con thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): grados de naranja.
\(K\): tipos de productos (fruta fresca, jugo).

Parámetros:
\(c_i\): precio unitario del producto \(i\).
\(u_i\): capacidad disponible del grado \(i\).
\(b_k\): oferta mínima del producto \(k\).
\(a_{ik}\): calidad promedio requerida del grado \(i\) para el producto \(k\).
\(w_{ik}\): contribución unitaria del producto \(k\) con esa calidad.

Variables de decisión:
\(x_{ik}\in\mathbb Z_{\ge0}\): cantidad del grado \(i\) enviada al producto \(k\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{k\in K}(c_ix_{ik})
\]

Restricciones:
\[
\sum_{i\in I}x_{ik}\le u_i \qquad \forall k\in K
\]
\[
\sum_{i\in I}a_{ik}x_{ik}\ge b_k \qquad \forall k\in K
\]
\[
\sum_{i\in I}w_{ik}x_{ik}\ge b_k \qquad \forall k\in K
\]
\[
\sum_{i\in I}x_{ik}\le w_{ik}u_i \qquad \forall k\in K
\]
\[
\sum_{i\in I}x_{ik}\le u_i \qquad \forall k\in K
\]
\[
\sum_{i\in I}x_{ik}\le 100 \qquad \forall k\in K
\]
\[
\sum_{i\in I}x_{ik}\le 120 \qquad \forall k\in K
\]
\[
\sum_{i\in I}x_{ik}\ge 40 \qquad \forall k\in K
\]
\[
\sum_{i\in I}x_{ik}\ge 50 \qquad \forall k\in K
\]
\[
\sum_{i\in I}a_{ik}x_{ik}\ge 8b_k \qquad \forall k\in K
\]
\[
\sum_{i\in I}w_{ik}x_{ik}\ge 7.5b_k \qquad \forall k\in K
\]
\[
\sum_{i\in I}a_{ik}x_{ik}\ge 8b_k \qquad \forall k\in K
\]
\[
\sum_{i\in I}w_{ik}x_{ik}\ge 7.5b_k \qquad \forall k\in K
\]
\[
\sum_{i\in I}a_{ik}x_{ik}\ge 8b_k \qquad \forall k\in K
\]
\[
\sum_{i\in I}w_{ik}x_{ik}\ge 7.5b_k \qquad \forall k\in K
\]
```

</details>

Errores según el juez:

- La función objetivo está definida incorrectamente, usando parámetros no definidos (c_i) y no representa la contribución total de los productos.
- Las restricciones de disponibilidad por grado están mal formuladas y no reflejan la lógica del problema.
- Las restricciones de mínimo y máximo por producto están repetidas y mal definidas, con parámetros incorrectos (b_k, w_{ik}).
- La formulación de las restricciones de calidad promedio está incorrecta y no sigue la lógica del promedio ponderado.
- Las variables se definen como enteras, lo cual contradice el requisito de variables continuas no negativas.
