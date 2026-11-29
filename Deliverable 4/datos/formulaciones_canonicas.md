# Formulaciones canónicas del corpus de entrenamiento

Una por familia; las 21 variantes de la familia comparten esta salida. Se muestra un enunciado de ejemplo.

## F01 · product_mix (LP, basic)

**Enunciado de ejemplo (F01_01).** Para apoyar la planificación, se necesita formular el siguiente problema de optimización. Una planta puede fabricar los productos P1, P2, P3. Las utilidades unitarias son P1=19, P2=43, P3=53. Usa los recursos R1, R2, R3; los consumos por unidad son R1: P1=6, P2=7, P3=5; R2: P1=4, P2=8, P3=2; R3: P1=3, P2=3, P3=4. Las disponibilidades son R1=72, R2=28, R3=30 y las demandas máximas son P1=39, P2=35, P3=16. Se pueden producir cantidades fraccionarias y no existe obligación de fabricar un mínimo de cada producto. La empresa desea maximizar la utilidad total sin superar ningún recurso ni la demanda máxima de cada producto. Represente todas las condiciones mediante una formulación LP/MILP, sin obtener valores óptimos.

```text
Conjuntos:
\(P\): productos.
\(R\): recursos.

Parámetros:
\(p_i\): utilidad unitaria del producto \(i\in P\).
\(a_{ri}\): consumo del recurso \(r\in R\) por unidad del producto \(i\).
\(b_r\): disponibilidad del recurso \(r\).
\(u_i\): demanda máxima del producto \(i\).

Variables de decisión:
\(x_i\ge 0\): cantidad a producir del producto \(i\).

Función objetivo:
\[
\max \sum_{i\in P} p_i x_i
\]

Restricciones:
\[
\sum_{i\in P} a_{ri}x_i \le b_r \qquad \forall r\in R
\]
\[
0\le x_i\le u_i \qquad \forall i\in P
\]
```

## F02 · diet (LP, basic)

**Enunciado de ejemplo (F02_01).** La gerencia solicita una formulación matemática del problema que se presenta a continuación. Se prepara una mezcla alimentaria con los ingredientes A1, A2, A3, A4 y nutrientes N1, N2, N3. Los costos por porción son A1=2, A2=8, A3=5, A4=2. Los aportes nutricionales son N1: A1=2, A2=9, A3=9, A4=10; N2: A1=5, A2=10, A3=5, A4=5; N3: A1=11, A2=10, A3=8, A4=3. Los mínimos requeridos son N1=150, N2=120, N3=150 y por disponibilidad se puede usar como máximo A1=13, A2=16, A3=19, A4=16 porciones de cada ingrediente. Las cantidades pueden ser fraccionarias. Se busca cumplir todos los mínimos nutricionales al menor costo. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(F\): ingredientes.
\(N\): nutrientes.

Parámetros:
\(c_i\): costo por unidad del ingrediente \(i\in F\).
\(a_{ni}\): aporte del nutriente \(n\in N\) por unidad del ingrediente \(i\).
\(b_n\): requerimiento mínimo del nutriente \(n\).
\(u_i\): disponibilidad máxima del ingrediente \(i\).

Variables de decisión:
\(x_i\ge 0\): cantidad del ingrediente \(i\) utilizada.

Función objetivo:
\[
\min \sum_{i\in F} c_i x_i
\]

Restricciones:
\[
\sum_{i\in F} a_{ni}x_i \ge b_n \qquad \forall n\in N
\]
\[
0\le x_i\le u_i \qquad \forall i\in F
\]
```

## F03 · single_product_blending (LP, intermediate)

**Enunciado de ejemplo (F03_01).** La administración desea determinar un plan factible que represente explícitamente todas las decisiones relevantes. Debe producirse exactamente 65 unidades de una mezcla usando I1, I2, I3, I4. Los costos unitarios son I1=5, I2=9, I3=5, I4=2 y las disponibilidades I1=45, I2=31, I3=28, I4=38. Se controlan las propiedades Q1, Q2; sus valores por ingrediente son Q1: I1=36, I2=72, I3=82, I4=32; Q2: I1=48, I2=79, I3=74, I4=32. En la mezcla final, el promedio de cada propiedad debe quedar entre los límites Q1:[43.9,59.9], Q2:[47.6,63.6]. Las cantidades son continuas. Se desea minimizar el costo de la mezcla. Entregue solamente el modelo matemático correspondiente, manteniendo la formulación en forma paramétrica.

```text
Conjuntos:
\(I\): ingredientes.
\(Q\): propiedades de calidad.

Parámetros:
\(c_i\): costo unitario del ingrediente \(i\).
\(u_i\): disponibilidad máxima del ingrediente \(i\).
\(a_{qi}\): nivel de la propiedad \(q\) en el ingrediente \(i\).
\(L_q,U_q\): límites inferior y superior de la propiedad \(q\).
\(D\): cantidad total de mezcla requerida.

Variables de decisión:
\(x_i\ge 0\): cantidad del ingrediente \(i\) en la mezcla.

Función objetivo:
\[
\min \sum_{i\in I} c_i x_i
\]

Restricciones:
\[
\sum_{i\in I}x_i=D
\]
\[
L_qD\le \sum_{i\in I}a_{qi}x_i\le U_qD \qquad \forall q\in Q
\]
\[
0\le x_i\le u_i \qquad \forall i\in I
\]
```

## F04 · multi_product_blending (LP, hard)

**Enunciado de ejemplo (F04_01).** La administración desea determinar un plan factible que represente explícitamente todas las decisiones relevantes. Una planta formula los productos P1, P2 usando los ingredientes I1, I2, I3. Debe entregar exactamente P1=41, P2=45 unidades. Los costos de ingredientes son I1=2, I2=4, I3=4 y las existencias compartidas I1=64, I2=64, I3=71. Los niveles de calidad por ingrediente son Q1: I1=43, I2=75, I3=37; Q2: I1=71, I2=64, I3=39. Los rangos de calidad requeridos son P1: Q1=[41.7,61.7], Q2=[48.0,68.0]; P2: Q1=[41.7,61.7], Q2=[48.0,68.0]. Las cantidades son fraccionarias y ambos productos compiten por el mismo inventario. Se busca minimizar el costo total de ingredientes, controlando por separado la calidad de cada producto y el consumo agregado de cada ingrediente. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(I\): ingredientes.
\(P\): productos.
\(Q\): propiedades de calidad.

Parámetros:
\(c_i\): costo unitario del ingrediente \(i\).
\(u_i\): disponibilidad total del ingrediente \(i\).
\(d_p\): cantidad requerida del producto \(p\).
\(a_{qi}\): nivel de la propiedad \(q\) en el ingrediente \(i\).
\(L_{qp},U_{qp}\): límites de calidad para la propiedad \(q\) del producto \(p\).

Variables de decisión:
\(x_{ip}\ge 0\): cantidad del ingrediente \(i\) usada en el producto \(p\).

Función objetivo:
\[
\min \sum_{p\in P}\sum_{i\in I}c_i x_{ip}
\]

Restricciones:
\[
\sum_{i\in I}x_{ip}=d_p \qquad \forall p\in P
\]
\[
L_{qp}d_p\le \sum_{i\in I}a_{qi}x_{ip}\le U_{qp}d_p
\qquad \forall q\in Q,\ \forall p\in P
\]
\[
\sum_{p\in P}x_{ip}\le u_i \qquad \forall i\in I
\]
```

## F05 · balanced_transportation (LP, basic)

**Enunciado de ejemplo (F05_01).** La gerencia solicita una formulación matemática del problema que se presenta a continuación. Las plantas Pl1, Pl2, Pl3 abastecen a los clientes Cl1, Cl2, Cl3. Las ofertas son Pl1=45, Pl2=29, Pl3=24 y las demandas, que en total coinciden con la oferta, son Cl1=41, Cl2=8, Cl3=49. Los costos unitarios de transporte son Pl1: Cl1=5, Cl2=12, Cl3=4; Pl2: Cl1=5, Cl2=4, Cl3=9; Pl3: Cl1=7, Cl2=3, Cl3=11. Los envíos pueden fraccionarse y no existen costos fijos. Cada cliente debe recibir exactamente su demanda y toda la oferta disponible debe distribuirse. Se desea minimizar el costo total. Formule el modelo matemático sin resolver numéricamente la instancia.

```text
Conjuntos:
\(I\): orígenes.
\(J\): destinos.

Parámetros:
\(s_i\): oferta del origen \(i\).
\(d_j\): demanda del destino \(j\).
\(c_{ij}\): costo unitario de enviar desde \(i\) a \(j\).

Variables de decisión:
\(x_{ij}\ge0\): cantidad enviada desde \(i\) a \(j\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{j\in J}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{j\in J}x_{ij}=s_i \qquad \forall i\in I
\]
\[
\sum_{i\in I}x_{ij}=d_j \qquad \forall j\in J
\]
```

## F06 · capacitated_transportation (LP, basic)

**Enunciado de ejemplo (F06_01).** La organización debe tomar una decisión de planificación para el próximo período. Los centros Bod1, Bod2, Bod3 pueden despachar a Cli1, Cli2, Cli3, Cli4. Sus capacidades máximas son Bod1=34, Bod2=23, Bod3=33; las demandas exactas son Cli1=19, Cli2=19, Cli3=23, Cli4=17. Los costos por unidad son Bod1: Cli1=4, Cli2=5, Cli3=2, Cli4=12; Bod2: Cli1=3, Cli2=15, Cli3=6, Cli4=15; Bod3: Cli1=4, Cli2=14, Cli3=6, Cli4=5. No es obligatorio utilizar toda la capacidad disponible, pero cada cliente debe ser atendido completamente. Los flujos son continuos. Se requiere el plan de costo mínimo. Entregue solamente el modelo matemático correspondiente, manteniendo la formulación en forma paramétrica.

```text
Conjuntos:
\(I\): centros de suministro.
\(J\): clientes.

Parámetros:
\(s_i\): capacidad máxima del centro \(i\).
\(d_j\): demanda del cliente \(j\).
\(c_{ij}\): costo unitario de envío de \(i\) a \(j\).

Variables de decisión:
\(x_{ij}\ge0\): cantidad enviada de \(i\) a \(j\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{j\in J}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{j\in J}x_{ij}\le s_i \qquad \forall i\in I
\]
\[
\sum_{i\in I}x_{ij}=d_j \qquad \forall j\in J
\]
```

## F07 · transshipment (LP, intermediate)

**Enunciado de ejemplo (F07_01).** La gerencia solicita una formulación matemática del problema que se presenta a continuación. Las fuentes S1, S2 envían producto a los clientes D1, D2, D3 exclusivamente a través de los centros de transbordo H1, H2. Las ofertas son S1=37, S2=30, las demandas exactas D1=18, D2=16, D3=33 y las capacidades de procesamiento H1=67, H2=36. Los costos fuente-centro son S1: H1=4, H2=1; S2: H1=4, H2=1 y los costos centro-cliente son H1: D1=7, D2=1, D3=2; H2: D1=2, D2=6, D3=1. Los centros no crean ni consumen producto: todo lo que ingresa debe salir. Se busca minimizar el costo total. Represente todas las condiciones mediante una formulación LP/MILP, sin obtener valores óptimos.

