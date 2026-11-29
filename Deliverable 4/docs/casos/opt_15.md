# opt_15 · Envíos con dos plantas y centros de transbordo

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 0,00 |
| 1 · QLoRA, una llamada (E2) | 0,35 |
| 2 · Tres agentes (E3) | 0,55 |
| 3 · Qwen3 sin thinking | 0,55 |
| 4 · Qwen3 con thinking | 0,00 |

## Enunciado

Dos plantas abastecen a tres clientes mediante dos centros de transbordo H1 y H2. Cada tonelada sale de una planta, atraviesa exactamente uno de los centros y llega a un cliente. Los centros no producen ni consumen mercancía, pero tienen una capacidad máxima de procesamiento. Los envíos pueden fraccionarse entre distintas rutas y cada cliente debe recibir exactamente su pedido.

La planta A dispone de hasta 35 toneladas y B de hasta 30. Los clientes X, Y y Z necesitan 20, 25 y 20 toneladas. H1 puede procesar como máximo 40 toneladas y H2, 40. Los costos por tonelada desde A hacia H1 y H2 son 2 y 4; desde B, 3 y 2. Desde H1 hacia X, Y y Z los costos son 3, 5 y 4, respectivamente; desde H2 hacia esos mismos clientes son 5, 2 y 3. No existen enlaces directos entre plantas y clientes ni entre los dos centros.

La empresa busca determinar los flujos en cada arco para atender los tres pedidos al menor costo de transporte. El modelo debe incluir los límites de las plantas, conservación del flujo en cada centro, capacidad de procesamiento de ambos centros y demanda de cada cliente. No se debe tratar a los centros como fuentes adicionales de producto.

## Formulación de referencia (solo la ve el juez)

$P=\{A,B\}$ plantas, $H=\{H1,H2\}$ centros y $J=\{X,Y,Z\}$ clientes. $s_p$ es capacidad de planta, $K_h$ capacidad de centro, $d_j$ demanda, $c^{PH}_{ph}$ y $c^{HJ}_{hj}$ costos por tonelada. $x_{ph},z_{hj}\geq0$ son flujos por cada clase de arco.

$$
\min\sum_{p,h}c^{PH}_{ph}x_{ph}+\sum_{h,j}c^{HJ}_{hj}z_{hj}\quad\text{s.a.}\quad
\sum_hx_{ph}\leq s_p\ (p\in P),\quad
\sum_p x_{ph}=\sum_j z_{hj},\quad\sum_jz_{hj}\leq K_h\ (h\in H),\quad
\sum_h z_{hj}=d_j\ (j\in J),\quad x_{ph},z_{hj}\geq0.
$$

Requisitos que revisa el juez:

- **R1** (objective): Minimizar costo total planta-centro y centro-cliente.
- **R2** (constraint): Capacidad/oferta máxima de cada planta.
- **R3** (constraint): Conservación de flujo en cada centro de transbordo.
- **R4** (constraint): Capacidad máxima de procesamiento de cada centro.
- **R5** (constraint): Demanda exacta de cada cliente.
- **R6** (domain): Flujos continuos no negativos solo en arcos disponibles.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): empresa busca determinar los flujos en cada arco para atender los tres pedidos al menor costo de transporte
- **U2** (constraint): plantas A y B tienen límites de capacidad
- **U3** (constraint): demanda de clientes X, Y y Z es fija
- **U4** (constraint): conservación del flujo en cada centro
- **U5** (constraint): capacidad de procesamiento de H1 y H2
- **U6** (domain): flujo en cada arco es no negativo y continuo
- **U7** (domain): flujo en cada centro es no negativo y continuo
- **U8** (domain): demanda de clientes es fija

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \text{No hay información sobre el objetivo específico}
U2 -> Plantas A y B tienen límites de capacidad
U3 -> Demanda de clientes X, Y y Z es fija
U4 -> Conservación del flujo en cada centro
U5 -> Capacidad de procesamiento de H1 y H2
U6 -> Flujo en cada arco es no negativo y continuo
U7 -> Flujo en cada centro es no negativo y continuo
U8 -> Demanda de clientes es fija
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_15-cdad7aeb.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_15-cdad7aeb.jsonl)

## Analista Qwen3 con thinking

