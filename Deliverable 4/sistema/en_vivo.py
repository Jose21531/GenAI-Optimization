"""Muestra en vivo los mensajes entre agentes mientras corre el sistema (cuaderno de la entrega).

El orquestador escribe y vacía cada evento de la traza apenas ocurre. Este módulo lanza la
corrida en un subproceso, lee las trazas nuevas cada segundo y muestra una tarjeta breve por
mensaje: qué recibe cada agente, qué responde y cuándo actúa el adapter QLoRA.

  from en_vivo import correr_en_vivo, correr_funcion_en_vivo, contraste_html
  correr_en_vivo([sys.executable, "demo_video.py", "--out", out], cwd=SYS, trace_root=out)
  correr_funcion_en_vivo(lambda: pasada(demo, "afinado", out), trace_root=out)
"""

from __future__ import annotations

import csv
import html
import json
import queue
import subprocess
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
COLORS = {"orquestador": "#5b6770", "analista": "#7A3E8E", "formulador": "#1F7A5A",
          "verificador": "#1B3A5C", "audit_model": "#8a6d1f", "extract_data_spans": "#8a6d1f"}
NAMES = {"orquestador": "Orquestador", "analista": "Analista", "formulador": "Formulador",
         "verificador": "Verificador", "audit_model": "Herramienta audit_model",
         "extract_data_spans": "Herramienta extract_data_spans"}
BOX = ("font-family:system-ui,Arial,sans-serif;font-size:13px;color:#1b1f23;background:#ffffff;"
       "border-left:5px solid {c};border-radius:6px;padding:7px 11px;margin:5px 0;max-width:980px;"
       "box-shadow:0 1px 2px rgba(0,0,0,.08)")
PRE = ("white-space:pre-wrap;word-break:break-word;margin:5px 0 0;font-size:12px;background:#f6f8fa;"
       "color:#1b1f23;padding:6px 8px;border-radius:4px;max-height:300px;overflow:auto")
TUNED = ('<span style="background:#E08A2C;color:#fff;font-weight:700;padding:1px 7px;border-radius:9px;'
         'font-size:12px">★ adapter QLoRA ENCENDIDO · agente afinado</span>')
BASE = ('<span style="background:#d0d7de;color:#1b1f23;font-weight:600;padding:1px 7px;border-radius:9px;'
        'font-size:12px">sin adapter (Qwen2.5 base)</span>')


def _esc(value) -> str:
    return html.escape(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False))


def _pre(text) -> str:
    return f'<pre style="{PRE}">{_esc(text)}</pre>'


def _box(actor: str, title: str, body: str = "") -> str:
    color = COLORS.get(actor, "#333")
    head = f'<b style="color:{color}">{NAMES.get(actor, actor)}</b> · {title}'
    return f'<div style="{BOX.format(c=color)}">{head}{body}</div>'


