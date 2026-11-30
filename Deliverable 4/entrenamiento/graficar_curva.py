"""Dibuja la curva de pérdida a partir de perdida.csv (sin GPU).

  python "Deliverable 4/entrenamiento/graficar_curva.py"

Lee repeticion/perdida.csv y escribe repeticion/curva_perdida.png. train_qlora.py usa la
misma función al terminar de entrenar.
"""

from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def plot_curve(csv_path: Path, png_path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = list(csv.DictReader(Path(csv_path).open(encoding="utf-8")))
    steps = [int(r["step"]) for r in rows]
    loss = [float(r["loss"]) for r in rows]
    lr = [float(r["learning_rate"] or 0) for r in rows]

    fig, ax = plt.subplots(figsize=(5, 2.6), dpi=200)
    l1, = ax.plot(steps, loss, color="#2C6AA0", lw=1.2, label="pérdida de entrenamiento (eje izq.)")
    ax.set_xlabel("paso de optimización (1 época = 131 pasos)")
    ax.set_ylabel("pérdida", color="#2C6AA0")
    ax.grid(alpha=.3)
    ax2 = ax.twinx()
    l2, = ax2.plot(steps, lr, color="#E08A2C", lw=.9, ls="--", label="tasa de aprendizaje (eje der.)")
    ax2.set_ylabel("tasa de aprendizaje", color="#E08A2C")
    ax2.ticklabel_format(axis="y", style="sci", scilimits=(0, 0))
    ax.legend(handles=[l1, l2], loc="upper right", fontsize=7, frameon=True)
    fig.tight_layout()
    fig.savefig(png_path)
    plt.close(fig)


if __name__ == "__main__":
    plot_curve(HERE / "repeticion/perdida.csv", HERE / "repeticion/curva_perdida.png")
    print("Escrito:", HERE / "repeticion/curva_perdida.png")