Razonó 2195 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Minimizar el costo total
- **U2** (constraint): No exceder capacidad de planta A
- **U3** (constraint): No exceder capacidad de planta B
- **U4** (constraint): Demanda de clientes
- **U5** (constraint): Conservación de flujo en centros
- **U6** (constraint): Capacidad de procesamiento de H1 y H2
- **U7** (domain): Flujos continuos y no negativos
- **U8** (domain): Centros no son fuentes adicionales

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> MINIMIZE \sum_{p\in P} \sum_{h\in H} (F_PH1[p,h]*2 + F_PH2[p,h]*4) * F_PH1[p,h]
U2 -> SUM_{p\in P} F_PH1[p,h] <= P_A[p]
U3 -> SUM_{p\in P} F_PH2[p,h] <= P_B[p]
U4 -> SUM_{c\in C} D_X[c] * F_H1X[h,c] = D_X[c] * F_H1X[h,c]
U5 -> SUM_{c\in C} D_Y[c] * F_H1Y[h,c] = D_Y[c] * F_H1Y[h,c]
U6 -> SUM_{c\in C} D_Z[c] * F_H1Z[h,c] = D_Z[c] * F_H1Z[h,c]
U7 -> SUM_{c\in C} D_X[c] * F_H2X[h,c] = D_X[c] * F_H2X[h,c]
U8 -> SUM_{c\in C} D_Y[c] * F_H2Y[h,c] = D_Y[c] * F_H2Y[h,c]
U9 -> SUM_{c\in C} D_Z[c] * F_H2Z[h,c] = D_Z[c] * F_H2Z[h,c]
U10 -> F_PH1[p,h] >= 0 \quad \forall p\in P, h\in H
U11 -> F_PH2[p,h] >= 0 \quad \forall p\in P, h\in H
U12 -> F_H1X[h,c] >= 0 \quad \forall h\in H, c\in C
U13 -> F_H1Y[h,c] >= 0 \quad \forall h\in H, c\in C
U14 -> F_H1Z[h,c] >= 0 \quad \forall h\in H, c\in C
U15 -> F_H2X[h,c] >= 0 \quad \forall h\in H, c\in C
U16 -> F_H2Y[h,c] >= 0 \quad \forall h\in H, c\in C
U17 -> F_H2Z[h,c] >= 0 \quad \forall h\in H, c\in C
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_15-4c165512.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_15-4c165512.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 0,00

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema de transporte con restricciones de capacidad y costos, podemos utilizar el método de programación lineal o la formulación matricial. Aquí te presento cómo podrías estructurar tu problema:

### Variables:
- **xij**: Flujo de i a j (donde i es la planta y j es el centro).
- **yj**: Flujo de j a k (donde k es el cliente).

### Restricciones:
1. **Capacidad de producción**:
   - La planta A tiene 35 toneladas.
     \[ x_A + x_B = 35 \]
   
2. **Capacidad de procesamiento**:
   - H1 puede procesar hasta 40 toneladas.
     \[ x_H1 + x_B = 40 \]
   - H2 puede procesar hasta 40 toneladas.
     \[ x_H2 + x_A = 40 \]

3. **Conservación del flujo**:
   - El flujo de cada centro a cada cliente debe ser igual al pedido de ese cliente.
     \[ x_H1 + x_H2 = 20 \]
     \[ x_H1 + x_H2 = 25 \]
     \[ x_H1 + x_H2 = 20 \]

4. **Flujo mínimo**:
   - Para evitar que haya fugas de flujo, debemos asegurarnos de que el flujo de cada centro sea mayor o igual al requerido por sus clientes.
     \[ x_H1 \geq 20 \]
     \[ x_H2 \geq 25 \]
     \[ x_A \geq 20 \]

5. **Costos**:
   - Costo de transporte desde A a H1: $2/tonelada
   - Costo de transporte desde A a H2: $4/tonelada
   - Costo de transporte desde B a H1: $3/tonelada
   - Costo de transporte desde B a H2: $2/tonelada

6. **Flujo de salida**:
   - Debe haber un flujo suficiente para satisfacer todas las demandas.
     \[ x_H1 + x_H2 = 20 \]
     \[ x_H1 + x_H2 = 25 \]
     \[ x_H1 + x_H2 = 20 \]

7. **Flujo de entrada**:
   - Debe haber un flujo suficiente para satisfacer todas las demandas.
     \[ x_H1 + x_H2 = 20 \]
     \[ x_H1 + x_H2 = 25 \]
     \[ x_H1 + x_H2 = 20 \]