```text
Conjuntos:
\(S\): fuentes.
\(H\): centros de transbordo.
\(D\): destinos.

Parámetros:
\(s_i\): oferta de la fuente \(i\).
\(d_j\): demanda del destino \(j\).
\(u_h\): capacidad del centro \(h\).
\(c^{SH}_{ih}\): costo unitario de \(i\in S\) a \(h\in H\).
\(c^{HD}_{hj}\): costo unitario de \(h\in H\) a \(j\in D\).

Variables de decisión:
\(x_{ih}\ge0\): flujo de la fuente \(i\) al centro \(h\).
\(y_{hj}\ge0\): flujo del centro \(h\) al destino \(j\).

Función objetivo:
\[
\min \sum_{i\in S}\sum_{h\in H}c^{SH}_{ih}x_{ih}
+\sum_{h\in H}\sum_{j\in D}c^{HD}_{hj}y_{hj}
\]

Restricciones:
\[
\sum_{h\in H}x_{ih}\le s_i \qquad \forall i\in S
\]
\[
\sum_{i\in S}x_{ih}=\sum_{j\in D}y_{hj} \qquad \forall h\in H
\]
\[
\sum_{i\in S}x_{ih}\le u_h \qquad \forall h\in H
\]
\[
\sum_{h\in H}y_{hj}=d_j \qquad \forall j\in D
\]
```

## F08 · minimum_cost_flow (LP, intermediate)

**Enunciado de ejemplo (F08_01).** La gerencia solicita una formulación matemática del problema que se presenta a continuación. En la red dirigida con nodos S, A, B, C, T se deben transportar exactamente 21 unidades desde S hasta T. Los únicos arcos disponibles son S-A(c=3,u=40), S-B(c=4,u=36), A-B(c=3,u=24), A-C(c=7,u=43), B-C(c=4,u=46), B-T(c=8,u=43), C-T(c=8,u=33). Los nodos A, B y C son de transbordo y deben conservar flujo. Cada arco tiene su propio costo y capacidad; no existen envíos en sentido contrario salvo que se indique explícitamente. Se desea minimizar el costo total de transportar las 21 unidades. Se pide definir conjuntos, parámetros, variables, objetivo y restricciones, sin calcular la solución óptima.

```text
Conjuntos:
\(N\): nodos.
\(E\subseteq N\times N\): arcos dirigidos.

Parámetros:
\(c_{ij}\): costo unitario del arco \((i,j)\in E\).
\(u_{ij}\): capacidad del arco \((i,j)\).
\(b_i\): oferta neta del nodo \(i\), positiva en la fuente, negativa en el destino y cero en nodos de transbordo.

Variables de decisión:
\(x_{ij}\ge0\): flujo por el arco \((i,j)\).

Función objetivo:
\[
\min \sum_{(i,j)\in E}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{j:(i,j)\in E}x_{ij}-\sum_{j:(j,i)\in E}x_{ji}=b_i
\qquad \forall i\in N
\]
\[
0\le x_{ij}\le u_{ij}\qquad \forall(i,j)\in E
\]
```

## F09 · maximum_flow (LP, intermediate)

**Enunciado de ejemplo (F09_01).** Para apoyar la planificación, se necesita formular el siguiente problema de optimización. Se dispone de una red dirigida con nodos S, A, B, C, T y arcos S-A(cap=19), S-B(cap=26), A-B(cap=12), A-C(cap=32), B-C(cap=24), B-T(cap=29), C-T(cap=13). S es la fuente y T el destino. Se desea determinar simultáneamente el flujo de cada arco y la máxima cantidad total que puede enviarse desde S hasta T. En A, B y C debe cumplirse conservación de flujo y cada conexión tiene un límite independiente. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(N\): nodos.
\(E\subseteq N\times N\): arcos dirigidos.
\(s\in N\): fuente.
\(t\in N\): destino.

Parámetros:
\(u_{ij}\): capacidad del arco \((i,j)\in E\).

Variables de decisión:
\(x_{ij}\ge0\): flujo por el arco \((i,j)\).
\(F\ge0\): flujo total enviado de \(s\) a \(t\).

Función objetivo:
\[
\max F
\]

Restricciones:
\[
\sum_{j:(s,j)\in E}x_{sj}-\sum_{j:(j,s)\in E}x_{js}=F
\]
\[
\sum_{j:(j,t)\in E}x_{jt}-\sum_{j:(t,j)\in E}x_{tj}=F
\]
\[
\sum_{j:(i,j)\in E}x_{ij}-\sum_{j:(j,i)\in E}x_{ji}=0
\qquad \forall i\in N\setminus\{s,t\}
\]
\[
0\le x_{ij}\le u_{ij}\qquad \forall(i,j)\in E
\]
```

## F10 · shortest_path (LP, basic)

**Enunciado de ejemplo (F10_01).** La administración desea determinar un plan factible que represente explícitamente todas las decisiones relevantes. Un vehículo debe viajar desde O hasta T por una red dirigida. Los arcos permitidos y sus costos son O-A:5, O-B:11, A-C:4, A-D:14, B-C:7, B-D:12, C-T:12, D-T:6, C-D:9. No pueden utilizarse conexiones distintas de las indicadas. Se necesita escoger una ruta continua desde O a T con costo mínimo; los nodos intermedios utilizados deben tener una entrada y una salida netamente balanceadas. Se pide definir conjuntos, parámetros, variables, objetivo y restricciones, sin calcular la solución óptima.

```text
Conjuntos:
\(N\): nodos.
\(E\subseteq N\times N\): arcos dirigidos.
\(s\): origen.
\(t\): destino.

Parámetros:
\(c_{ij}\): costo del arco \((i,j)\in E\).
\(b_i\): balance, con \(b_s=1\), \(b_t=-1\) y \(b_i=0\) en los demás nodos.

Variables de decisión:
\(x_{ij}\ge0\): flujo asociado al uso del arco \((i,j)\).

Función objetivo:
\[
\min \sum_{(i,j)\in E}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{j:(i,j)\in E}x_{ij}-\sum_{j:(j,i)\in E}x_{ji}=b_i
\qquad \forall i\in N
\]
```

## F11 · multicommodity_flow (LP, hard)

**Enunciado de ejemplo (F11_01).** La gerencia solicita una formulación matemática del problema que se presenta a continuación. La red S1, S2, H, J, T1, T2 transporta dos productos X y Y. Debe enviarse exactamente 23 unidades de X desde S1 a T1 y 20 de Y desde S2 a T2. Los arcos y datos son S1-H(c=2,cap=40), S1-J(c=4,cap=37), S2-H(c=1,cap=45), S2-J(c=4,cap=24), H-J(c=4,cap=24), H-T1(c=4,cap=37), H-T2(c=7,cap=45), J-T1(c=5,cap=48), J-T2(c=1,cap=33). Los costos de un arco son iguales para ambos productos, pero su capacidad es compartida por la suma de ambos flujos. Cada producto conserva su identidad y debe cumplir conservación por separado en los nodos intermedios. Se busca costo mínimo. Se pide definir conjuntos, parámetros, variables, objetivo y restricciones, sin calcular la solución óptima.

```text
Conjuntos:
\(N\): nodos.
\(E\subseteq N\times N\): arcos dirigidos.
\(K\): productos.

Parámetros:
\(c_{ij}\): costo unitario del arco \((i,j)\).
\(u_{ij}\): capacidad compartida del arco \((i,j)\).
\(b_{kn}\): oferta neta del producto \(k\) en el nodo \(n\).

Variables de decisión:
\(x_{kij}\ge0\): flujo del producto \(k\) por el arco \((i,j)\).

Función objetivo:
\[
\min \sum_{k\in K}\sum_{(i,j)\in E}c_{ij}x_{kij}
\]

Restricciones:
\[
\sum_{j:(n,j)\in E}x_{knj}-\sum_{i:(i,n)\in E}x_{kin}=b_{kn}
\qquad \forall k\in K,\ \forall n\in N
\]
\[
\sum_{k\in K}x_{kij}\le u_{ij}
\qquad \forall(i,j)\in E
\]
```

## F12 · assignment (MILP, basic)

**Enunciado de ejemplo (F12_01).** Se requiere construir un plan operativo utilizando únicamente los datos indicados. Los trabajadores Trab1, Trab2, Trab3, Trab4 deben cubrir exactamente una vez las tareas Tar1, Tar2, Tar3, Tar4. Cada trabajador realiza como máximo una tarea y cada tarea debe asignarse a exactamente un trabajador. Los costos de asignación son Trab1: Tar1=8, Tar2=7, Tar3=4, Tar4=8; Trab2: Tar1=16, Tar2=4, Tar3=3, Tar4=20; Trab3: Tar1=12, Tar2=15, Tar3=9, Tar4=5; Trab4: Tar1=13, Tar2=15, Tar3=15, Tar4=2. Todas las combinaciones son factibles. Se busca minimizar el costo total de asignación. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(I\): trabajadores.
\(J\): tareas.

Parámetros:
\(c_{ij}\): costo de asignar el trabajador \(i\) a la tarea \(j\).

Variables de decisión:
\(x_{ij}\in\{0,1\}\): vale 1 si el trabajador \(i\) realiza la tarea \(j\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{j\in J}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{i\in I}x_{ij}=1 \qquad \forall j\in J
\]
\[
\sum_{j\in J}x_{ij}\le1 \qquad \forall i\in I
\]
```

## F13 · generalized_assignment (MILP, intermediate)

**Enunciado de ejemplo (F13_01).** La organización debe tomar una decisión de planificación para el próximo período. Las máquinas M1, M2, M3 deben ejecutar las tareas T1, T2, T3, T4, T5. Cada tarea se asigna completa a una sola máquina. Los costos son M1: T1=10, T2=10, T3=7, T4=8, T5=15; M2: T1=5, T2=16, T3=9, T4=6, T5=11; M3: T1=5, T2=12, T3=9, T4=7, T5=13 y los consumos de capacidad M1: T1=2, T2=7, T3=3, T4=7, T5=6; M2: T1=3, T2=5, T3=1, T4=7, T5=1; M3: T1=6, T2=6, T3=6, T4=8, T5=5. Las capacidades máximas son M1=8, M2=8, M3=18. Una máquina puede procesar varias tareas siempre que no exceda su capacidad. Se desea minimizar el costo total. Represente todas las condiciones mediante una formulación LP/MILP, sin obtener valores óptimos.

```text
Conjuntos:
\(I\): máquinas.
\(J\): tareas.

Parámetros:
\(c_{ij}\): costo de asignar la tarea \(j\) a la máquina \(i\).
\(a_{ij}\): capacidad consumida por esa asignación.
\(b_i\): capacidad disponible de la máquina \(i\).

Variables de decisión:
\(x_{ij}\in\{0,1\}\): vale 1 si la tarea \(j\) se asigna a la máquina \(i\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{j\in J}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{i\in I}x_{ij}=1 \qquad \forall j\in J
\]
\[
\sum_{j\in J}a_{ij}x_{ij}\le b_i \qquad \forall i\in I
\]
```

## F14 · uncapacitated_facility_location (MILP, intermediate)

