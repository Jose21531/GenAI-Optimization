# opt_11 · Programa académico con matrículas fijas

[← índice](README.md) · [análisis](../analisis.md)

| Sistema | Nota FOM-5 |
|---|---:|
| Control · prompt directo (E1) | 0,00 |
| 1 · QLoRA, una llamada (E2) | 1,98 |
| 2 · Tres agentes (E3) | 1,10 |
| 3 · Qwen3 sin thinking | 1,98 |
| 4 · Qwen3 con thinking | 0,90 |

## Enunciado

Una institución organizará un programa ejecutivo que debe incluir exactamente un curso de cada una de seis áreas: finanzas, marketing, operaciones, datos, liderazgo e innovación. Puede contratar cursos en tres universidades, A, B y C. Inscribirse en una universidad implica pagar una matrícula fija una sola vez, aunque allí se tome más de un curso. Además, cada curso tiene un precio propio. Para facilitar los desplazamientos del grupo, el programa puede utilizar como máximo dos universidades.

La universidad A ofrece finanzas, marketing, operaciones y datos, con precios respectivos de 25, 20, 22 y 28, y cobra matrícula de 50. B ofrece marketing, operaciones, liderazgo e innovación, con precios 18, 25, 24 y 30 y matrícula de 70. C ofrece finanzas, datos, liderazgo e innovación, con precios 27, 21, 20 y 26 y matrícula de 40. Una universidad que no ofrezca determinada área no puede impartirla para el programa. Todos los precios y matrículas se expresan en las mismas unidades monetarias.

La institución necesita elegir la universidad que impartirá cada área y cuáles matrículas activar. Busca cubrir exactamente una vez cada una de las seis áreas al menor costo total de cursos y matrículas, respetando el límite de dos instituciones. El pago fijo debe vincularse a cualquier curso elegido en la universidad correspondiente.

## Formulación de referencia (solo la ve el juez)

$U=\{A,B,C\}$, $F$ son las seis áreas y $E\subseteq U\times F$ las ofertas disponibles. $c_{uf}$ es precio del curso y $T_u$ matrícula. $x_{uf}\in\{0,1\}$ indica selección del curso y $y_u\in\{0,1\}$ indica matrícula activa.

$$
\min\sum_{(u,f)\in E}c_{uf}x_{uf}+\sum_{u\in U}T_uy_u\quad\text{s.a.}\quad
\sum_{u:(u,f)\in E}x_{uf}=1\ (f\in F),\quad
x_{uf}\leq y_u\ ((u,f)\in E),\quad
y_u\leq\sum_{f:(u,f)\in E}x_{uf}\ (u\in U),\quad
\sum_u y_u\leq2,\quad x_{uf},y_u\in\{0,1\}.
$$

Requisitos que revisa el juez:

- **R1** (objective): Minimizar costo de cursos más matrículas fijas.
- **R2** (constraint): Cada área cubierta exactamente por una universidad elegible.
- **R3** (constraint): Vincular cada curso elegido con matrícula activa de esa universidad.
- **R4** (constraint): Usar como máximo dos universidades.
- **R5** (domain): Variables binarias de curso y activación; no permitir ofertas inexistentes.

## Analista Qwen3 sin thinking

Requisitos que entregó al Formulador:

- **U1** (objective): Busca cubrir exactamente una vez cada una de las seis áreas al menor costo total de cursos y matrículas
- **U2** (constraint): Respetar el límite de dos instituciones
- **U3** (constraint): Cubrir exactamente una vez cada área
- **U4** (constraint): No usar universidad que no ofrezca área
- **U5** (domain): Matrículas continuas y no negativas
- **U6** (domain): Universidad seleccionada debe ser A, B o C
- **U7** (domain): Cada área debe ser impartida por una única universidad
- **U8** (domain): Cada curso tiene un precio propio
- **U9** (domain): No se pueden elegir más de dos universidades
- **U10** (domain): Matrícula fija por curso

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
```

Traza: [`results/official/thinking_off/traces/official-thinking_off-opt_11-b5028f23.jsonl`](../../results/official/thinking_off/traces/official-thinking_off-opt_11-b5028f23.jsonl)

## Analista Qwen3 con thinking

Razonó 4120 tokens antes de responder (primer intento).
Requisitos que entregó al Formulador:

- **U1** (objective): Minimizar el costo total de cursos y matrículas
- **U2** (constraint): No más de dos universidades
- **U3** (constraint): Cada área debe ser cubierta
- **U4** (domain): Hectáreas continuas y no negativas

Plan de ecuaciones que escribió el Formulador **sin adapter** y que el Formulador afinado recibe con la orden de incluirlas todas:

```text
DECISION: formular
U1 -> \min \sum_{i=1}^{A} \sum_{j=1}^{B} \sum_{k=1}^{C} p_{ijk} u_{ijk}
U2 -> \sum_{i=1}^{A} u_i + \sum_{j=1}^{B} u_j + \sum_{k=1}^{C} u_k = 2
U3 -> \sum_{i=1}^{A} \text{precio}_i u_i = \sum_{j=1}^{B} \text{precio}_j u_j = \sum_{k=1}^{C} \text{precio}_k u_k
U4 -> u_i \in \{0, 1\} \quad \forall i \in \{1, 2, ..., A\}
U5 -> u_j \in \{0, 1\} \quad \forall j \in \{1, 2, ..., B\}
U6 -> u_k \in \{0, 1\} \quad \forall k \in \{1, 2, ..., C\}

