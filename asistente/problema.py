"""Representación intermedia tipada de una consulta matemática."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class DatoMatematico:
    nombre: str
    simbolo: str
    valor: float
    unidad: str | None = None
    procedencia: str = "explícito"
    validacion: str = "válido"
    texto_origen: str | None = None


@dataclass
class ProblemaMatematico:
    consulta_original: str
    intencion: str = "resolver_problema"
    tema: str = "ecuaciones_no_lineales"
    metodo: str | None = None
    modelo: str | None = None
    ecuacion_original: str | None = None
    incognita: str | None = None
    datos: dict[str, DatoMatematico] = field(default_factory=dict)
    tolerancia: float | None = None
    intervalo: tuple[float,float] | None = None
    solicitudes: list[str] = field(default_factory=list)
    supuestos: list[str] = field(default_factory=list)
    faltantes: list[str] = field(default_factory=list)
    ambiguos: list[str] = field(default_factory=list)
    funcion_residual: str | None = None
    explicacion_intervalo: str | None = None
    interpretacion: str | None = None
    resultado: dict[str,Any] | None = None
    conocimiento_ids: list[str] = field(default_factory=list)

    def a_dict(self):
        result=asdict(self)
        if self.intervalo is not None:
            result["intervalo"]=list(self.intervalo)
        return result