**Enunciado de ejemplo (F14_01).** La administración desea determinar un plan factible que represente explícitamente todas las decisiones relevantes. Se consideran los sitios candidatos Sit1, Sit2, Sit3, Sit4, Sit5 para atender a los clientes Cli1, Cli2, Cli3, Cli4, Cli5, Cli6, Cli7, Cli8. Abrir un sitio cuesta Sit1=37, Sit2=51, Sit3=47, Sit4=43, Sit5=31 y los costos de asignación cliente-sitio son Sit1: Cli1=18, Cli2=9, Cli3=15, Cli4=8, Cli5=10, Cli6=7, Cli7=13, Cli8=14; Sit2: Cli1=5, Cli2=18, Cli3=18, Cli4=18, Cli5=16, Cli6=7, Cli7=5, Cli8=3; Sit3: Cli1=9, Cli2=14, Cli3=8, Cli4=18, Cli5=5, Cli6=3, Cli7=15, Cli8=3; Sit4: Cli1=14, Cli2=15, Cli3=16, Cli4=12, Cli5=5, Cli6=6, Cli7=7, Cli8=7; Sit5: Cli1=5, Cli2=11, Cli3=12, Cli4=7, Cli5=16, Cli6=7, Cli7=16, Cli8=6. Cada cliente debe asignarse a exactamente un sitio abierto; no hay límites de capacidad. Se desea decidir qué sitios abrir y cómo asignar clientes minimizando costos fijos y de servicio. Se pide definir conjuntos, parámetros, variables, objetivo y restricciones, sin calcular la solución óptima.

```text
Conjuntos:
\(I\): sitios candidatos.
\(J\): clientes.

Parámetros:
\(f_i\): costo fijo de abrir el sitio \(i\).
\(c_{ij}\): costo de atender al cliente \(j\) desde \(i\).

Variables de decisión:
\(y_i\in\{0,1\}\): vale 1 si se abre el sitio \(i\).
\(x_{ij}\in\{0,1\}\): vale 1 si el cliente \(j\) se asigna al sitio \(i\).

Función objetivo:
\[
\min \sum_{i\in I}f_i y_i+\sum_{i\in I}\sum_{j\in J}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{i\in I}x_{ij}=1 \qquad \forall j\in J
\]
\[
x_{ij}\le y_i \qquad \forall i\in I,\ \forall j\in J
\]
```

## F15 · capacitated_facility_location (MILP, hard)

**Enunciado de ejemplo (F15_01).** El equipo de operaciones debe definir un plan que respete simultáneamente las condiciones descritas. Hay Sit1, Sit2, Sit3, Sit4 sitios candidatos y Cli1, Cli2, Cli3, Cli4, Cli5, Cli6 clientes con demandas Cli1=12, Cli2=12, Cli3=4, Cli4=8, Cli5=7, Cli6=8. Los costos fijos de apertura son Sit1=78, Sit2=46, Sit3=42, Sit4=74, las capacidades Sit1=30, Sit2=32, Sit3=33, Sit4=29 y los costos unitarios de distribución Sit1: Cli1=9, Cli2=5, Cli3=8, Cli4=6, Cli5=10, Cli6=3; Sit2: Cli1=11, Cli2=2, Cli3=6, Cli4=10, Cli5=6, Cli6=14; Sit3: Cli1=4, Cli2=4, Cli3=5, Cli4=14, Cli5=13, Cli6=2; Sit4: Cli1=12, Cli2=13, Cli3=11, Cli4=5, Cli5=3, Cli6=10. La demanda de un cliente puede fraccionarse entre centros abiertos. Ningún centro cerrado puede despachar. Se busca minimizar costo fijo más transporte satisfaciendo exactamente todas las demandas. Entregue solamente el modelo matemático correspondiente, manteniendo la formulación en forma paramétrica.

```text
Conjuntos:
\(I\): sitios candidatos.
\(J\): clientes.

Parámetros:
\(f_i\): costo fijo de abrir \(i\).
\(c_{ij}\): costo unitario de atender \(j\) desde \(i\).
\(d_j\): demanda del cliente \(j\).
\(u_i\): capacidad del sitio \(i\).

Variables de decisión:
\(y_i\in\{0,1\}\): vale 1 si se abre \(i\).
\(x_{ij}\ge0\): cantidad enviada desde \(i\) al cliente \(j\).

Función objetivo:
\[
\min \sum_{i\in I}f_i y_i+\sum_{i\in I}\sum_{j\in J}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{i\in I}x_{ij}=d_j \qquad \forall j\in J
\]
\[
\sum_{j\in J}x_{ij}\le u_i y_i \qquad \forall i\in I
\]
```

## F16 · p_median (MILP, intermediate)

**Enunciado de ejemplo (F16_01).** La organización debe tomar una decisión de planificación para el próximo período. Deben abrirse exactamente 3 instalaciones entre Sit1, Sit2, Sit3, Sit4 para atender las zonas Zona1, Zona2, Zona3, Zona4, Zona5, Zona6. Los pesos de demanda son Zona1=5, Zona2=18, Zona3=18, Zona4=23, Zona5=16, Zona6=11 y las distancias sitio-zona son Sit1: Zona1=14, Zona2=15, Zona3=5, Zona4=10, Zona5=6, Zona6=6; Sit2: Zona1=1, Zona2=15, Zona3=14, Zona4=12, Zona5=6, Zona6=3; Sit3: Zona1=11, Zona2=1, Zona3=11, Zona4=2, Zona5=8, Zona6=8; Sit4: Zona1=7, Zona2=5, Zona3=15, Zona4=4, Zona5=1, Zona6=3. Cada zona debe asignarse a una única instalación abierta. Se desea minimizar la distancia total ponderada por demanda. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(I\): sitios candidatos.
\(J\): zonas de demanda.

Parámetros:
\(d_{ij}\): distancia del sitio \(i\) a la zona \(j\).
\(w_j\): peso o demanda de la zona \(j\).
\(p\): número de instalaciones a abrir.

Variables de decisión:
\(y_i\in\{0,1\}\): vale 1 si se abre el sitio \(i\).
\(x_{ij}\in\{0,1\}\): vale 1 si la zona \(j\) se asigna al sitio \(i\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{j\in J} w_j d_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{i\in I}y_i=p
\]
\[
\sum_{i\in I}x_{ij}=1 \qquad \forall j\in J
\]
\[
x_{ij}\le y_i \qquad \forall i\in I,\ \forall j\in J
\]
```

## F17 · p_center (MILP, hard)

**Enunciado de ejemplo (F17_01).** La organización debe tomar una decisión de planificación para el próximo período. Se deben seleccionar exactamente 3 centros entre Sit1, Sit2, Sit3, Sit4 para servir las zonas Zona1, Zona2, Zona3, Zona4, Zona5, Zona6. Las distancias son Sit1: Zona1=8, Zona2=11, Zona3=13, Zona4=8, Zona5=16, Zona6=12; Sit2: Zona1=4, Zona2=3, Zona3=6, Zona4=8, Zona5=3, Zona6=9; Sit3: Zona1=13, Zona2=13, Zona3=15, Zona4=7, Zona5=6, Zona6=17; Sit4: Zona1=6, Zona2=12, Zona3=13, Zona4=6, Zona5=11, Zona6=15. Cada zona se asigna a un solo centro abierto. El criterio es minimizar la mayor distancia experimentada por cualquier zona, no la suma de distancias. Entregue solamente el modelo matemático correspondiente, manteniendo la formulación en forma paramétrica.

```text
Conjuntos:
\(I\): sitios candidatos.
\(J\): zonas.

Parámetros:
\(d_{ij}\): distancia entre el sitio \(i\) y la zona \(j\).
\(p\): número de centros a abrir.

Variables de decisión:
\(y_i\in\{0,1\}\): vale 1 si se abre \(i\).
\(x_{ij}\in\{0,1\}\): vale 1 si \(j\) se asigna a \(i\).
\(z\ge0\): máxima distancia de servicio.

Función objetivo:
\[
\min z
\]

Restricciones:
\[
\sum_{i\in I}y_i=p
\]
\[
\sum_{i\in I}x_{ij}=1 \qquad \forall j\in J
\]
\[
x_{ij}\le y_i \qquad \forall i\in I,\ \forall j\in J
\]
\[
z\ge d_{ij}x_{ij}\qquad \forall i\in I,\ \forall j\in J
\]
```

## F18 · set_cover (MILP, intermediate)

**Enunciado de ejemplo (F18_01).** La organización debe tomar una decisión de planificación para el próximo período. Deben cubrirse todos los elementos E1, E2, E3, E4, E5, E6, E7 usando un subconjunto de alternativas S1, S2, S3, S4, S5, S6. Los costos son S1=10, S2=11, S3=5, S4=10, S5=7, S6=6. La cobertura es: S1 cubre {E4, E5, E6}; S2 cubre {E3, E5, E7}; S3 cubre {E1, E2, E5}; S4 cubre {E3, E5}; S5 cubre {E2, E3, E4, E5}; S6 cubre {E1, E4, E5, E6}. Cada elemento debe quedar cubierto por al menos una alternativa seleccionada. Se busca minimizar el costo total de las alternativas elegidas. Represente todas las condiciones mediante una formulación LP/MILP, sin obtener valores óptimos.

```text
Conjuntos:
\(U\): elementos a cubrir.
\(S\): alternativas de cobertura.

Parámetros:
\(c_s\): costo de seleccionar la alternativa \(s\).
\(a_{us}\in\{0,1\}\): vale 1 si la alternativa \(s\) cubre el elemento \(u\).

Variables de decisión:
\(y_s\in\{0,1\}\): vale 1 si se selecciona la alternativa \(s\).

Función objetivo:
\[
\min \sum_{s\in S}c_s y_s
\]

Restricciones:
\[
\sum_{s\in S}a_{us}y_s\ge1 \qquad \forall u\in U
\]
```

## F19 · maximum_coverage (MILP, intermediate)

**Enunciado de ejemplo (F19_01).** Se requiere construir un plan operativo utilizando únicamente los datos indicados. Se pueden seleccionar como máximo 3 puntos de servicio entre P1, P2, P3, P4, P5, P6 para cubrir las zonas Z1, Z2, Z3, Z4, Z5, Z6, Z7, Z8. Los pesos de importancia de las zonas son Z1=7, Z2=2, Z3=6, Z4=8, Z5=8, Z6=12, Z7=3, Z8=5 y las coberturas son: P1 cubre {Z1, Z5, Z8}; P2 cubre {Z2, Z3, Z6}; P3 cubre {Z1, Z2}; P4 cubre {Z3, Z4, Z5, Z8}; P5 cubre {Z5, Z7, Z8}; P6 cubre {Z1, Z7}. Una zona aporta su peso una sola vez aunque quede cubierta por más de un punto. Se desea maximizar el peso total cubierto. Represente todas las condiciones mediante una formulación LP/MILP, sin obtener valores óptimos.

```text
Conjuntos:
\(U\): zonas.
\(S\): puntos candidatos.

Parámetros:
\(w_u\): peso de la zona \(u\).
\(a_{us}\in\{0,1\}\): vale 1 si el punto \(s\) cubre la zona \(u\).
\(p\): máximo número de puntos a seleccionar.

Variables de decisión:
\(y_s\in\{0,1\}\): vale 1 si se selecciona el punto \(s\).
\(z_u\in\{0,1\}\): vale 1 si la zona \(u\) queda cubierta.

Función objetivo:
\[
\max \sum_{u\in U}w_u z_u
\]

