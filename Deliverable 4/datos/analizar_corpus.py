"""Ficha del corpus de entrenamiento, chequeos de las variantes, separación y material de revisión.

Lee solo archivos del repositorio y no usa GPU. Desde la raíz:
  python "Deliverable 4/datos/analizar_corpus.py"
Escribe en Deliverable 4/datos/:
  corpus_resumen.json        tamaños, familias, salidas distintas y chequeos automáticos
  separacion.json            superposición de trigramas con cada texto de evaluación
  revision_manual.csv        planilla: 50 formulaciones canónicas + 2 enunciados por familia (semilla 42)
  formulaciones_canonicas.md las 50 formulaciones con un enunciado de ejemplo, para revisar a mano
"""

import collections
import csv
import hashlib
import json
import random
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
TRAIN = REPO / "Deliverable 2/data/train_1050_user_only.jsonl"
TRAIN_SHA256 = "30e25bf93d33d7b27e903e13dff708828da701ecec00fe21adcfca19836f3501"


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def trigrams(text):  # misma medida que Deliverable 3/tests/test_dev_cases.py
    words = re.findall(r"\w+", text.lower())
    return {tuple(words[i:i + 3]) for i in range(len(words) - 2)}


def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def main():
    assert hashlib.sha256(TRAIN.read_bytes()).hexdigest() == TRAIN_SHA256
    rows = read_jsonl(TRAIN)
    families = collections.defaultdict(list)
    for row in rows:
        families[row["family_id"]].append(row)
    prompt = lambda r: r["messages"][0]["content"]
    answer = lambda r: r["messages"][1]["content"]

    checks = {
        "ids_unicos": len({r["id"] for r in rows}) == len(rows),
        "enunciados_repetidos": len(rows) - len({prompt(r) for r in rows}),
        "familias_con_una_sola_salida": sum(len({answer(r) for r in v}) == 1 for v in families.values()),
        "etiqueta_LP_MILP_coherente_con_dominios": [],
        "transporte_balanceado_oferta_igual_demanda": None,
        "p_median_p_center_p_menor_que_sitios": None,
    }
    for fid, v in sorted(families.items()):
        text = answer(v[0])
        integer = "0,1" in text or "mathbb Z" in text or "mathbb{Z}" in text
        if (v[0]["model_type"] == "MILP") != integer:
            checks["etiqueta_LP_MILP_coherente_con_dominios"].append(fid)
    checks["etiqueta_LP_MILP_coherente_con_dominios"] = checks["etiqueta_LP_MILP_coherente_con_dominios"] or "todas"

    balanced = 0
    for r in families["F05"]:
        u = prompt(r)
        supply = [int(x) for x in re.findall(r"=(\d+)", re.search(r"ofertas son(.*?)y las demandas", u).group(1))]
        demand = [int(x) for x in re.findall(r"Cl\d+=(\d+)", u.split("demandas", 1)[1].split(".")[0])]
        balanced += sum(supply) == sum(demand)
    checks["transporte_balanceado_oferta_igual_demanda"] = f"{balanced}/21"
    ok = 0
    for fid in ("F16", "F17"):
        for r in families[fid]:
            k = re.search(r"(?:exactamente|abrirse|abrir) (\d+)", prompt(r))
            ok += bool(k) and int(k.group(1)) < len(set(re.findall(r"Sit\d+", prompt(r))))
    checks["p_median_p_center_p_menor_que_sitios"] = f"{ok}/42"

    openings = collections.Counter(prompt(r).split(".")[0] for r in rows)
    masked = {fid: len({re.sub(r"\d+", "#", prompt(r)) for r in v}) for fid, v in families.items()}
    summary = {
        "archivo": str(TRAIN.relative_to(REPO)), "sha256": TRAIN_SHA256, "pares": len(rows),
        "familias": len(families), "variantes_por_familia": sorted({len(v) for v in families.values()}),
        "salidas_distintas": len({answer(r) for r in rows}),
        "tipo": dict(collections.Counter(r["model_type"] for r in rows)),
        "dificultad": dict(collections.Counter(r["difficulty"] for r in rows)),
        "dificultad_constante_dentro_de_cada_familia": all(len({r["difficulty"] for r in v}) == 1 for v in families.values()),
        "frases_de_apertura": len(openings),
        "plantillas_por_familia_numeros_enmascarados": {"min": min(masked.values()), "max": max(masked.values())},
        "nombres_familias": {fid: v[0]["family"] for fid, v in sorted(families.items())},
        "chequeos": checks,
    }
    (OUT / "corpus_resumen.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")

    # Separación: cada texto de evaluación contra los 1050 enunciados de entrenamiento.
    evaluation = {r["id"]: ("benchmark", r["problem"]) for r in read_jsonl(REPO / "Deliverable 2/data/benchmark_30.jsonl")}
    for r in read_jsonl(REPO / "Deliverable 3/data/diagnostic_oftalmo_input.jsonl"):
        evaluation[r["id"]] = ("diagnostico", r["problem"])
    for r in read_jsonl(REPO / "Deliverable 3/dev_cases/inputs.jsonl"):
        evaluation[r["id"]] = ("desarrollo", r["problem"])
    train_tri = [(r["id"], r["family"], trigrams(prompt(r))) for r in rows]
    table = []
    for eid, (group, text) in evaluation.items():
        target = trigrams(text)
        best = max(train_tri, key=lambda t: jaccard(t[2], target))
        table.append({"id": eid, "conjunto": group, "max_jaccard": round(jaccard(best[2], target), 3),
                      "par_mas_cercano": best[0], "familia_mas_cercana": best[1]})
    table.sort(key=lambda r: -r["max_jaccard"])
    by_group = {g: max(r["max_jaccard"] for r in table if r["conjunto"] == g) for g in ("benchmark", "diagnostico", "desarrollo")}
    (OUT / "separacion.json").write_text(json.dumps({"medida": "Jaccard de trigramas de palabras",
                                                     "maximo_por_conjunto": by_group, "detalle": table},
                                                    indent=1, ensure_ascii=False), encoding="utf-8")

    # Material de revisión manual.
    rng = random.Random(42)
    with (OUT / "revision_manual.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["tipo", "familia_id", "familia", "par_id", "veredicto (ok/error)", "observacion", "revisor"])
        for fid, v in sorted(families.items()):
            writer.writerow(["formulacion_canonica", fid, v[0]["family"], v[0]["id"], "", "", ""])
        for fid, v in sorted(families.items()):
            for r in rng.sample(v, 2):
                writer.writerow(["enunciado_vs_formulacion", fid, r["family"], r["id"], "", "", ""])
    lines = ["# Formulaciones canónicas del corpus de entrenamiento", "",
             "Una por familia; las 21 variantes de la familia comparten esta salida. Se muestra un enunciado de ejemplo.", ""]
    for fid, v in sorted(families.items()):
        lines += [f"## {fid} · {v[0]['family']} ({v[0]['model_type']}, {v[0]['difficulty']})", "",
                  f"**Enunciado de ejemplo ({v[0]['id']}).** {prompt(v[0])}", "", "```text", answer(v[0]), "```", ""]
    (OUT / "formulaciones_canonicas.md").write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps({k: summary[k] for k in ("pares", "familias", "salidas_distintas", "frases_de_apertura")}, ensure_ascii=False))
    print("chequeos:", json.dumps(checks, ensure_ascii=False))
    print("separación, máximo Jaccard por conjunto:", by_group)


if __name__ == "__main__":
    main()