PREGUNTA: ¿Qué deben ajustar los valores de las variables u?
```

Traza: [`results/official/thinking_on/traces/official-thinking_on-opt_11-b98ae9a5.jsonl`](../../results/official/thinking_on/traces/official-thinking_on-opt_11-b98ae9a5.jsonl)

## Respuestas finales y errores señalados por el juez

### Control · prompt directo (E1) · 0,00

<details><summary>Ver respuesta</summary>

```text
Para resolver este problema, necesitamos encontrar una combinación de universidades y materias que cumplan con los siguientes criterios:

1. Cubrir exactamente una materia por cada una de las seis áreas.
2. Usar exactamente dos universidades.
3. Minimizar el costo total de los cursos y matrículas.
4. Respetar el límite de dos instituciones.

Vamos a analizar todas las posibles combinaciones de universidades y materias:

**Universidad A (Finanzas, Marketing, Operaciones, Datos):**
- Finanzas: 25 + 27 = 52
- Marketing: 20 + 25 = 45
- Operaciones: 22 + 21 = 43
- Datos: 28 + 26 = 54

**Universidad B (Marketing, Operaciones, Liderazgo, Innovación):**
- Marketing: 18 + 25 = 43
- Operaciones: 24 + 21 = 45
- Liderazgo: 25 + 20 = 45
- Innovación: 30 + 20 = 50

**Universidad C (Finanzas, Datos, Liderazgo, Innovación):**
- Finanzas: 27 + 21 = 48
- Datos: 26 + 21 = 47
- Liderazgo: 20 + 20 = 40
- Innovación: 26 + 20 = 46

Ahora, vamos a combinar estas opciones para minimizar el costo total:

1. **Universidad A (Finanzas) + Universidad B (Operaciones, Liderazgo, Innovación):**
   - Finanzas: 25
   - Operaciones: 24
   - Liderazgo: 25
   - Innovación: 30
   Costo total: 25 + 24 + 25 + 30 = 104

2. **Universidad A (Datos) + Universidad B (Liderazgo, Innovación):**
   - Datos: 28
   - Liderazgo: 25
   - Innovación: 30
   Costo total: 28 + 25 + 30 = 83

3. **Universidad A (Operaciones) + Universidad C (Finanzas, Liderazgo, Innovación):**
   - Operaciones: 22
   - Finanzas: 27
   - Liderazgo: 20
   - Innovación: 20
   Costo total: 22 + 27 + 20 + 20 = 99

4. **Universidad B (Marketing) + Universidad C (Finanzas, Datos, Liderazgo):**
   - Marketing: 18
   - Finanzas: 27
   - Datos: 26
   - Liderazgo: 20
   Costo total: 18 + 27 + 26 + 20 = 91

5. **Universidad C (Finanzas) + Universidad B (Marketing, Liderazgo, Innovación):**
   - Finanzas: 27
   - Marketing: 18
   - Liderazgo: 25
   - Innovación: 30
   Costo total: 27 + 18 + 25 + 30 = 90

Conclusión:
El costo mínimo es de 83 unidades monetarias cuando se seleccionan los cursos de "Operaciones" en Universidad A y "Liderazgo" y "Innovación" en Universidad B.
```

</details>

Errores según el juez:

- La respuesta no contiene una formulación matemática. Se proporciona una solución numérica y análisis de casos en lugar de variables decisionales, funciones objetivo y restricciones matemáticas.

### 1 · QLoRA, una llamada (E2) · 1,98

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(U\): universidades.
\(A\): áreas de estudio.
\(C\): opciones de matrícula disponibles en cada universidad.

Parámetros:
\(p_{uc}\): costo unitario de un curso \(u\) en la universidad \(c\).
\(f_c\): costo fijo de matricularse en \(c\).

Variables de decisión:
\(y_u\in\{0,1\}\): vale 1 si se selecciona la universidad \(u\).
\(x_{uc}\in\{0,1\}\): vale 1 si se selecciona el curso \(u\) en la universidad \(c\).
\(z_c\in\{0,1\}\): vale 1 si se selecciona la matrícula \(c\).

Función objetivo:
\[
\min \sum_{u\in U}f_u y_u+\sum_{u\in U}\sum_{c\in C}p_{uc}x_{uc}
\]

Restricciones:
\[
\sum_{u\in U}x_{uc}=1 \qquad \forall c\in C
\]
\[
\sum_{c\in C}z_c=1
\]
\[
x_{uc}\le y_u z_c \qquad \forall u\in U,\ \forall c\in C
\]
```