Restricciones:
\[
z_u\le \sum_{s\in S}a_{us}y_s \qquad \forall u\in U
\]
\[
\sum_{s\in S}y_s\le p
\]
```

## F20 · set_packing (MILP, intermediate)

**Enunciado de ejemplo (F20_01).** Para apoyar la planificación, se necesita formular el siguiente problema de optimización. Existen las oportunidades Op1, Op2, Op3, Op4, Op5, Op6, Op7, con beneficios Op1=8, Op2=15, Op3=12, Op4=15, Op5=5, Op6=13, Op7=15. Cada oportunidad utiliza recursos indivisibles de R1, R2, R3, R4, R5, R6, R7: Op1 usa {R1, R3, R5}; Op2 usa {R5, R6}; Op3 usa {R3}; Op4 usa {R1, R2}; Op5 usa {R6}; Op6 usa {R5}; Op7 usa {R3, R5}. Un mismo recurso no puede ser utilizado por dos oportunidades seleccionadas. Se desea maximizar el beneficio total de un conjunto compatible. Represente todas las condiciones mediante una formulación LP/MILP, sin obtener valores óptimos.

```text
Conjuntos:
\(U\): recursos incompatibles.
\(S\): oportunidades.

Parámetros:
\(v_s\): beneficio de seleccionar \(s\).
\(a_{us}\in\{0,1\}\): vale 1 si la oportunidad \(s\) utiliza el recurso \(u\).

Variables de decisión:
\(y_s\in\{0,1\}\): vale 1 si se selecciona la oportunidad \(s\).

Función objetivo:
\[
\max \sum_{s\in S}v_s y_s
\]

Restricciones:
\[
\sum_{s\in S}a_{us}y_s\le1 \qquad \forall u\in U
\]
```

## F21 · set_partitioning (MILP, intermediate)

**Enunciado de ejemplo (F21_01).** Se desea modelar de manera general la siguiente decisión de asignación y uso de recursos. Las tareas T1, T2, T3, T4, T5, T6 deben cubrirse exactamente una vez mediante rutas prediseñadas R1, R2, R3, R4, R5, R6, R7, R8. Los costos son R1=18, R2=13, R3=17, R4=20, R5=15, R6=16, R7=10, R8=9 y la composición de cada ruta es: R1 cubre {T2, T3, T4}; R2 cubre {T2}; R3 cubre {T4}; R4 cubre {T3}; R5 cubre {T5}; R6 cubre {T6}; R7 cubre {T1}; R8 cubre {T1, T3}. No se permite duplicar ni dejar tareas sin cubrir. Se desea minimizar el costo total de rutas seleccionadas. Formule el modelo matemático sin resolver numéricamente la instancia.

```text
Conjuntos:
\(U\): tareas.
\(S\): rutas o patrones disponibles.

Parámetros:
\(c_s\): costo de la ruta \(s\).
\(a_{us}\in\{0,1\}\): vale 1 si la ruta \(s\) cubre la tarea \(u\).

Variables de decisión:
\(y_s\in\{0,1\}\): vale 1 si se selecciona la ruta \(s\).

Función objetivo:
\[
\min \sum_{s\in S}c_s y_s
\]

Restricciones:
\[
\sum_{s\in S}a_{us}y_s=1 \qquad \forall u\in U
\]
```

## F22 · binary_knapsack (MILP, basic)

**Enunciado de ejemplo (F22_01).** La organización debe tomar una decisión de planificación para el próximo período. Se consideran los elementos Item1, Item2, Item3, Item4, Item5, Item6, Item7 con valores Item1=17, Item2=24, Item3=34, Item4=45, Item5=38, Item6=37, Item7=24 y pesos Item1=2, Item2=8, Item3=10, Item4=8, Item5=11, Item6=11, Item7=9. La capacidad disponible es 29. Cada elemento puede seleccionarse a lo sumo una vez y no puede fraccionarse. Se busca maximizar el valor total sin superar la capacidad. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(I\): elementos.

Parámetros:
\(v_i\): valor del elemento \(i\).
\(w_i\): peso del elemento \(i\).
\(B\): capacidad disponible.

Variables de decisión:
\(x_i\in\{0,1\}\): vale 1 si se selecciona el elemento \(i\).

Función objetivo:
\[
\max \sum_{i\in I}v_i x_i
\]

Restricciones:
\[
\sum_{i\in I}w_i x_i\le B
\]
```

## F23 · multiple_knapsack (MILP, intermediate)

**Enunciado de ejemplo (F23_01).** La organización debe tomar una decisión de planificación para el próximo período. Los elementos Item1, Item2, Item3, Item4, Item5, Item6, Item7 tienen valores Item1=28, Item2=17, Item3=27, Item4=11, Item5=34, Item6=28, Item7=20 y pesos Item1=7, Item2=6, Item3=3, Item4=5, Item5=10, Item6=7, Item7=5. Se dispone de los contenedores Moch1, Moch2, Moch3 con capacidades Moch1=15, Moch2=19, Moch3=14. Cada elemento puede colocarse como máximo en un contenedor y no puede fraccionarse. Se desea maximizar el valor total cargado. Represente todas las condiciones mediante una formulación LP/MILP, sin obtener valores óptimos.

```text
Conjuntos:
\(I\): elementos.
\(K\): contenedores.

Parámetros:
\(v_i\): valor del elemento \(i\).
\(w_i\): peso del elemento \(i\).
\(B_k\): capacidad del contenedor \(k\).

Variables de decisión:
\(x_{ik}\in\{0,1\}\): vale 1 si el elemento \(i\) se asigna al contenedor \(k\).

Función objetivo:
\[
\max \sum_{i\in I}\sum_{k\in K}v_i x_{ik}
\]

Restricciones:
\[
\sum_{k\in K}x_{ik}\le1 \qquad \forall i\in I
\]
\[
\sum_{i\in I}w_i x_{ik}\le B_k \qquad \forall k\in K
\]
```

## F24 · capital_budgeting (MILP, intermediate)

**Enunciado de ejemplo (F24_01).** Para apoyar la planificación, se necesita formular el siguiente problema de optimización. Se evalúan los proyectos Proy1, Proy2, Proy3, Proy4, Proy5, Proy6, Proy7 con valores presentes Proy1=76, Proy2=34, Proy3=59, Proy4=41, Proy5=44, Proy6=85, Proy7=88. Los desembolsos requeridos por año son Año1: Proy1=15, Proy2=15, Proy3=17, Proy4=18, Proy5=19, Proy6=10, Proy7=11; Año2: Proy1=6, Proy2=17, Proy3=8, Proy4=17, Proy5=8, Proy6=7, Proy7=4; Año3: Proy1=11, Proy2=5, Proy3=15, Proy4=19, Proy5=7, Proy6=6, Proy7=6 y los presupuestos disponibles son Año1=35, Año2=22, Año3=23. Cada proyecto se acepta completo o se rechaza; no se permiten fracciones. Se busca maximizar el valor total respetando el presupuesto de cada año. Formule el modelo matemático sin resolver numéricamente la instancia.

```text
Conjuntos:
\(I\): proyectos.
\(T\): períodos presupuestarios.

Parámetros:
\(v_i\): valor o beneficio del proyecto \(i\).
\(a_{ti}\): desembolso requerido por el proyecto \(i\) en el período \(t\).
\(B_t\): presupuesto disponible en el período \(t\).

Variables de decisión:
\(x_i\in\{0,1\}\): vale 1 si se selecciona el proyecto \(i\).

Función objetivo:
\[
\max \sum_{i\in I}v_i x_i
\]

Restricciones:
\[
\sum_{i\in I}a_{ti}x_i\le B_t \qquad \forall t\in T
\]
```

## F25 · project_selection_precedence (MILP, intermediate)

**Enunciado de ejemplo (F25_01).** Para apoyar la planificación, se necesita formular el siguiente problema de optimización. Los proyectos P1, P2, P3, P4, P5, P6, P7 entregan beneficios P1=41, P2=25, P3=57, P4=48, P5=22, P6=28, P7=50 y requieren inversiones P1=21, P2=5, P3=22, P4=7, P5=25, P6=12, P7=17; el presupuesto total es 54. Además existen dependencias: P3 solo puede elegirse si también se elige P1, P5 solo puede elegirse si también se elige P2, P7 solo puede elegirse si también se elige P4. Cada proyecto es indivisible. Se busca maximizar beneficio total respetando presupuesto y precedencias. Represente todas las condiciones mediante una formulación LP/MILP, sin obtener valores óptimos.

```text
Conjuntos:
\(I\): proyectos.
\(P\subseteq I\times I\): pares \((i,j)\) donde seleccionar \(i\) requiere seleccionar \(j\).

Parámetros:
\(v_i\): beneficio del proyecto \(i\).
\(c_i\): inversión requerida por \(i\).
\(B\): presupuesto disponible.

Variables de decisión:
\(x_i\in\{0,1\}\): vale 1 si se selecciona el proyecto \(i\).

Función objetivo:
\[
\max \sum_{i\in I}v_i x_i
\]

Restricciones:
\[
\sum_{i\in I}c_i x_i\le B
\]
\[
x_i\le x_j \qquad \forall(i,j)\in P
\]
```

## F26 · project_selection_conflicts (MILP, intermediate)

**Enunciado de ejemplo (F26_01).** Se desea modelar de manera general la siguiente decisión de asignación y uso de recursos. Los proyectos P1, P2, P3, P4, P5, P6, P7, P8 tienen beneficios P1=33, P2=46, P3=36, P4=35, P5=53, P6=49, P7=21, P8=46 e inversiones P1=4, P2=9, P3=6, P4=8, P5=19, P6=9, P7=17, P8=11; el presupuesto es 41. Por incompatibilidades, no pueden seleccionarse simultáneamente los pares (P1,P2), (P3,P4), (P6,P7). Cada proyecto es binario y se busca maximizar el beneficio total. Se pide definir conjuntos, parámetros, variables, objetivo y restricciones, sin calcular la solución óptima.

```text
Conjuntos:
\(I\): proyectos.
\(C\subseteq I\times I\): pares de proyectos incompatibles.

Parámetros:
\(v_i\): beneficio del proyecto \(i\).
\(c_i\): costo del proyecto \(i\).
\(B\): presupuesto.

Variables de decisión:
\(x_i\in\{0,1\}\): vale 1 si se selecciona el proyecto \(i\).

Función objetivo:
\[
\max \sum_{i\in I}v_i x_i
\]

Restricciones:
\[
\sum_{i\in I}c_i x_i\le B
\]
\[
x_i+x_j\le1 \qquad \forall(i,j)\in C
\]
```

## F27 · advertising_media (MILP, intermediate)

**Enunciado de ejemplo (F27_01).** Se desea modelar de manera general la siguiente decisión de asignación y uso de recursos. Una campaña puede contratar inserciones enteras en radio, digital, pantallas, prensa. Los costos por inserción son radio=12, digital=7, pantallas=8, prensa=7. Los contactos acumulados por grupo son jóvenes: radio=5, digital=3, pantallas=6, prensa=4; adultos: radio=6, digital=6, pantallas=7, prensa=9; mayores: radio=3, digital=5, pantallas=3, prensa=10. Los mínimos de contacto son jóvenes=37, adultos=55, mayores=38, el presupuesto máximo es 118 y los máximos de inserciones por medio son radio=9, digital=11, pantallas=15, prensa=8. Se desea minimizar el gasto total cumpliendo todos los mínimos de audiencia y las disponibilidades comerciales. Formule el modelo matemático sin resolver numéricamente la instancia.

