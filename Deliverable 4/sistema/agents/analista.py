"""Analista: lee el enunciado y entrega un ProblemSpec o pide releer los datos.

El módulo también define las piezas que comparte con el Formulador: el
protocolo del LLM, el registro de llamadas y la carga de prompts versionados.
Los textos de prompt viven en ``prompts/``; aquí solo se rellenan plantillas.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from string import Template
from typing import Any, Optional, Protocol

from pydantic import BaseModel, ValidationError

from schemas import (
    AnalystOutput,
    DataItem,
    DecisionSpec,
    Evidence,
    ObjectiveSpec,
    ProblemSpec,
    Requirement,
    SetSpec,
)
from tools.extract_data_spans import Span, localizar_cita

PROMPTS_DIR = Path(__file__).resolve().parents[1] / "prompts"
DEFAULT_PROMPT = PROMPTS_DIR / "analista_v4.md"


class LLM(Protocol):
    """Interfaz que model.py ofrece a los agentes; prompt es el mensaje user."""

    def generate(self, prompt: str, adapter_on: bool) -> str: ...


@dataclass
class LLMCall:
    prompt_version: str
    prompt: str
    adapter_on: bool
    raw: str


@dataclass
class AgentStep:
    """Salida validada y llamadas que el orquestador convierte en TraceEvent."""

    output: Any
    calls: list[LLMCall] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class AgentFormatError(Exception):
    """La salida del modelo no cumple el contrato; el orquestador decide reintentar.

    ``raw`` es la última respuesta; ``calls`` y ``warnings`` conservan todas las
    llamadas y avisos del paso, para que la traza no pierda las anteriores.
    """

    def __init__(self, message: str, *, raw: str, prompt_version: str,
                 calls: Optional[list[LLMCall]] = None, warnings: Optional[list[str]] = None):
        super().__init__(message)
        self.raw = raw
        self.prompt_version = prompt_version
        self.calls = list(calls or [])
        self.warnings = list(warnings or [])


# ---------------------------------------------------------------- prompts

_SECTION = re.compile(r"^<!--\s*seccion:\s*(\w+)\s*-->\s*$", re.MULTILINE)


def load_prompt(path: Path) -> tuple[str, dict[str, Template]]:
    """Devuelve la versión (nombre del archivo) y sus secciones.

    El texto anterior a la primera marca es documentación y no se envía.
    """
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    parts = _SECTION.split(text)
    sections = {
        name: Template(body.strip("\n"))
        for name, body in zip(parts[1::2], parts[2::2])
    }
    if not sections:
        raise ValueError(f"{path.name} no tiene secciones")
    return path.stem, sections


def render(template: Template, **values: str) -> str:
    """Rellena la plantilla; los bloques vacíos no dejan líneas en blanco repetidas."""
    return re.sub(r"\n{3,}", "\n\n", template.substitute(**values)).strip()


# ------------------------------------------------------------------- JSON

_FENCE = re.compile(r"```(?:json)?", re.IGNORECASE)


def _balanced_object(text: str, start: int) -> Optional[str]:
    depth = 0
    in_string = escape = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start:index + 1]
    return None


def _repair(candidate: str) -> str:
    """Corrige errores frecuentes de modelos pequeños sin reinterpretar contenido."""
    repaired = candidate.replace("“", '"').replace("”", '"')
    repaired = re.sub(r",\s*([}\]])", r"\1", repaired)
    # Strings partidos en varias líneas sin coma ("a" "b"), como en Python.
    repaired = re.sub(r'"\s*\n\s*"', " ", repaired)
    # Comentarios // al final de una línea, fuera de los strings.
    repaired = re.sub(r'(?<=[,\[{])[ \t]*//[^\n]*', "", repaired)
    repaired = re.sub(r"\bTrue\b", "true", repaired)
    repaired = re.sub(r"\bFalse\b", "false", repaired)
    repaired = re.sub(r"\bNone\b", "null", repaired)
    # Barras de LaTeX como \sum o \le no son escapes JSON válidos.
    return re.sub(r'\\(?!["\\/]|u[0-9a-fA-F]{4}|[bfnrt](?![A-Za-z]))', r"\\\\", repaired)


def _salvage_truncated(text: str, start: int) -> Optional[dict]:
    """Cierra un objeto cortado por el límite de tokens en el último elemento completo de una lista.

    En el piloto T4 el Analista agotó 1800 tokens al enumerar un requisito por
    semana; los requisitos completos anteriores al corte siguen siendo válidos.
    """
    stack, cuts = [], []
    in_string = escape = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char in "{[":
            stack.append(char)
        elif char in "}]" and stack:
            stack.pop()
            if char == "}" and stack and stack[-1] == "[":
                cuts.append((index + 1, list(stack)))
    for end, open_brackets in reversed(cuts[-40:]):
        closing = "".join("]" if b == "[" else "}" for b in reversed(open_brackets))
        try:
            parsed = json.loads(_repair(text[start:end] + closing))
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed
    return None


def extraer_json(raw: str, warnings: Optional[list[str]] = None) -> dict:
    """Primer objeto JSON del texto; tolera vallas, prosa y errores menores.

    Con ``warnings``, un objeto cortado se cierra en el último elemento completo
    de una lista y se registra el aviso; sin esa lista, el corte es un error.
    """
    text = _FENCE.sub("", raw)
    for match in re.finditer(r"\{", text):
        candidate = _balanced_object(text, match.start())
        if candidate is None:
            salvaged = _salvage_truncated(text, match.start()) if warnings is not None else None
            if salvaged is not None:
                warnings.append("JSON cortado; se conservaron los elementos completos")
                return salvaged
            # Un objeto sin cerrar contiene a todos los que siguen: tomar uno
            # interno ocultaría que la salida se truncó.
            raise ValueError("JSON incompleto")
        for attempt in (candidate, _repair(candidate)):
            try:
                parsed = json.loads(attempt)
            except json.JSONDecodeError:
                continue
            if isinstance(parsed, dict):
                return parsed
    raise ValueError("no se encontró un objeto JSON")


# ------------------------------------------------------------ normalización

_ACTIONS = {"entregar": "deliver", "releer": "reread"}
_KINDS = {
    "objetivo": "objective", "restriccion": "constraint",
    "restricción": "constraint", "dominio": "domain",
}
_DOMAINS = {
    "continuo": "continua", "continuous": "continua", "real": "continua",
    "entero": "entera", "integer": "entera",
    "binario": "binaria", "binary": "binaria",
}
_SENSES = {"minimizar": "min", "minimize": "min", "maximizar": "max", "maximize": "max"}
_CHILDREN: dict[type[BaseModel], dict[str, type[BaseModel]]] = {
    ProblemSpec: {
        "sets": SetSpec, "data": DataItem, "decisions": DecisionSpec,
        "objective": ObjectiveSpec, "requirements": Requirement,
    },
}
_REQ_NUMBER = re.compile(r"^[A-Za-z]?\s*(\d+)$")


def _alias(value: Any, table: dict[str, str]) -> Any:
    return table.get(value.strip().lower(), value) if isinstance(value, str) else value


def _prune(obj: Any, model: type[BaseModel], where: str, warnings: list[str]) -> Any:
    """Quita claves que el contrato no admite y ajusta formas frecuentes."""
    if not isinstance(obj, dict):
        return obj
    children = _CHILDREN.get(model, {})
    clean = {}
    for key, value in obj.items():
        if key not in model.model_fields:
            warnings.append(f"clave descartada: {where}.{key}")
            continue
        if value is None:
            # null equivale a omitir: las listas toman su valor por defecto.
            continue
        if key == "indexed_by" and isinstance(value, str):
            value = [value]
        if key == "evidence":
            value = _evidence(value)
            if value is None:
                continue
        elif key in children:
            child = children[key]
            if isinstance(value, list):
                value = [_prune(item, child, f"{where}.{key}[{i}]", warnings)
                         for i, item in enumerate(value)]
            else:
                value = _prune(value, child, f"{where}.{key}", warnings)
        clean[key] = value
    return clean


def _evidence(value: Any) -> Optional[dict]:
    """El modelo escribe solo la cita; los offsets los calcula el código."""
    if isinstance(value, str):
        value = {"text": value}
    if not isinstance(value, dict) or not str(value.get("text") or "").strip():
        return None
    return {"text": str(value["text"])}


def _apply_aliases(spec: dict, warnings: list[str]) -> None:
    for requirement in spec.get("requirements") or []:
        if not isinstance(requirement, dict):
            continue
        requirement["kind"] = _alias(requirement.get("kind"), _KINDS)
        rid = requirement.get("id")
        if isinstance(rid, (str, int)) and not str(rid).startswith("U"):
            number = _REQ_NUMBER.match(str(rid).strip())
            if number:
                requirement["id"] = f"U{int(number.group(1))}"
                warnings.append(f"ID de requisito {rid!r} renombrado a {requirement['id']}")
    for decision in spec.get("decisions") or []:
        if isinstance(decision, dict):
            domain = _alias(decision.get("domain"), _DOMAINS)
            if isinstance(domain, str) and domain not in ("continua", "entera", "binaria"):
                # Variantes como "entero positivo" o "binaria (0/1)" conservan su tipo.
                prefix = next((v for k, v in (("entero", "entera"), ("entera", "entera"), ("binari", "binaria"),
                                              ("contin", "continua"), ("real", "continua"))
                               if domain.strip().lower().startswith(k)), None)
                if prefix:
                    warnings.append(f"dominio {domain!r} normalizado a {prefix}")
                    domain = prefix
            decision["domain"] = domain
    if isinstance(spec.get("objective"), dict):
        spec["objective"]["sense"] = _alias(spec["objective"].get("sense"), _SENSES)


def source_sentences(problem: str) -> list[str]:
    """Fragmentos literales numerados para que el modelo cite sin parafrasear."""
    return [match.group().strip() for match in
            re.finditer(r"[^.!?]+(?:[.!?](?=\s|$)|$)", problem, re.DOTALL)
            if match.group().strip()]


def _locate_evidence(spec: dict, problem: str, warnings: list[str]) -> None:
    """Fija start/end y reemplaza la cita por el texto literal encontrado."""
    def visit(obj: Any, where: str) -> None:
        if isinstance(obj, list):
            for i, item in enumerate(obj):
                visit(item, f"{where}[{i}]")
            return
        if not isinstance(obj, dict):
            return
        evidence = obj.get("evidence")
        if isinstance(evidence, dict):
            reference = re.fullmatch(r"E([1-9][0-9]*)", evidence["text"].strip())
            if reference:
                sentences = source_sentences(problem)
                index = int(reference.group(1)) - 1
                if index < len(sentences):
                    evidence["text"] = sentences[index]
            span = localizar_cita(problem, evidence["text"])
            if span is None:
                warnings.append(f"cita no encontrada en el enunciado: {where}")
            else:
                literal = problem[span[0]:span[1]]
                if literal != evidence["text"]:
                    warnings.append(f"cita normalizada al texto literal: {where}")
                obj["evidence"] = {"text": literal, "start": span[0], "end": span[1]}
        for key, value in obj.items():
            if key != "evidence":
                visit(value, f"{where}.{key}")
    visit(spec, "spec")


_LIST_FIELDS = ("sets", "data", "decisions", "requirements", "uncertainties")


# Entrega 4: campo que nombra cada elemento cuando el modelo entrega la lista como diccionario.
_KEY_FIELD = {"sets": "name", "data": "name", "decisions": "symbol", "requirements": "id"}


def _coerce_lists(spec: dict, warnings: list[str]) -> None:
    """Convierte en lista una colección entregada como diccionario.

    Qwen3-1.7B con thinking entrega a veces ``"data": {"w": {...}, "L": {...}}``. Si todos
    los valores son objetos, cada clave pasa a ser el nombre del elemento. Si el
    diccionario es un único elemento (``{"name": ..., "description": ...}``), se envuelve
    en una lista. Otras formas siguen siendo rechazadas por _check_shape.
    """
    for key in _LIST_FIELDS:
        value = spec.get(key)
        if not isinstance(value, dict) or not value:
            continue
        field = _KEY_FIELD.get(key)
        if all(isinstance(item, dict) for item in value.values()):
            items = []
            for name, item in value.items():
                item = dict(item)
                if field and not item.get(field):
                    item[field] = name
                items.append(item)
            spec[key] = items
            warnings.append(f"spec.{key} venía como diccionario; se convirtió en lista de {len(items)}")
        elif field and field in value:
            spec[key] = [value]
            warnings.append(f"spec.{key} venía como un único objeto; se envolvió en una lista")


def _check_shape(spec: dict) -> None:
    """Rechaza contenedores con el tipo equivocado antes de recorrerlos."""
    for key in _LIST_FIELDS:
        if spec.get(key) is not None and not isinstance(spec[key], list):
            raise ValueError(f"spec.{key} debe ser una lista, no {type(spec[key]).__name__}")
    if spec.get("objective") is not None and not isinstance(spec["objective"], dict):
        raise ValueError(f"spec.objective debe ser un objeto, no {type(spec['objective']).__name__}")


def _normalize(data: dict, case_id: str, problem: str, warnings: list[str]) -> dict:
    action = _alias(data.get("action"), _ACTIONS)
    spec = data.get("spec")
    if spec is None and "requirements" in data:
        # Algunos modelos aplanan el spec junto a la acción.
        spec = {key: value for key, value in data.items()
                if key in ProblemSpec.model_fields}
        warnings.append("spec aplanado en la raíz; se reagrupó")
    if action is None and isinstance(spec, dict):
        action = "deliver"
        warnings.append("falta action; se interpretó deliver porque hay spec")
    if action != "deliver":
        return {"action": action, "reason": data.get("reason")}
    if not isinstance(spec, dict):
        return {"action": action, "spec": spec}
    _coerce_lists(spec, warnings)
    _check_shape(spec)
    spec = _prune(spec, ProblemSpec, "spec", warnings)
    spec["case_id"] = case_id
    _apply_aliases(spec, warnings)
    _locate_evidence(spec, problem, warnings)
    return {"action": action, "spec": spec}


# ------------------------------------------------------------------ agente

def _format_spans(spans: list[Span]) -> str:
    lines = []
    for span in spans:
        unit = f", unidad {span.unit}" if span.unit else ""
        lines.append(f'- "{span.text}" (valor {span.value:g}{unit}): ...{span.context}...')
    return "\n".join(lines)


def compact_spec(spec: ProblemSpec) -> str:
    """El ProblemSpec como JSON de una línea, sin case_id ni offsets de evidencia."""
    def strip(obj: Any) -> Any:
        if isinstance(obj, dict):
            return {k: strip(v) for k, v in obj.items() if k not in ("case_id", "start", "end")}
        if isinstance(obj, list):
            return [strip(v) for v in obj]
        return obj
    return json.dumps(strip(spec.model_dump(exclude_none=True)), ensure_ascii=False)


def analizar(
    llm: LLM,
    case_id: str,
    problem: str,
    *,
    adapter_on: bool,
    prompt_path: Path = DEFAULT_PROMPT,
    spans: Optional[list[Span]] = None,
    question: Optional[str] = None,
    previous_spec: Optional[ProblemSpec] = None,
) -> AgentStep:
    """Una llamada al modelo. Devuelve AgentStep con un AnalystOutput.

    ``spans`` es la observación de extract_data_spans, si el Analista la pidió;
    ``question`` es la aclaración que solicitó el Formulador y exige
    ``previous_spec``, el análisis sobre el que se pregunta.
    """
    if question and previous_spec is None:
        raise ValueError("una aclaración requiere previous_spec")
    version, sections = load_prompt(prompt_path)
    spans_block = (sections["spans"].substitute(spans=_format_spans(spans))
                   if spans is not None else "")
    question_block = (sections["question"].substitute(
        question=question, previous_spec=compact_spec(previous_spec)) if question else "")
    source_lines = "\n".join(f"E{i}: {sentence}"
                             for i, sentence in enumerate(source_sentences(problem), 1))
    prompt = render(sections["user"], problem=problem, source_lines=source_lines,
                    spans_block=spans_block, question_block=question_block)
    raw = llm.generate(prompt, adapter_on)
    step = AgentStep(output=None, calls=[LLMCall(version, prompt, adapter_on, raw)])

    def fail(message: str) -> AgentFormatError:
        return AgentFormatError(message, raw=raw, prompt_version=version,
                                calls=step.calls, warnings=step.warnings)

    try:
        data = extraer_json(raw, step.warnings)
    except ValueError as error:
        raise fail(f"salida sin JSON válido: {error}") from None
    try:
        normalized = _normalize(data, case_id, problem, step.warnings)
    except ValueError as error:
        raise fail(f"AnalystOutput inválido: {error}") from None
    except (TypeError, AttributeError) as error:
        # Respaldo: una forma no prevista no debe escapar como error de programa.
        raise fail(f"AnalystOutput con estructura inesperada: {error}") from None
    if normalized["action"] == "reread" and spans is not None:
        raise fail("reread no permitido: los fragmentos ya fueron entregados")
    try:
        step.output = AnalystOutput.model_validate(normalized)
    except ValidationError as error:
        raise fail(f"AnalystOutput inválido: {error}") from None
    return step