</details>

Errores según el juez:

- La variable z_c no está definida en el contexto del problema y no se relaciona con la matrícula de las universidades. La restricción de selección de exactamente una universidad por área está incorrectamente formulada. La vinculación entre cursos y matrículas no se modela correctamente.

### 2 · Tres agentes (E3) · 1,10

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(U\): universidades.
\(A\): áreas de estudio.
\(C\): opciones de matrícula disponibles en cada universidad.

Parámetros:
\(p_{uc}\): costo unitario de un curso \(u\) en la universidad \(c\).
\(f_c\): costo fijo de matricularse en \(c\).

Variables de decisión:
\(y_u\in\{0,1\}\): vale 1 si se selecciona la universidad \(u\).
\(x_{uc}\in\{0,1\}\): vale 1 si se selecciona el curso \(u\) en la universidad \(c\).
\(z_c\in\{0,1\}\): vale 1 si se selecciona la matrícula \(c\).

Función objetivo:
\[
\min \sum_{u\in U}f_u y_u+\sum_{u\in U}\sum_{c\in C}p_{uc}x_{uc}
\]

Restricciones:
\[
\sum_{u\in U}x_{uc}=1 \qquad \forall c\in C
\]
\[
\sum_{c\in C}z_c=1
\]
\[
x_{uc}\le y_u z_c \qquad \forall u\in U,\ \forall c\in C
\]
\[
\sum_{u\in U}y_u=1
\]
```

</details>

Errores según el juez:

- Restricciones incorrectas: la restricción de que cada área debe ser cubierta exactamente una vez no se modela correctamente. La vinculación entre cursos y matrículas no se establece de forma correcta. La restricción de usar como máximo dos universidades no se modela. Las variables de decisión no reflejan correctamente el problema (ej. se incluye una variable z_c redundante).

### 3 · Qwen3 sin thinking · 1,98

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(U\): universidades.
\(A\): áreas de estudio.
\(C\): opciones de matrícula disponibles en cada universidad.

Parámetros:
\(p_{uc}\): costo unitario de un curso \(u\) en la universidad \(c\).
\(f_c\): costo fijo de matricularse en \(c\).

Variables de decisión:
\(y_u\in\{0,1\}\): vale 1 si se selecciona la universidad \(u\).
\(x_{uc}\in\{0,1\}\): vale 1 si se selecciona el curso \(u\) en la universidad \(c\).
\(z_c\in\{0,1\}\): vale 1 si se selecciona la matrícula \(c\).

Función objetivo:
\[
\min \sum_{u\in U}f_u y_u+\sum_{u\in U}\sum_{c\in C}p_{uc}x_{uc}
\]

Restricciones:
\[
\sum_{u\in U}x_{uc}=1 \qquad \forall c\in C
\]
\[
\sum_{c\in C}z_c=1
\]
\[
x_{uc}\le y_u z_c \qquad \forall u\in U,\ \forall c\in C
\]
```

</details>

Errores según el juez:

- La variable z_c no está definida en el contexto del problema y no se relaciona con la matrícula de las universidades. La restricción de selección de exactamente una universidad por área está incorrectamente formulada. La vinculación entre cursos y matrículas no se modela correctamente.

### 4 · Qwen3 con thinking · 0,90

<details><summary>Ver respuesta</summary>

```text
Conjuntos:
\(U\): universidades.
\(K\): áreas de estudio.

Parámetros:
\(p_{uk}\): precio del curso \(u\) de la área \(k\).
\(c_u\): costo de la matrícula en \(u\).
\(v_{uk}\): oferta de la universidad \(u\) de la área \(k\).

Variables de decisión:
\(x_{uk}\in\{0,1\}\): vale 1 si la universidad \(u\) imparte la área \(k\).
\(y_u\in\{0,1\}\): vale 1 si la universidad \(u\) imparte algún curso.

Función objetivo:
\[
\min \sum_{u\in U}\sum_{k\in K}(p_{uk}x_{uk}+c_u y_u)
\]

Restricciones:
\[
\sum_{u\in U}x_{uk}=1 \qquad \forall k\in K
\]
\[
\sum_{k\in K}x_{uk}\le1 \qquad \forall u\in U
\]
\[
\sum_{u\in U}v_{uk}x_{uk}\le |U|\qquad \forall k\in K
\]
\[
x_{uk}\in\{0,1\}\qquad \forall u\in U,\ \forall k\in K
\]
```

</details>

Errores según el juez:

- La restricción R2 está incorrecta: no se garantiza que cada área sea cubierta por una universidad elegible. La restricción actual permite que una área no sea cubierta si no hay cursos seleccionados en ninguna universidad. La restricción R3 está ausente, ya que no se vincula la selección de cursos con la activación de matrículas. La definición de variables y dominios (R5) está incorrecta: no se evita que se seleccione un curso en una universidad que no lo ofrece.