```text
Conjuntos:
\(M\): medios.
\(G\): grupos de audiencia.

Parámetros:
\(c_m\): costo por inserción en el medio \(m\).
\(a_{gm}\): contactos del grupo \(g\) generados por una inserción en \(m\).
\(b_g\): contactos mínimos requeridos del grupo \(g\).
\(u_m\): máximo de inserciones disponibles del medio \(m\).
\(B\): presupuesto máximo.

Variables de decisión:
\(x_m\in\mathbb Z_{\ge0}\): número de inserciones contratadas en el medio \(m\).

Función objetivo:
\[
\min \sum_{m\in M}c_m x_m
\]

Restricciones:
\[
\sum_{m\in M}a_{gm}x_m\ge b_g \qquad \forall g\in G
\]
\[
\sum_{m\in M}c_mx_m\le B
\]
\[
x_m\le u_m \qquad \forall m\in M
\]
```

## F28 · cyclic_workforce_staffing (MILP, intermediate)

**Enunciado de ejemplo (F28_01).** Se desea modelar de manera general la siguiente decisión de asignación y uso de recursos. Una operación funciona los siete días. Un trabajador que comienza su ciclo un día trabaja cinco días consecutivos y descansa los dos siguientes; el patrón cruza el límite de domingo a lunes. Los mínimos diarios son Lu=21, Ma=17, Mi=24, Ju=16, Vi=16, Sa=28, Do=16 y el costo semanal de contratar a alguien que inicia cada día es Lu=547, Ma=481, Mi=556, Ju=560, Vi=642, Sa=555, Do=644. Se debe decidir cuántos trabajadores enteros comienzan en cada día para cumplir la dotación mínima con costo semanal mínimo. Entregue solamente el modelo matemático correspondiente, manteniendo la formulación en forma paramétrica.

```text
Conjuntos:
\(D\): días de la semana.
\(K\): patrones de inicio.

Parámetros:
\(r_d\): dotación mínima requerida el día \(d\).
\(c_k\): costo de un trabajador con patrón \(k\).
\(a_{dk}\in\{0,1\}\): vale 1 si el patrón \(k\) trabaja el día \(d\).

Variables de decisión:
\(x_k\in\mathbb Z_{\ge0}\): número de trabajadores asignados al patrón \(k\).

Función objetivo:
\[
\min \sum_{k\in K}c_kx_k
\]

Restricciones:
\[
\sum_{k\in K}a_{dk}x_k\ge r_d \qquad \forall d\in D
\]
```

## F29 · shift_scheduling (MILP, intermediate)

**Enunciado de ejemplo (F29_01).** La organización debe tomar una decisión de planificación para el próximo período. La jornada se divide en Franja1, Franja2, Franja3, Franja4, Franja5, Franja6, Franja7, Franja8 con requerimientos mínimos Franja1=5, Franja2=8, Franja3=4, Franja4=9, Franja5=10, Franja6=4, Franja7=11, Franja8=6. Puede contratarse personal en los turnos Turno1, Turno2, Turno3, Turno4, Turno5, Turno6 con costos Turno1=108, Turno2=72, Turno3=93, Turno4=97, Turno5=102, Turno6=78. La cobertura de cada turno es: Turno1 cubre ['Franja1', 'Franja2', 'Franja3']; Turno2 cubre ['Franja2', 'Franja3', 'Franja4', 'Franja5']; Turno3 cubre ['Franja3', 'Franja4', 'Franja5']; Turno4 cubre ['Franja4', 'Franja5', 'Franja6', 'Franja7']; Turno5 cubre ['Franja5', 'Franja6', 'Franja7']; Turno6 cubre ['Franja1', 'Franja6', 'Franja7', 'Franja8']. Cada trabajador queda asignado a un turno completo y las cantidades son enteras. Se desea cubrir todas las franjas al menor costo. Represente todas las condiciones mediante una formulación LP/MILP, sin obtener valores óptimos.

```text
Conjuntos:
\(T\): franjas de tiempo.
\(S\): turnos disponibles.

Parámetros:
\(r_t\): personal mínimo requerido en la franja \(t\).
\(c_s\): costo de un trabajador en el turno \(s\).
\(a_{ts}\in\{0,1\}\): vale 1 si el turno \(s\) cubre la franja \(t\).

Variables de decisión:
\(x_s\in\mathbb Z_{\ge0}\): número de trabajadores asignados al turno \(s\).

Función objetivo:
\[
\min \sum_{s\in S}c_sx_s
\]

Restricciones:
\[
\sum_{s\in S}a_{ts}x_s\ge r_t \qquad \forall t\in T
\]
```

## F30 · multi_period_production_inventory (LP, intermediate)

**Enunciado de ejemplo (F30_01).** El equipo de operaciones debe definir un plan que respete simultáneamente las condiciones descritas. Se planifica la producción de Prod1, Prod2, Prod3 durante Mes1, Mes2, Mes3, Mes4. Los costos de producción son Prod1: Mes1=11, Mes2=7, Mes3=5, Mes4=7; Prod2: Mes1=6, Mes2=11, Mes3=4, Mes4=7; Prod3: Mes1=5, Mes2=10, Mes3=5, Mes4=8, los costos de inventario Prod1: Mes1=4, Mes2=4, Mes3=2, Mes4=1; Prod2: Mes1=3, Mes2=2, Mes3=2, Mes4=1; Prod3: Mes1=4, Mes2=4, Mes3=2, Mes4=4 y las demandas Prod1: Mes1=20, Mes2=29, Mes3=13, Mes4=18; Prod2: Mes1=12, Mes2=30, Mes3=12, Mes4=30; Prod3: Mes1=29, Mes2=26, Mes3=12, Mes4=20. Cada unidad del producto consume horas Prod1=3, Prod2=2, Prod3=4 y las horas disponibles por mes son Mes1=227, Mes2=271, Mes3=123, Mes4=213. Se permite inventario final no negativo, sin atrasos. Se desea satisfacer cada demanda al menor costo de producción e inventario. El inventario inicial de cada producto es cero. Se pide definir conjuntos, parámetros, variables, objetivo y restricciones, sin calcular la solución óptima.

```text
Conjuntos:
\(P\): productos.
\(T\): períodos.

Parámetros:
\(c_{pt}\): costo unitario de producción del producto \(p\) en \(t\).
\(h_{pt}\): costo unitario de inventario del producto \(p\) en \(t\).
\(d_{pt}\): demanda del producto \(p\) en \(t\).
\(a_p\): capacidad consumida por unidad del producto \(p\).
\(C_t\): capacidad disponible en el período \(t\).
\(I_{p0}\): inventario inicial del producto \(p\).

Variables de decisión:
\(x_{pt}\ge0\): producción del producto \(p\) en \(t\).
\(I_{pt}\ge0\): inventario final del producto \(p\) en \(t\).

Función objetivo:
\[
\min \sum_{p\in P}\sum_{t\in T}\left(c_{pt}x_{pt}+h_{pt}I_{pt}\right)
\]

Restricciones:
\[
I_{p,t-1}+x_{pt}=d_{pt}+I_{pt}
\qquad \forall p\in P,\ \forall t\in T
\]
\[
\sum_{p\in P}a_px_{pt}\le C_t \qquad \forall t\in T
\]
```

## F31 · capacitated_lot_sizing (MILP, hard)

**Enunciado de ejemplo (F31_01).** El equipo de operaciones debe definir un plan que respete simultáneamente las condiciones descritas. Un producto debe planificarse durante Mes1, Mes2, Mes3, Mes4, Mes5, Mes6 con demandas Mes1=23, Mes2=25, Mes3=21, Mes4=21, Mes5=19, Mes6=21. Los costos unitarios de producción son Mes1=9, Mes2=6, Mes3=8, Mes4=8, Mes5=7, Mes6=9, mantener inventario cuesta Mes1=2, Mes2=2, Mes3=1, Mes4=3, Mes5=1, Mes6=1, y activar producción en un período genera costos fijos Mes1=25, Mes2=28, Mes3=13, Mes4=32, Mes5=35, Mes6=14. Las capacidades de producción son Mes1=48, Mes2=44, Mes3=35, Mes4=29, Mes5=30, Mes6=33. No se permiten atrasos y producir en un período solo es posible si se activa dicho período. Se busca minimizar costos variables, inventario y preparación. El inventario inicial es cero. Entregue solamente el modelo matemático correspondiente, manteniendo la formulación en forma paramétrica.

```text
Conjuntos:
\(T\): períodos.

Parámetros:
\(d_t\): demanda en \(t\).
\(c_t\): costo unitario de producción.
\(h_t\): costo unitario de inventario.
\(f_t\): costo fijo de preparación.
\(u_t\): capacidad de producción.
\(I_0\): inventario inicial.

Variables de decisión:
\(x_t\ge0\): producción en \(t\).
\(I_t\ge0\): inventario final en \(t\).
\(y_t\in\{0,1\}\): vale 1 si se activa producción en \(t\).

Función objetivo:
\[
\min \sum_{t\in T}\left(c_tx_t+h_tI_t+f_ty_t\right)
\]

Restricciones:
\[
I_{t-1}+x_t=d_t+I_t \qquad \forall t\in T
\]
\[
x_t\le u_ty_t \qquad \forall t\in T
\]
```

## F32 · inventory_with_backorders (LP, intermediate)

**Enunciado de ejemplo (F32_01).** La organización debe tomar una decisión de planificación para el próximo período. Durante Sem1, Sem2, Sem3, Sem4, Sem5, Sem6 se enfrenta demanda Sem1=16, Sem2=30, Sem3=25, Sem4=24, Sem5=27, Sem6=19. Los costos de producción son Sem1=9, Sem2=7, Sem3=9, Sem4=4, Sem5=4, Sem6=6, de inventario Sem1=3, Sem2=3, Sem3=1, Sem4=2, Sem5=2, Sem6=2 y de atraso Sem1=8, Sem2=10, Sem3=10, Sem4=5, Sem5=7, Sem6=9; las capacidades de producción son Sem1=47, Sem2=46, Sem3=36, Sem4=38, Sem5=42, Sem6=36. Se permite trasladar inventario o demanda pendiente entre períodos. Se desea minimizar el costo total de producción, almacenamiento y atraso, cerrando el horizonte sin demanda pendiente. El inventario inicial y la demanda pendiente inicial son cero. Entregue solamente el modelo matemático correspondiente, manteniendo la formulación en forma paramétrica.

```text
Conjuntos:
\(T\): períodos.

Parámetros:
\(d_t\): demanda.
\(c_t\): costo unitario de producción.
\(h_t\): costo unitario de inventario.
\(p_t\): penalización unitaria por atraso.
\(u_t\): capacidad de producción.
\(I_0\): inventario inicial.
\(B_0\): atraso inicial.

Variables de decisión:
\(x_t\ge0\): producción en \(t\).
\(I_t\ge0\): inventario final en \(t\).
\(B_t\ge0\): demanda pendiente al final de \(t\).

Función objetivo:
\[
\min \sum_{t\in T}(c_tx_t+h_tI_t+p_tB_t)
\]

Restricciones:
\[
I_{t-1}-B_{t-1}+x_t=d_t+I_t-B_t \qquad \forall t\in T
\]
\[
0\le x_t\le u_t \qquad \forall t\in T
\]
\[
B_{|T|}=0
\]
```

## F33 · fixed_charge_transportation (MILP, hard)