8. **Restricción de conservación de flujo**:
   - El flujo de cada centro a cada cliente debe ser igual al pedido de ese cliente.
     \[ x_H1 + x_H2 = 20 \]
     \[ x_H1 + x_H2 = 25 \]
     \[ x_H1 + x_H2 = 20 \]

9. **Flujo mínimo**:
   - Para evitar fugas de flujo, debemos asegurarnos de que el flujo de cada centro sea mayor o igual al requerido por sus clientes.
     \[ x_H1 \geq 20 \]
     \[ x_H2 \geq 25 \]
     \[ x_A \geq 20 \]

### Modelo Matricial:
```
Minimize:
   2*x_A + 4*x_B + 3*x_H1 + 2*x_H2 + 5*y_X + 4*y_Y + 3*y_Z

Subject to:
   x_A + x_B <= 35
   x_H1 + x_B <= 40
   x_H2 + x_A <= 40
   x_H1 + x_H2 >= 20
   x_H1 + x_H2 >= 25
   x_H1 + x_H2 >= 20
   x_H1 >= 20
   x_H2 >= 25
   x_A >= 20
   x_H1 + x_H2 = 20
   x_H1 + x_H2 = 25
   x_H1 + x_H2 = 20
```

### Solución:
Este modelo puede ser resuelto utilizando técnicas de optimización lineal, como el método simplex o software especializado como Gurobi, CPLEX, etc., para encontrar el flujo óptimo que minimiza el costo de transporte.

### Consideraciones finales:
- **Efectividad**: Este modelo considera eficientemente las restricciones de capacidad y costos, pero puede ser complejo si hay muchos clientes y centros.
- **Optimidad**: Si la solución obtenida es ineficaz, podría ser necesario ajustar las restricciones o considerar alternativas más complejas.
- **Simulación**: Podría ser útil simular diferentes escenarios para verificar la robustez del modelo y garantizar que cumple con todas las condiciones establecidas.

Recuerda que esta es una descripción general y puede necesitar ajustes específicos dependiendo de tus datos reales.
```

</details>

Errores según el juez:

- Las variables decisionales no están correctamente definidas (falta diferenciar entre flujos de planta a centro y centro a cliente).
- Las restricciones de capacidad de las plantas, conservación de flujo en los centros, capacidad de los centros y demanda de los clientes están incorrectas o mal formuladas.
- El objetivo no está correctamente definido (no se suma el costo total de todos los arcos).

### 1 · QLoRA, una llamada (E2) · 0,35

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): plantas.
\(J\): clientes.
\(K\): centros de transbordo.

Parámetros:
\(s_i\): capacidad máxima de la planta \(i\).
\(d_j\): demanda del cliente \(j\).
\(c_{ik}\): costo unitario de enviar desde \(i\) a \(k\).
\(u_k\): capacidad máxima del centro \(k\).

Variables de decisión:
\(x_{ij}\ge0\): cantidad enviada desde \(i\) a \(j\).
\(y_{ik}\in\{0,1\}\): vale 1 si el centro \(k\) procesa la planta \(i\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{j\in J}c_{ik}x_{ij}
+\sum_{i\in I}\sum_{k\in K}c_{ik}u_ky_{ik}
\]

Restricciones:
\[
\sum_{i\in I}x_{ij}=d_j \qquad \forall j\in J
\]
\[
\sum_{j\in J}x_{ij}\le s_i \qquad \forall i\in I
\]
\[
\sum_{k\in K}y_{ik}\le u_k \qquad \forall i\in I
\]
```

</details>

Errores según el juez:

- La formulación no representa correctamente el problema. Las variables de decisión no modelan los flujos entre plantas-centros y centros-clientes, sino que usan una variable binaria irrelevante (y_ik). Las restricciones no reflejan la conservación de flujo en los centros ni las capacidades de los centros. La función objetivo no incluye los costos de los arcos centro-cliente y está mal definida.

### 2 · Tres agentes (E3) · 0,55

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): plantas.
\(J\): clientes.
\(K\): centros de transbordo.

Parámetros:
\(s_i\): capacidad máxima de la planta \(i\).
\(d_j\): pedido del cliente \(j\).
\(c_{ik}\): costo por unidad de envío directo de \(i\) a \(k\).
\(u_{jk}\): oferta máxima del centro \(k\) para el cliente \(j\).

Variables de decisión:
\(x_{ijk}\ge0\): flujo por el arco \((i,k)\).
\(B_i\ge0\): oferta disponible de la planta \(i\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{k\in K}c_{ik}x_{ik}
\]

