"""Muestra una traza como conversación entre agentes (para el cuaderno del video).

  from ver_traza import trace_html, comparison_html
  display(HTML(trace_html(path)))                    # mensajes de una corrida
  display(HTML(comparison_html(dir_base, dir_ft)))   # textos finales lado a lado
"""

from __future__ import annotations

import html
import json
from pathlib import Path

COLORS = {"orquestador": "#5b6770", "analista": "#7A3E8E", "formulador": "#1F7A5A",
          "verificador": "#1B3A5C", "audit_model": "#8a6d1f", "extract_data_spans": "#8a6d1f"}
STYLE = """<style>
.tr{font-family:system-ui,sans-serif;font-size:13px;color:#1b1f23;background:#fff;padding:10px;border-radius:8px;max-width:1100px}
.tr .ev{border-left:4px solid var(--c);background:#f6f8fa;margin:6px 0;padding:6px 10px;border-radius:4px}
.tr .hd{font-weight:600;color:var(--c)} .tr .meta{color:#5b6770;font-weight:400;font-size:12px}
.tr pre{white-space:pre-wrap;word-break:break-word;margin:4px 0;font-size:12px;background:#fff;padding:6px;border-radius:4px;max-height:420px;overflow:auto}
.tr details summary{cursor:pointer;color:#5b6770} .tr .think pre{background:#f7f0fa}
.tr .bad{color:#b42318;font-weight:600} .tr .ok{color:#1F7A5A;font-weight:600}
.tr .cols{display:grid;grid-template-columns:1fr 1fr;gap:10px} .tr h3{margin:4px 0}
</style>"""


def _pre(text) -> str:
    return f"<pre>{html.escape(text if isinstance(text, str) else json.dumps(text, ensure_ascii=False, indent=1))}</pre>"


def _event(e: dict) -> str:
    actor, kind = e["actor"], e["event"]
    out, inp = e.get("output") or {}, e.get("input") or {}
    color = COLORS.get(actor, "#333")
    meta = []
    if e.get("adapter_on") is not None and actor == "formulador":
        meta.append("adapter QLoRA " + ("ENCENDIDO" if e["adapter_on"] else "apagado"))
    if isinstance(out, dict) and out.get("model"):
        meta.append(out["model"])
    head = f'<div class="hd">{actor} · {kind} <span class="meta">{html.escape(" · ".join(meta))}</span></div>'
    body = ""
    if kind == "llamada" and actor != "orquestador":
        body = f"<details><summary>prompt ({inp.get('stage', '')})</summary>{_pre(inp.get('prompt', ''))}</details>"
    elif kind == "respuesta":
        if out.get("thinking"):
            body += (f'<details class="think"><summary>razonamiento (thinking): {out.get("thinking_tokens")} tokens'
                     f'{" · cortado por tope" if out.get("forced_stop") else ""}</summary>{_pre(out["thinking"])}</details>')
        body += _pre(out.get("raw", ""))
    elif kind == "decision":
        body = f'<span class="ok">{html.escape(str(e.get("decision")))}</span>'
        if out.get("warnings"):
            body += f' <span class="meta">avisos: {html.escape(str(out["warnings"]))}</span>'
    elif kind in ("fallo_formato", "presupuesto_agotado"):
        body = f'<span class="bad">{html.escape(str(out.get("error") or out.get("budget") or ""))[:400]}</span>'
    elif kind == "herramienta":
        findings = out.get("findings") if isinstance(out, dict) else None
        body = _pre(findings if findings is not None else out)
    elif kind == "reintento":
        body = f'<span class="meta">{html.escape(str(out.get("feedback", ""))[:300])}</span>'
    elif kind == "fin":
        body = f'estado final: <b>{html.escape(str(out.get("status")))}</b>'
    elif kind == "llamada":
        return ""
    return f'<div class="ev" style="--c:{color}">{head}{body}</div>'


def trace_html(path: Path) -> str:
    events = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    return STYLE + '<div class="tr">' + "".join(_event(e) for e in events) + "</div>"


def _final(folder: Path) -> dict:
    rows = [json.loads(l) for l in (Path(folder) / "outputs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    return rows[-1]


def comparison_html(base: Path, tuned: Path) -> str:
    cols = ""
    for title, folder in (("Formulador base (sin adapter)", base), ("Formulador afinado (QLoRA)", tuned)):
        row = _final(folder)
        cols += (f"<div><h3>{title}</h3><div class='meta'>estado: {row['status']} · "
                 f"{row['tokens_total']} tokens · {row['latency_ms_total'] / 1000:.0f} s</div>{_pre(row['final_text'])}</div>")
    return STYLE + f'<div class="tr"><div class="cols">{cols}</div></div>'


def analyst_same(base: Path, tuned: Path) -> bool:
    """¿El Analista entregó exactamente lo mismo en las dos corridas?"""
    def first_analysis(folder):
        trace = sorted((Path(folder) / "traces").glob("*.jsonl"))[0]
        for line in trace.read_text(encoding="utf-8").splitlines():
            e = json.loads(line)
            if e["actor"] == "analista" and e["event"] == "respuesta":
                return e["output"].get("raw")
    return first_analysis(base) == first_analysis(tuned)