**Enunciado de ejemplo (F33_01).** Para apoyar la planificación, se necesita formular el siguiente problema de optimización. Los orígenes O1, O2, O3 tienen capacidades O1=40, O2=35, O3=44 y deben atender las demandas D1=23, D2=13, D3=16, D4=12. Los costos variables por unidad son O1: D1=2, D2=3, D3=4, D4=7; O2: D1=7, D2=6, D3=2, D4=6; O3: D1=3, D2=3, D3=9, D4=7 y usar una ruta genera además un costo fijo O1: D1=13, D2=12, D3=19, D4=15; O2: D1=22, D2=10, D3=15, D4=11; O3: D1=25, D2=10, D3=8, D4=13. Una ruta puede transportar cualquier cantidad hasta lo permitido por oferta y demanda, pero si lleva flujo debe pagarse su costo fijo. Se desea minimizar costos variables y de activación. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(I\): orígenes.
\(J\): destinos.

Parámetros:
\(s_i\): oferta máxima del origen \(i\).
\(d_j\): demanda del destino \(j\).
\(c_{ij}\): costo variable unitario.
\(f_{ij}\): costo fijo de activar la ruta \((i,j)\).
\(M_{ij}=\min\{s_i,d_j\}\): cota válida y ajustada del flujo en la ruta \((i,j)\).

Variables de decisión:
\(x_{ij}\ge0\): flujo por la ruta \((i,j)\).
\(y_{ij}\in\{0,1\}\): vale 1 si se activa la ruta \((i,j)\).

Función objetivo:
\[
\min \sum_{i\in I}\sum_{j\in J}(c_{ij}x_{ij}+f_{ij}y_{ij})
\]

Restricciones:
\[
\sum_{j\in J}x_{ij}\le s_i \qquad \forall i\in I
\]
\[
\sum_{i\in I}x_{ij}=d_j \qquad \forall j\in J
\]
\[
x_{ij}\le M_{ij}y_{ij}\qquad \forall i\in I,\ \forall j\in J
\]
```

## F34 · supplier_selection (MILP, intermediate)

**Enunciado de ejemplo (F34_01).** Se desea modelar de manera general la siguiente decisión de asignación y uso de recursos. Deben comprarse exactamente 50 unidades a los proveedores Prov1, Prov2, Prov3, Prov4, Prov5, Prov6. Los costos unitarios son Prov1=8, Prov2=9, Prov3=5, Prov4=12, Prov5=12, Prov6=4, los costos fijos por utilizar un proveedor Prov1=19, Prov2=32, Prov3=18, Prov4=25, Prov5=45, Prov6=43 y sus capacidades máximas Prov1=21, Prov2=23, Prov3=40, Prov4=28, Prov5=33, Prov6=26. Puede comprarse una cantidad continua a un proveedor, pero cualquier compra positiva obliga a activar ese proveedor y pagar su costo fijo. Se busca minimizar el costo total de abastecimiento. Entregue solamente el modelo matemático correspondiente, manteniendo la formulación en forma paramétrica.

```text
Conjuntos:
\(I\): proveedores.

Parámetros:
\(c_i\): costo unitario del proveedor \(i\).
\(f_i\): costo fijo de utilizar el proveedor \(i\).
\(u_i\): capacidad máxima del proveedor \(i\).
\(D\): demanda total.

Variables de decisión:
\(x_i\ge0\): cantidad comprada al proveedor \(i\).
\(y_i\in\{0,1\}\): vale 1 si se utiliza el proveedor \(i\).

Función objetivo:
\[
\min \sum_{i\in I}(c_ix_i+f_iy_i)
\]

Restricciones:
\[
\sum_{i\in I}x_i=D
\]
\[
x_i\le u_i y_i \qquad \forall i\in I
\]
```

## F35 · machine_activation_assignment (MILP, hard)

**Enunciado de ejemplo (F35_01).** Se desea modelar de manera general la siguiente decisión de asignación y uso de recursos. Los pedidos Ped1, Ped2, Ped3, Ped4, Ped5, Ped6 deben asignarse exactamente una vez a las máquinas Maq1, Maq2, Maq3, Maq4. Activar cada máquina cuesta Maq1=59, Maq2=21, Maq3=26, Maq4=36; los costos de ejecutar pedidos son Maq1: Ped1=13, Ped2=3, Ped3=13, Ped4=14, Ped5=3, Ped6=14; Maq2: Ped1=10, Ped2=6, Ped3=4, Ped4=3, Ped5=7, Ped6=14; Maq3: Ped1=13, Ped2=13, Ped3=8, Ped4=7, Ped5=4, Ped6=14; Maq4: Ped1=12, Ped2=10, Ped3=13, Ped4=14, Ped5=13, Ped6=3 y los tiempos consumidos Maq1: Ped1=1, Ped2=2, Ped3=2, Ped4=2, Ped5=1, Ped6=4; Maq2: Ped1=3, Ped2=1, Ped3=1, Ped4=4, Ped5=5, Ped6=4; Maq3: Ped1=1, Ped2=1, Ped3=1, Ped4=5, Ped5=1, Ped6=1; Maq4: Ped1=4, Ped2=5, Ped3=1, Ped4=5, Ped5=1, Ped6=4. Las horas disponibles por máquina son Maq1=8, Maq2=9, Maq3=10, Maq4=7. Una máquina cerrada no puede recibir pedidos. Se busca minimizar costos de preparación y ejecución. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(I\): máquinas.
\(J\): pedidos.

Parámetros:
\(f_i\): costo fijo de activar la máquina \(i\).
\(c_{ij}\): costo de ejecutar el pedido \(j\) en la máquina \(i\).
\(a_{ij}\): capacidad consumida por esa asignación.
\(u_i\): capacidad disponible de la máquina \(i\).

Variables de decisión:
\(y_i\in\{0,1\}\): vale 1 si se activa la máquina \(i\).
\(x_{ij}\in\{0,1\}\): vale 1 si el pedido \(j\) se asigna a \(i\).

Función objetivo:
\[
\min \sum_{i\in I}f_i y_i+\sum_{i\in I}\sum_{j\in J}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{i\in I}x_{ij}=1 \qquad \forall j\in J
\]
\[
\sum_{j\in J}a_{ij}x_{ij}\le u_i y_i \qquad \forall i\in I
\]
```

## F36 · cutting_stock_patterns (MILP, intermediate)

**Enunciado de ejemplo (F36_01).** Se desea modelar de manera general la siguiente decisión de asignación y uso de recursos. Una planta dispone de patrones de corte prediseñados Pat1, Pat2, Pat3, Pat4, Pat5, Pat6, Pat7 para producir piezas Tipo1, Tipo2, Tipo3, Tipo4, Tipo5. Las demandas mínimas son Tipo1=12, Tipo2=27, Tipo3=18, Tipo4=26, Tipo5=31. El número de piezas de cada tipo generado por cada patrón es Tipo1: Pat1=4, Pat2=0, Pat3=0, Pat4=1, Pat5=0, Pat6=1, Pat7=0; Tipo2: Pat1=0, Pat2=2, Pat3=0, Pat4=0, Pat5=0, Pat6=1, Pat7=1; Tipo3: Pat1=0, Pat2=0, Pat3=1, Pat4=0, Pat5=0, Pat6=2, Pat7=0; Tipo4: Pat1=0, Pat2=0, Pat3=1, Pat4=1, Pat5=1, Pat6=1, Pat7=2; Tipo5: Pat1=0, Pat2=0, Pat3=0, Pat4=0, Pat5=1, Pat6=2, Pat7=3. Cada ejecución de un patrón consume una lámina completa y puede repetirse un número entero de veces. Se desea minimizar el número total de láminas utilizadas cumpliendo la demanda de cada tipo de pieza. Represente todas las condiciones mediante una formulación LP/MILP, sin obtener valores óptimos.

```text
Conjuntos:
\(I\): tipos de piezas.
\(P\): patrones de corte disponibles.

Parámetros:
\(d_i\): demanda mínima de la pieza \(i\).
\(a_{ip}\): número de piezas \(i\) producidas por una ejecución del patrón \(p\).

Variables de decisión:
\(x_p\in\mathbb Z_{\ge0}\): número de veces que se usa el patrón \(p\).

Función objetivo:
\[
\min \sum_{p\in P}x_p
\]

Restricciones:
\[
\sum_{p\in P}a_{ip}x_p\ge d_i \qquad \forall i\in I
\]
```

## F37 · bin_packing (MILP, intermediate)

**Enunciado de ejemplo (F37_01).** Para apoyar la planificación, se necesita formular el siguiente problema de optimización. Los objetos Obj1, Obj2, Obj3, Obj4, Obj5, Obj6, Obj7, Obj8 tienen tamaños Obj1=7, Obj2=4, Obj3=6, Obj4=7, Obj5=3, Obj6=7, Obj7=8, Obj8=6 y deben colocarse en contenedores idénticos de capacidad 11. Hay suficientes contenedores potenciales Bin1, Bin2, Bin3, Bin4, Bin5, Bin6, Bin7, Bin8. Cada objeto debe quedar en exactamente un contenedor y no puede dividirse. Se desea minimizar el número de contenedores utilizados. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(I\): objetos.
\(B\): contenedores potenciales.

Parámetros:
\(w_i\): tamaño del objeto \(i\).
\(Q\): capacidad de cada contenedor.

Variables de decisión:
\(x_{ib}\in\{0,1\}\): vale 1 si el objeto \(i\) se asigna al contenedor \(b\).
\(y_b\in\{0,1\}\): vale 1 si se utiliza el contenedor \(b\).

Función objetivo:
\[
\min \sum_{b\in B}y_b
\]

Restricciones:
\[
\sum_{b\in B}x_{ib}=1 \qquad \forall i\in I
\]
\[
\sum_{i\in I}w_i x_{ib}\le Qy_b \qquad \forall b\in B
\]
```

## F38 · graph_coloring (MILP, hard)

**Enunciado de ejemplo (F38_01).** El equipo de operaciones debe definir un plan que respete simultáneamente las condiciones descritas. Se debe colorear un grafo con vértices V1, V2, V3, V4, V5, V6, V7. Las aristas son V1-V4, V2-V3, V2-V6, V3-V7, V4-V5, V5-V6. Se dispone de colores potenciales C1, C2, C3, C4, C5, C6, C7. Dos vértices unidos por una arista no pueden compartir color y cada vértice recibe exactamente uno. Se desea minimizar la cantidad de colores utilizados. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(V\): vértices.
\(E\): aristas.
\(K\): colores potenciales.

Parámetros:
No se requieren parámetros numéricos adicionales; la estructura del grafo está dada por \(E\).

Variables de decisión:
\(x_{vk}\in\{0,1\}\): vale 1 si el vértice \(v\) usa el color \(k\).
\(y_k\in\{0,1\}\): vale 1 si se utiliza el color \(k\).

Función objetivo:
\[
\min \sum_{k\in K}y_k
\]

Restricciones:
\[
\sum_{k\in K}x_{vk}=1 \qquad \forall v\in V
\]
\[
x_{uk}+x_{vk}\le1 \qquad \forall(u,v)\in E,\ \forall k\in K
\]
\[
x_{vk}\le y_k \qquad \forall v\in V,\ \forall k\in K
\]
```

## F39 · maximum_weight_independent_set (MILP, intermediate)

**Enunciado de ejemplo (F39_01).** Para apoyar la planificación, se necesita formular el siguiente problema de optimización. En un grafo con vértices V1, V2, V3, V4, V5, V6, V7, V8 y pesos V1=7, V2=11, V3=10, V4=3, V5=15, V6=10, V7=13, V8=4, las aristas de incompatibilidad son V1-V2, V1-V4, V2-V4, V3-V4, V5-V8. No pueden elegirse simultáneamente dos vértices adyacentes. Se desea seleccionar un conjunto compatible de peso total máximo. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(V\): vértices.
\(E\): aristas de incompatibilidad.