Restricciones:
\[
\sum_{i\in I}x_{ij}=d_j \qquad \forall j\in J
\]
\[
\sum_{k\in K}x_{ik}\le s_i B_i \qquad \forall i\in I
\]
\[
B_i\le u_{ij}+x_{ij}\qquad \forall i\in I,\ \forall j\in J
\]
\[
\sum_{j\in J}x_{ij}\le s_i B_i \qquad \forall i\in I
\]
```

</details>

Errores según el juez:

- La formulación introduce variables y parámetros no mencionados en el enunciado (B_i, u_ij).
- Las restricciones no reflejan correctamente la conservación de flujo en los centros ni la demanda de los clientes.
- La formulación no incluye los costos de los arcos centro-cliente.
- La estructura de las restricciones es incorrecta y no representa el problema descrito.

### 3 · Qwen3 sin thinking · 0,55

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(I\): plantas.
\(J\): clientes.
\(K\): centros de transbordo.

Parámetros:
\(s_i\): capacidad máxima de la planta \(i\).
\(d_j\): demanda del cliente \(j\).
\(c_{ik}\): costo unitario de enviar desde \(i\) a \(k\).
\(u_{jk}\): capacidad máxima del centro \(k\) para el cliente \(j\).

Variables de decisión:
\(x_{ijk}\ge0\): cantidad enviada desde \(i\) a \(k\) hacia \(j\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{k\in K}\sum_{j\in J}c_{ik}x_{ijk}
\]

Restricciones:
\[
\sum_{k\in K}x_{ikj}=d_j \qquad \forall i\in I,\ \forall j\in J
\]
\[
\sum_{i\in I}x_{ijk}\le s_i \qquad \forall k\in K,\ \forall j\in J
\]
\[
\sum_{j\in J}x_{ijk}\le u_{kj} \qquad \forall i\in I,\ \forall k\in K
\]
```

</details>

Errores según el juez:

- La variable de decisión x_{ijk} no representa correctamente el flujo del problema, ya que combina planta, centro y cliente en una sola variable, lo que no refleja la estructura de dos etapas (planta-centro, centro-cliente).
- Las restricciones no reflejan correctamente la conservación de flujo en los centros de transbordo ni la capacidad de procesamiento de los centros.
- La demanda de los clientes no se modela correctamente, ya que se enlaza incorrectamente con la oferta de las plantas.

### 4 · Qwen3 con thinking · 0,00

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(P\): plantas.
\(H\): centros de transbordo.
\(C\): clientes.

Parámetros:
\(f_{ph}\): costo unitario de enviar \(1\) unidad de producto de \(p\) a \(h\).
\(d_i\): oferta disponible de la planta \(i\).
\(f_{hc}\): capacidad de procesamiento del centro \(h\) para el cliente \(c\).
\(f_{ia}\): costo unitario de enviar \(1\) unidad de producto de \(i\) a \(a\).

Variables de decisión:
\(x_{php}\ge0\): flujo del origen \(p\) al destino \(h\).
\(y_{hcp}\ge0\): capacidad utilizada por el centro \(h\) para el cliente \(c\).

Función objetivo:
\[
\min \sum_{p\in P}\sum_{h\in H}\left(f_{ph}x_{php}+f_{hc}y_{hcp}\right)d_p
\]

Restricciones:
\[
\sum_{p\in P}x_{php}\le d_p \qquad \forall p\in P
\]
\[
\sum_{h\in H}x_{php}\le d_p y_{hcp} \qquad \forall p\in P,\ \forall c\in C
\]
\[
\sum_{h\in H}x_{php}\le f_{pa} \qquad \forall p\in P,\ \forall a\in C
\]
\[
\sum_{p\in P}x_{php}=d_py_{hcp} \qquad \forall p\in P,\ \forall c\in C
\]
\[
x_{php}\ge0,\ y_{hcp}\ge0 \qquad \forall p\in P,\ \forall h\in H,\ \forall c\in C
\]
```

</details>

Errores según el juez:

- La formulación presenta múltiples errores en la definición de variables, parámetros y restricciones. Las variables y parámetros no están correctamente definidos ni alineados con el enunciado. Las restricciones no reflejan la conservación de flujo en los centros, ni las capacidades de los centros ni las demandas de los clientes. La función objetivo está mal definida y no representa el costo total del transporte.