def card(e: dict) -> str | None:
    """Tarjeta breve para un evento de la traza; None si no aporta al video."""
    actor, kind = e.get("actor"), e.get("event")
    out = e.get("output") if isinstance(e.get("output"), dict) else {}
    inp = e.get("input") if isinstance(e.get("input"), dict) else {}
    stage = inp.get("stage", "")
    if actor == "orquestador" and kind == "llamada":
        return _box(actor, f"recibe el enunciado <i>{_esc(inp.get('case', {}).get('title', ''))}</i> "
                           "y lo envía al Analista (sin la referencia)")
    if kind == "llamada":
        if actor == "analista":
            return _box(actor, "Qwen3-1.7B lee el enunciado y escribe los requisitos…")
        if actor == "formulador" and stage == "formulador_plan":
            return _box(actor, f"paso 1 · plan de ecuaciones {BASE}")
        if actor == "formulador":
            badge = TUNED if e.get("adapter_on") else BASE
            return _box(actor, f"paso 2 · redacta la formulación {badge}")
        if actor == "verificador":
            return _box(actor, "revisa el borrador contra los requisitos del Analista…")
        return None
    if kind == "respuesta":
        if actor == "analista" and out.get("thinking"):
            cut = " (cortado por el tope)" if out.get("forced_stop") else ""
            return _box(actor, f"razonó {out.get('thinking_tokens')} tokens{cut}",
                        f'<details><summary style="cursor:pointer;color:#5b6770">ver razonamiento</summary>'
                        f'{_pre(out["thinking"][:4000])}</details>')
        if actor == "formulador" and out.get("stage") == "formulador_plan":
            return _box(actor, "plan escrito por el modelo base", _pre(out.get("raw", "")))
        return None
    if kind == "decision":
        art = out.get("artifact") or {}
        decision = e.get("decision")
        if actor == "analista" and decision == "deliver":
            reqs = (art.get("spec") or {}).get("requirements") or []
            items = "".join(f"<li><b>{_esc(r.get('id'))}</b> ({_esc(r.get('kind'))}): {_esc(r.get('text'))}</li>"
                            for r in reqs)
            return _box(actor, f"→ Formulador: {len(reqs)} requisitos (ProblemSpec)",
                        f'<ul style="margin:4px 0 0 18px;padding:0">{items}</ul>')
        if actor == "analista":
            return _box(actor, f"pide releer: {_esc(art.get('reason', ''))}")
        if actor == "formulador" and decision == "formulate":
            return _box(actor, "→ Verificador: borrador de formulación", _pre((art.get("draft") or {}).get("raw_text", "")))
        if actor == "formulador":
            return _box(actor, f"→ Analista: aclaración · {_esc(art.get('question', ''))}")
        if actor == "verificador":
            inner = art.get("decision") or {}
            action = inner.get("action") or decision
            if decision == "audit":
                return _box(actor, "pide la auditoría automática del modelo (audit_model)")
            if action in ("accept", "aceptar"):
                return _box(actor, '<span style="color:#1F7A5A;font-weight:700">acepta la formulación ✓</span>')
            issues = inner.get("issues") or []
            items = "".join(f"<li>{_esc(i.get('description'))}</li>" for i in issues[:5])
            return _box(actor, f"→ Formulador: pide revisar ({len(issues)} observaciones)",
                        f'<ul style="margin:4px 0 0 18px;padding:0">{items}</ul>')
        return None
    if kind == "herramienta":
        findings = [f for f in out.get("findings") or [] if f.get("status") == "hallazgo"]
        items = "".join(f"<li>{_esc(f.get('check'))}: {_esc(f.get('message'))}</li>" for f in findings[:4])
        return _box(actor, f"{len(findings)} hallazgos", f'<ul style="margin:4px 0 0 18px;padding:0">{items}</ul>')
    if kind == "fallo_formato":
        hint = {"analista": "el JSON del análisis no cumple el esquema (campos vacíos o faltantes)",
                "formulador": "la formulación no trae los encabezados del formato de la Entrega 2",
                "verificador": "la respuesta no trae una ACCION válida"}.get(actor, "respuesta con formato inválido")
        detail = str(out.get("error", "")).splitlines()[0][:140]
        return _box(actor, f'<span style="color:#b42318">formato inválido: {hint}</span>',
                    f'<div style="color:#5b6770;font-size:12px">{_esc(detail)}</div>')
    if kind == "reintento":
        return _box(actor, "reintenta con el aviso de formato")
    if kind == "presupuesto_agotado":
        return _box(actor, f'<span style="color:#b42318">se agotó el presupuesto ({_esc(out.get("budget", ""))})</span>')
    if kind == "fin":
        return _box(actor, f"fin · estado <b>{_esc(out.get('status'))}</b> · {out.get('tokens_total')} tokens · "
                           f"{(out.get('latency_ms_total') or 0) / 1000:.0f} s")
    return None


def _reader(stream, lines: queue.Queue) -> None:
    for line in stream:
        lines.put(line.rstrip("\n"))
    lines.put(None)


def _noise(line: str) -> bool:
    return not line.strip() or "%|" in line or "it/s]" in line or "Warning" in line


def _html_display():
    from IPython.display import HTML, display
    return lambda markup: display(HTML(markup))