Parámetros:
\(w_v\): peso del vértice \(v\).

Variables de decisión:
\(x_v\in\{0,1\}\): vale 1 si se selecciona el vértice \(v\).

Función objetivo:
\[
\max \sum_{v\in V}w_vx_v
\]

Restricciones:
\[
x_u+x_v\le1 \qquad \forall(u,v)\in E
\]
```

## F40 · minimum_weight_vertex_cover (MILP, intermediate)

**Enunciado de ejemplo (F40_01).** La organización debe tomar una decisión de planificación para el próximo período. El grafo tiene vértices V1, V2, V3, V4, V5, V6, V7, V8 con costos V1=10, V2=10, V3=3, V4=10, V5=11, V6=7, V7=11, V8=6 y aristas V1-V3, V1-V4, V1-V6, V2-V6, V2-V7. Debe seleccionarse un conjunto de vértices tal que cada arista tenga al menos uno de sus extremos seleccionado. Se busca minimizar el costo total de los vértices escogidos. Se pide definir conjuntos, parámetros, variables, objetivo y restricciones, sin calcular la solución óptima.

```text
Conjuntos:
\(V\): vértices.
\(E\): aristas.

Parámetros:
\(w_v\): costo de seleccionar el vértice \(v\).

Variables de decisión:
\(x_v\in\{0,1\}\): vale 1 si se selecciona \(v\).

Función objetivo:
\[
\min \sum_{v\in V}w_vx_v
\]

Restricciones:
\[
x_u+x_v\ge1 \qquad \forall(u,v)\in E
\]
```

## F41 · minimum_spanning_tree_flow (MILP, hard)

**Enunciado de ejemplo (F41_01).** Se desea modelar de manera general la siguiente decisión de asignación y uso de recursos. Debe construirse una red que conecte todos los nodos A, B, C, D, E, F. Los enlaces posibles y sus costos son A-B:13, B-C:9, C-D:10, D-E:5, E-F:6, B-D:12, C-E:15, C-F:9, A-C:10. Los enlaces son no dirigidos y se paga una vez por enlace instalado. No se requiere redundancia: basta una estructura conexa sin enlaces superfluos. Se desea minimizar el costo total de conexión. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(V\): nodos.
\(E\): aristas no dirigidas disponibles.
\(A\): arcos dirigidos obtenidos al orientar ambas direcciones de cada arista.
\(r\in V\): nodo raíz.

Parámetros:
\(c_e\): costo de instalar la arista \(e\).

Variables de decisión:
\(y_e\in\{0,1\}\): vale 1 si se instala la arista \(e\).
\(f_{ij}\ge0\): flujo artificial por el arco \((i,j)\in A\).

Función objetivo:
\[
\min \sum_{e\in E}c_e y_e
\]

Restricciones:
\[
\sum_{e\in E}y_e=|V|-1
\]
\[
\sum_{j:(r,j)\in A}f_{rj}-\sum_{i:(i,r)\in A}f_{ir}=|V|-1
\]
\[
\sum_{i:(i,v)\in A}f_{iv}-\sum_{j:(v,j)\in A}f_{vj}=1
\qquad \forall v\in V\setminus\{r\}
\]
\[
f_{ij}\le (|V|-1)y_{\{i,j\}} \qquad \forall(i,j)\in A
\]
```

## F42 · traveling_salesman_mtz (MILP, hard)

**Enunciado de ejemplo (F42_01).** Se requiere construir un plan operativo utilizando únicamente los datos indicados. Un técnico debe visitar exactamente una vez los lugares N1, N2, N3, N4, N5, N6 y regresar al lugar de inicio. Los costos dirigidos de viaje son N1: N1=0, N2=12, N3=7, N4=14, N5=7, N6=15; N2: N1=11, N2=0, N3=17, N4=2, N5=11, N6=9; N3: N1=3, N2=7, N3=0, N4=14, N5=7, N6=14; N4: N1=9, N2=2, N3=17, N4=0, N5=6, N6=3; N5: N1=7, N2=18, N3=11, N4=5, N5=0, N6=17; N6: N1=11, N2=7, N3=9, N4=8, N5=13, N6=0. Se requiere una única gira continua, por lo que no se permiten subtours separados. Se busca minimizar el costo total del recorrido. Se pide definir conjuntos, parámetros, variables, objetivo y restricciones, sin calcular la solución óptima.

```text
Conjuntos:
\(N\): nodos.

Parámetros:
\(c_{ij}\): costo de viajar de \(i\) a \(j\), \(i\ne j\).
\(r\in N\): nodo de referencia fijado arbitrariamente para las restricciones MTZ.

Variables de decisión:
\(x_{ij}\in\{0,1\}\): vale 1 si se viaja directamente de \(i\) a \(j\), \(i\ne j\).
\(u_i\): variable auxiliar de orden para \(i\in N\setminus\{r\}\).

Función objetivo:
\[
\min \sum_{i\in N}\sum_{\substack{j\in N\\j\ne i}}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{\substack{j\in N\\j\ne i}}x_{ij}=1 \qquad \forall i\in N
\]
\[
\sum_{\substack{i\in N\\i\ne j}}x_{ij}=1 \qquad \forall j\in N
\]
\[
u_i-u_j+|N|x_{ij}\le |N|-1
\qquad \forall i\ne j,\ i,j\in N\setminus\{r\}
\]
\[
1\le u_i\le |N|-1 \qquad \forall i\in N\setminus\{r\}
\]
```

## F43 · capacitated_vehicle_routing (MILP, hard)

**Enunciado de ejemplo (F43_01).** La administración desea determinar un plan factible que represente explícitamente todas las decisiones relevantes. Desde un depósito D deben atenderse una sola vez los clientes C1, C2, C3, C4, C5, C6 con demandas C1=6, C2=8, C3=4, C4=2, C5=8, C6=8. Hay como máximo 2 vehículos idénticos de capacidad 20. Los costos de viaje entre todos los nodos son D: D=0, C1=16, C2=15, C3=15, C4=17, C5=7, C6=13; C1: D=13, C1=0, C2=17, C3=13, C4=5, C5=18, C6=2; C2: D=10, C1=13, C2=0, C3=3, C4=3, C5=10, C6=8; C3: D=8, C1=17, C2=12, C3=0, C4=12, C5=15, C6=11; C4: D=16, C1=9, C2=18, C3=7, C4=0, C5=16, C6=20; C5: D=5, C1=13, C2=12, C3=20, C4=5, C5=0, C6=9; C6: D=4, C1=2, C2=15, C3=12, C4=18, C5=10, C6=0. Cada ruta comienza y termina en D, la demanda de un cliente no se divide y ninguna ruta puede exceder la capacidad del vehículo. Se desea minimizar el costo total de las rutas y evitar subtours entre clientes. Se pide definir conjuntos, parámetros, variables, objetivo y restricciones, sin calcular la solución óptima.

```text
Conjuntos:
\(C\): clientes.
\(N=C\cup\{0\}\): nodos, donde \(0\) es el depósito.

Parámetros:
\(c_{ij}\): costo de viajar de \(i\) a \(j\).
\(q_i\): demanda del cliente \(i\).
\(Q\): capacidad de un vehículo.
\(K\): número máximo de vehículos disponibles.

Variables de decisión:
\(x_{ij}\in\{0,1\}\): vale 1 si alguna ruta utiliza el arco \((i,j)\), \(i\ne j\).
\(u_i\ge0\): carga acumulada al atender al cliente \(i\).

Función objetivo:
\[
\min \sum_{i\in N}\sum_{\substack{j\in N\\j\ne i}}c_{ij}x_{ij}
\]

Restricciones:
\[
\sum_{\substack{j\in N\\j\ne i}}x_{ij}=1 \qquad \forall i\in C
\]
\[
\sum_{\substack{i\in N\\i\ne j}}x_{ij}=1 \qquad \forall j\in C
\]
\[
\sum_{j\in C}x_{0j}=\sum_{i\in C}x_{i0}
\]
\[
\sum_{j\in C}x_{0j}\le K
\]
\[
q_i\le u_i\le Q \qquad \forall i\in C
\]
\[
u_i-u_j+Qx_{ij}\le Q-q_j
\qquad \forall i\ne j,\ i,j\in C
\]
```

## F44 · single_machine_weighted_tardiness (MILP, hard)

**Enunciado de ejemplo (F44_01).** La gerencia solicita una formulación matemática del problema que se presenta a continuación. Una máquina única debe procesar las tareas T1, T2, T3, T4, T5 sin interrupciones y solo una a la vez. Los tiempos de proceso son T1=7, T2=7, T3=3, T4=6, T5=5, las fechas comprometidas T1=24, T2=9, T3=21, T4=14, T5=9 y los pesos de atraso T1=2, T2=3, T3=1, T4=3, T5=4. Todas las tareas están disponibles en el tiempo cero. El atraso de una tarea es el exceso de su terminación sobre su fecha comprometida, nunca negativo. Se desea minimizar la suma ponderada de atrasos, decidiendo también el orden de las tareas. Formule el modelo matemático sin resolver numéricamente la instancia.

```text
Conjuntos:
\(J\): tareas.
\(P=\{(i,j)\in J\times J:i<j\}\): una representación de cada par no ordenado de tareas, usando un orden fijo sobre \(J\).

Parámetros:
\(p_i\): tiempo de proceso de la tarea \(i\).
\(d_i\): fecha comprometida de la tarea \(i\).
\(w_i\): peso de atraso de la tarea \(i\).
\(M\): constante suficientemente grande.

Variables de decisión:
\(s_i\ge0\): tiempo de inicio de la tarea \(i\).
\(T_i\ge0\): atraso de la tarea \(i\).
\(y_{ij}\in\{0,1\}\): para \((i,j)\in P\), vale 1 si \(i\) precede a \(j\).

Función objetivo:
\[
\min \sum_{i\in J}w_iT_i
\]

Restricciones:
\[
s_j\ge s_i+p_i-M(1-y_{ij}) \qquad \forall(i,j)\in P
\]
\[
s_i\ge s_j+p_j-My_{ij} \qquad \forall(i,j)\in P
\]
\[
T_i\ge s_i+p_i-d_i \qquad \forall i\in J
\]
```

## F45 · unrelated_parallel_machine_makespan (MILP, intermediate)

**Enunciado de ejemplo (F45_01).** La administración desea determinar un plan factible que represente explícitamente todas las decisiones relevantes. Las tareas Trab1, Trab2, Trab3, Trab4, Trab5, Trab6, Trab7 deben asignarse completas a las máquinas paralelas Maq1, Maq2, Maq3. Los tiempos de proceso dependen de la máquina: Trab1: Maq1=10, Maq2=8, Maq3=7; Trab2: Maq1=3, Maq2=6, Maq3=7; Trab3: Maq1=10, Maq2=4, Maq3=8; Trab4: Maq1=7, Maq2=5, Maq3=7; Trab5: Maq1=2, Maq2=7, Maq3=7; Trab6: Maq1=6, Maq2=8, Maq3=2; Trab7: Maq1=2, Maq2=10, Maq3=10. Cada tarea va a exactamente una máquina y las cargas de una máquina se acumulan. Se desea minimizar el tiempo de terminación de la máquina más cargada. Se pide definir conjuntos, parámetros, variables, objetivo y restricciones, sin calcular la solución óptima.

