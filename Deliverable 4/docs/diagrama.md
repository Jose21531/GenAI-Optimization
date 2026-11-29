# Diagrama de la Entrega 4

Tres vistas de la entrega. Los diagramas se dibujan en GitHub. La versión interactiva, con el avance y la cronología de la reparación del Analista, está en [mapa_agentes.html](mapa_agentes.html): descárgala y ábrela en el navegador.

## 1. El sistema con el agente afinado

El **Formulador** es el agente afinado (verde, borde naranja). El **Analista** es el experimento (morado): Qwen3-1.7B con thinking encendido o apagado. El paso de **plan** del Formulador corre **sin adapter**; el análisis muestra que ahí se originan muchos errores ([analisis.md §2](analisis.md#2-el-plan-del-formulador-base-contamina-al-formulador-afinado)).

```mermaid
flowchart LR
    E["Enunciado<br/>(sin referencia)"] --> A
    A["<b>Analista</b><br/>Qwen3-1.7B<br/>thinking on / off"] -->|"ProblemSpec<br/>requisitos U1…Un"| FP
    A -.->|consulta| T1[["extract_data_spans"]]
    subgraph F["Formulador"]
        FP["Plan de ecuaciones<br/>Qwen2.5 <b>sin</b> adapter"] -->|"ecuaciones planificadas"| FC
        FC["<b>Redacción de candidate</b><br/>Qwen2.5 + <b>QLoRA</b><br/>(agente afinado)"]
    end
    FC -->|borrador| V["<b>Verificador</b><br/>Qwen2.5 base"]
    V -.->|consulta| T2[["audit_model"]]
    V -->|"revisión (máx. 1)"| FP
    FP -.->|"aclaración (máx. 1)"| A
    V -->|"acepta / se agota el presupuesto"| R["Respuesta final<br/>+ traza"]
    R --> J["Juez FOM-5 v2<br/>Qwen3-14B con referencia"]

    classDef ft fill:#1F7A5A,color:#fff,stroke:#E08A2C,stroke-width:3px
    classDef exp fill:#7A3E8E,color:#fff,stroke:#7A3E8E
    classDef base fill:#1B3A5C,color:#fff,stroke:#1B3A5C
    classDef warn fill:#fff4e5,color:#1b1f23,stroke:#E08A2C,stroke-dasharray:4 3
    class FC ft
    class A exp
    class V base
    class FP warn
```

## 2. De dónde salen los pesos del agente afinado

```mermaid
flowchart LR
    D1["Entrega 1<br/>falla estructural:<br/>sin y_i, sin x_ij ≤ y_i"] --> P["Prompting probado<br/>CoT · 3 pasos · verificador<br/>mejor de 10 → no corrige"]
    P --> C["Corpus OR-SFT v1.2<br/>50 familias × 21 variantes<br/>formulaciones: ChatGPT GPT-5.6<br/>auditoría manual: José (50/50)"]
    C --> Q["QLoRA (Entrega 2)<br/>r=16, α=32, 131 pasos<br/>T4, 982 s, 9,04 GiB"]
    Q --> H["Hugging Face<br/>sebastianmsl/qwen2.5-1.5b-<br/>formulador-lp-qlora @ 8571958"]
    H -->|"descarga + SHA-256"| S["Formulador del sistema<br/>(Entrega 4)"]
    Q -.->|"repetición solo para<br/>registrar la curva"| L["Curva de pérdida<br/>0,94 → < 0,01"]
```

## 3. Qué se compara

Las cinco filas usan los mismos 15 enunciados (`opt_01`–`opt_15`) y el mismo juez. Las filas 3 y 4 solo difieren en el modo thinking del Analista.

```mermaid
flowchart TB
    subgraph U["Una llamada"]
        C0["Control · prompt directo<br/>Qwen2.5 base (E1)<br/><b>0,909</b>"]
        C1["1 · QLoRA<br/>Qwen2.5 + adapter (E2)<br/><b>1,130</b>"]
    end
    subgraph S["Tres agentes, Formulador afinado"]
        C2["2 · Analista Qwen2.5 (E3)<br/><b>0,453</b>"]
        C3["3 · Analista Qwen3 sin thinking<br/><b>0,802</b>"]
        C4["4 · Analista Qwen3 con thinking<br/><b>0,671</b>"]
    end
    C3 <-->|"Δ −0,13, IC [−0,64; 0,42]<br/>pregunta del profesor"| C4
    C2 -->|"+0,35, IC [0,09; 0,63]"| C3
```

## 4. Cómo se trabajó

```mermaid
timeline
    title Entrega 4 (28–30 nov 2026)
    28-11 : Indicaciones del profesor (no reentrenar, probar thinking) : Analista pasa a Qwen3-1.7B : Pruebas locales del thinking
    29-11 tarde : Corpus documentado y auditoría de José : Reparación del parser del Analista : Enrutador por rol : Adapter publicado en Hugging Face
    29-11 noche : Curva de pérdida (repetición en T4) : 8 casos de desarrollo y tag v4-freeze : 15 casos oficiales con y sin thinking : Juez FOM-5 y corrección de vacíos
```