def _seguir(trace_root: Path, done, show_html, poll: float) -> None:
    """Muestra cada evento nuevo de las trazas bajo `trace_root` hasta que done() sea verdadero."""
    trace_root = Path(trace_root)
    offsets = {p: p.stat().st_size for p in trace_root.rglob("*.jsonl")} if trace_root.exists() else {}
    while True:
        finished = done()
        for path in sorted(trace_root.rglob("*.jsonl")) if trace_root.exists() else []:
            with path.open("rb") as stream:
                stream.seek(offsets.get(path, 0))
                chunk = stream.read()
            complete = chunk[: chunk.rfind(b"\n") + 1]
            offsets[path] = offsets.get(path, 0) + len(complete)
            for raw in complete.decode("utf-8").splitlines():
                if raw.strip():
                    markup = card(json.loads(raw))
                    if markup:
                        show_html(markup)
        if finished:
            return
        time.sleep(poll)


def correr_en_vivo(cmd: list, cwd: Path, trace_root: Path, *, show_html=None, show_text=print, poll: float = 1.0) -> int:
    """Lanza `cmd` en un subproceso y muestra cada mensaje nuevo de sus trazas. Devuelve el código de salida."""
    show_html = show_html or _html_display()
    proc = subprocess.Popen([str(c) for c in cmd], cwd=str(cwd), stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                            errors="replace", bufsize=1)
    lines: queue.Queue = queue.Queue()
    threading.Thread(target=_reader, args=(proc.stdout, lines), daemon=True).start()
    state = {"eof": False}

    def done():
        while True:
            try:
                line = lines.get_nowait()
            except queue.Empty:
                break
            if line is None:
                state["eof"] = True
            elif not _noise(line):
                show_text(line)
        return state["eof"] and proc.poll() is not None

    _seguir(trace_root, done, show_html, poll)
    proc.stdout.close()
    return proc.returncode


def correr_funcion_en_vivo(fn, trace_root: Path, *, show_html=None, poll: float = 1.0):
    """Ejecuta fn() en un hilo (con los modelos ya cargados) y muestra sus mensajes en vivo."""
    show_html = show_html or _html_display()
    result: dict = {}

    def target():
        try:
            result["value"] = fn()
        except BaseException as error:  # se relanza en el hilo principal
            result["error"] = error

    worker = threading.Thread(target=target, daemon=True)
    worker.start()
    _seguir(trace_root, lambda: not worker.is_alive(), show_html, poll)
    if "error" in result:
        raise result["error"]
    return result.get("value")


def entregas_previas() -> dict:
    """Respuestas archivadas del caso oftalmológico (Entregas 1 y 2) y la referencia."""
    rows = {}
    for label, name in (("Entrega 1 · prompt directo", "baseline_respuestas_fom5.csv"),
                        ("Entrega 2 · QLoRA solo, una llamada", "qlora_respuestas_fom5.csv")):
        with (REPO / "Deliverable 2/output" / name).open(encoding="utf-8-sig", newline="") as stream:
            row = next(r for r in csv.DictReader(stream) if r["id"] == "diagnostic_oftalmo")
        rows[label] = (row["candidate"], f"FOM-5 v2: {float(row['score_fom5_v2']):.2f}/5 (archivado)")
    gold = json.loads((REPO / "Deliverable 3/data/diagnostic_oftalmo_gold.json").read_text(encoding="utf-8"))
    rows["Referencia (se abre después de generar)"] = (gold["reference_model"], "formulación esperada")
    return rows


def final_de(folder: Path) -> tuple[str, str]:
    rows = [json.loads(l) for l in (Path(folder) / "outputs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    row = rows[-1]
    return row["final_text"], f"estado {row['status']} · {row['latency_ms_total'] / 1000:.0f} s"


def contraste_html(columns: dict) -> str:
    """columns: {título: (texto, nota)} → tarjetas lado a lado."""
    palette = ["#5b6770", "#2C6AA0", "#8c959f", "#E08A2C", "#1F7A5A"]
    cards = ""
    for i, (title, (text, note)) in enumerate(columns.items()):
        color = palette[i % len(palette)]
        cards += (f'<div style="flex:1;min-width:260px;border:2px solid {color};border-radius:8px;padding:8px 10px;'
                  f'background:#fff;color:#1b1f23"><b style="color:{color}">{_esc(title)}</b>'
                  f'<div style="color:#5b6770;font-size:12px">{_esc(note)}</div>{_pre(text)}</div>')
    return f'<div style="display:flex;flex-wrap:wrap;gap:10px;font-family:system-ui,Arial,sans-serif;font-size:13px">{cards}</div>'