```text
Conjuntos:
\(I\): tareas.
\(M\): máquinas.

Parámetros:
\(p_{im}\): tiempo de proceso de la tarea \(i\) en la máquina \(m\).

Variables de decisión:
\(x_{im}\in\{0,1\}\): vale 1 si la tarea \(i\) se asigna a la máquina \(m\).
\(C_{\max}\ge0\): máxima carga de máquina.

Función objetivo:
\[
\min C_{\max}
\]

Restricciones:
\[
\sum_{m\in M}x_{im}=1 \qquad \forall i\in I
\]
\[
\sum_{i\in I}p_{im}x_{im}\le C_{\max}\qquad \forall m\in M
\]
```

## F46 · job_shop_scheduling (MILP, hard)

**Enunciado de ejemplo (F46_01).** La gerencia solicita una formulación matemática del problema que se presenta a continuación. Los trabajos J1, J2, J3 deben pasar por las máquinas M1, M2, M3 siguiendo rutas propias. Para cada trabajo se indica la secuencia máquina(tiempo): J1: M3(4), M1(3), M2(3); J2: M3(6), M2(4), M1(5); J3: M1(4), M3(5), M2(5). Las operaciones de un mismo trabajo respetan su orden y una máquina procesa a lo sumo una operación a la vez. No hay interrupciones. Se desea minimizar el tiempo de terminación de todos los trabajos. Represente todas las condiciones mediante una formulación LP/MILP, sin obtener valores óptimos.

```text
Conjuntos:
\(O\): operaciones.
\(P\subseteq O\times O\): pares de precedencia dentro de cada trabajo.
\(C\): conjunto que contiene una sola representación \((o,o')\) de cada par no ordenado de operaciones distintas que requieren la misma máquina.

Parámetros:
\(p_o\): duración de la operación \(o\).
\(M^{big}\): constante suficientemente grande.

Variables de decisión:
\(s_o\ge0\): inicio de la operación \(o\).
\(y_{oo'}\in\{0,1\}\): para \((o,o')\in C\), vale 1 si \(o\) precede a \(o'\).
\(C_{\max}\ge0\): makespan.

Función objetivo:
\[
\min C_{\max}
\]

Restricciones:
\[
s_{o'}\ge s_o+p_o \qquad \forall(o,o')\in P
\]
\[
s_{o'}\ge s_o+p_o-M^{big}(1-y_{oo'}) \qquad \forall(o,o')\in C
\]
\[
s_o\ge s_{o'}+p_{o'}-M^{big}y_{oo'} \qquad \forall(o,o')\in C
\]
\[
C_{\max}\ge s_o+p_o \qquad \forall o\in O
\]
```

## F47 · project_scheduling_disjunctive_resource (MILP, hard)

**Enunciado de ejemplo (F47_01).** El equipo de operaciones debe definir un plan que respete simultáneamente las condiciones descritas. Un proyecto contiene las actividades A, B, C, D, E, F con duraciones A=6, B=3, C=5, D=3, E=3, F=5. Las precedencias son A->C, A->D, B->D, C->E, D->E, E->F. Además, los pares C/D, B/C comparten un recurso exclusivo y no pueden solaparse; para cada par el modelo puede decidir cuál actividad va primero. Todas están disponibles desde el tiempo cero y no se interrumpen. Se desea minimizar el instante de finalización del proyecto. Entregue solamente el modelo matemático correspondiente, manteniendo la formulación en forma paramétrica.

```text
Conjuntos:
\(A\): actividades.
\(P\subseteq A\times A\): pares de precedencia.
\(C\): conjunto que contiene una sola representación \((i,j)\) de cada par no ordenado de actividades que comparten un recurso exclusivo.

Parámetros:
\(d_i\): duración de la actividad \(i\).
\(M\): constante suficientemente grande.

Variables de decisión:
\(s_i\ge0\): tiempo de inicio de la actividad \(i\).
\(y_{ij}\in\{0,1\}\): para \((i,j)\in C\), vale 1 si \(i\) precede a \(j\).
\(C_{\max}\ge0\): instante de finalización del proyecto.

Función objetivo:
\[
\min C_{\max}
\]

Restricciones:
\[
s_j\ge s_i+d_i \qquad \forall(i,j)\in P
\]
\[
s_j\ge s_i+d_i-M(1-y_{ij}) \qquad \forall(i,j)\in C
\]
\[
s_i\ge s_j+d_j-My_{ij} \qquad \forall(i,j)\in C
\]
\[
C_{\max}\ge s_i+d_i \qquad \forall i\in A
\]
```

## F48 · battery_dispatch (LP, hard)

**Enunciado de ejemplo (F48_01).** La gerencia solicita una formulación matemática del problema que se presenta a continuación. Un sitio opera durante H1, H2, H3, H4, H5, H6 con demanda eléctrica H1=14, H2=9, H3=11, H4=10, H5=18, H6=13, generación renovable disponible H1=8, H2=1, H3=3, H4=3, H5=0, H6=6 y precios de compra H1=10, H2=12, H3=11, H4=5, H5=9, H6=4. Dispone de una batería de capacidad energética 21 y potencia máxima de carga/descarga 10. La eficiencia de carga es 0,95, la eficiencia de descarga es 0,90 y el estado de carga inicial es 10. Para este modelo continuo no se exige una restricción binaria adicional que prohíba carga y descarga simultáneas. Puede utilizarse o recortarse parte de la generación renovable disponible. En cada período, red, renovable utilizada, carga y descarga deben satisfacer el balance eléctrico, y el estado de carga debe evolucionar correctamente. Se desea minimizar el costo de energía comprada a la red. Formule el modelo matemático sin resolver numéricamente la instancia.

```text
Conjuntos:
\(T\): períodos.

Parámetros:
\(L_t\): demanda eléctrica.
\(R_t\): generación renovable disponible.
\(p_t\): precio de compra a la red.
\(E^{max}\): capacidad energética de la batería.
\(P^c,P^d\): potencias máximas de carga y descarga.
\(\eta_c,\eta_d\): eficiencias de carga y descarga.
\(E_0\): estado de carga inicial.

Variables de decisión:
\(g_t\ge0\): energía comprada a la red.
\(r_t\ge0\): generación renovable utilizada.
\(c_t\ge0\): energía cargada a la batería.
\(d_t\ge0\): energía descargada.
\(E_t\ge0\): estado de carga.

Función objetivo:
\[
\min \sum_{t\in T}p_tg_t
\]

Restricciones:
\[
g_t+r_t+d_t=L_t+c_t \qquad \forall t\in T
\]
\[
0\le r_t\le R_t \qquad \forall t\in T
\]
\[
E_t=E_{t-1}+\eta_c c_t-\frac{d_t}{\eta_d}\qquad \forall t\in T
\]
\[
0\le E_t\le E^{max}\qquad \forall t\in T
\]
\[
0\le c_t\le P^c,\qquad 0\le d_t\le P^d \qquad \forall t\in T
\]
```

## F49 · unit_commitment_simplified (MILP, hard)

**Enunciado de ejemplo (F49_01).** La gerencia solicita una formulación matemática del problema que se presenta a continuación. Las unidades generadoras G1, G2, G3 deben atender la demanda horaria H1=42, H2=41, H3=27, H4=32, H5=34. Sus potencias mínimas son G1=5, G2=5, G3=5, máximas G1=17, G2=23, G3=17, costos variables G1=3, G2=5, G3=5, costos de arranque G1=13, G2=17, G3=8 y rampas máximas G1=15, G2=9, G3=10. Una unidad apagada produce cero; una unidad encendida debe permanecer entre su mínimo y máximo. Los arranques deben identificarse y la producción entre períodos consecutivos respeta la rampa. Se busca minimizar costo variable más costo de arranque satisfaciendo la demanda. Antes del primer período, las tres unidades están encendidas (u_g0=1) y sus producciones iniciales son G1=17,00, G2=8,00, G3=17,00. Construya una formulación paramétrica completa; no es necesario resolverla.

```text
Conjuntos:
\(G\): generadores.
\(T\): períodos.

Parámetros:
\(D_t\): demanda en \(t\).
\(P_g^{min},P_g^{max}\): producción mínima y máxima del generador \(g\).
\(c_g\): costo variable.
\(s_g\): costo de arranque.
\(R_g\): límite de rampa.
\(u_{g0}\): estado inicial del generador.
\(p_{g0}\): producción inicial del generador.

Variables de decisión:
\(p_{gt}\ge0\): producción del generador \(g\) en \(t\).
\(u_{gt}\in\{0,1\}\): vale 1 si el generador está encendido.
\(v_{gt}\in\{0,1\}\): vale 1 si el generador arranca en \(t\).

Función objetivo:
\[
\min \sum_{g\in G}\sum_{t\in T}(c_gp_{gt}+s_gv_{gt})
\]

Restricciones:
\[
\sum_{g\in G}p_{gt}=D_t \qquad \forall t\in T
\]
\[
P_g^{min}u_{gt}\le p_{gt}\le P_g^{max}u_{gt}
\qquad \forall g\in G,\ \forall t\in T
\]
\[
v_{gt}\ge u_{gt}-u_{g,t-1}
\qquad \forall g\in G,\ \forall t\in T
\]
\[
-R_g\le p_{gt}-p_{g,t-1}\le R_g
\qquad \forall g\in G,\ \forall t\in T
\]
```

## F50 · crop_planning (LP, basic)

**Enunciado de ejemplo (F50_01).** El equipo de operaciones debe definir un plan que respete simultáneamente las condiciones descritas. Un predio puede destinar superficie a los cultivos Cult1, Cult2, Cult3, Cult4, Cult5. Los beneficios por hectárea son Cult1=40, Cult2=27, Cult3=47, Cult4=70, Cult5=39. Los consumos de los recursos tierra, agua, trabajo son tierra: Cult1=8, Cult2=5, Cult3=6, Cult4=6, Cult5=5; agua: Cult1=3, Cult2=4, Cult3=5, Cult4=8, Cult5=5; trabajo: Cult1=2, Cult2=8, Cult3=4, Cult4=4, Cult5=6 y las disponibilidades tierra=102, agua=129, trabajo=99. Por razones agronómicas cada cultivo tiene una superficie máxima Cult1=30, Cult2=21, Cult3=27, Cult4=40, Cult5=37. Las hectáreas pueden fraccionarse. Se busca maximizar el beneficio total sin exceder tierra, agua, trabajo ni los máximos por cultivo. Formule el modelo matemático sin resolver numéricamente la instancia.

```text
Conjuntos:
\(C\): cultivos.
\(R\): recursos.

Parámetros:
\(p_c\): beneficio por unidad de superficie del cultivo \(c\).
\(a_{rc}\): consumo del recurso \(r\) por unidad de superficie del cultivo \(c\).
\(b_r\): disponibilidad del recurso \(r\).
\(u_c\): superficie máxima del cultivo \(c\).

Variables de decisión:
\(x_c\ge0\): superficie asignada al cultivo \(c\).

Función objetivo:
\[
\max \sum_{c\in C}p_cx_c
\]

Restricciones:
\[
\sum_{c\in C}a_{rc}x_c\le b_r \qquad \forall r\in R
\]
\[
0\le x_c\le u_c \qquad \forall c\in C
\]
```
