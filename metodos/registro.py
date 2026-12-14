"""Registro único de algoritmos disponibles en NumLab."""
from metodos.biseccion import biseccion
from metodos.numericos import (
    ajuste_exponencial, ajuste_lineal, analizar_error, convertir_base, diferencias_divididas,
    falsa_posicion, interpolacion_lagrange, newton_raphson, secante, taylor,
    gauss_pivoteo, redondear_significativas,
    sistema_no_lineal,
)

METODOS = {
    "Bisección": {"funcion": biseccion, "campos": ("expresion", "a", "b", "tolerancia")},
    "Newton-Raphson": {"funcion": newton_raphson, "campos": ("expresion", "x0", "tolerancia")},
    "Secante": {"funcion": secante, "campos": ("expresion", "x0", "x1", "tolerancia")},
    "Falsa posición": {"funcion": falsa_posicion, "campos": ("expresion", "a", "b", "tolerancia")},
    "Taylor/Maclaurin": {"funcion": taylor, "campos": ("expresion", "centro", "grado", "punto")},
    "Interpolación de Lagrange": {"funcion": interpolacion_lagrange, "campos": ("datos",)},
    "Diferencias divididas de Newton": {"funcion": diferencias_divididas, "campos": ("datos",)},
    "Ajuste lineal (mínimos cuadrados)": {"funcion": ajuste_lineal, "campos": ("datos",)},
    "Ajuste exponencial": {"funcion": ajuste_exponencial, "campos": ("datos",)},
    "Conversión de bases": {"funcion": convertir_base, "campos": ("valor", "base_origen", "base_destino")},
    "Análisis de error": {"funcion": analizar_error, "campos": ("exacto", "aproximado")},
    "Redondeo y truncamiento": {"funcion": redondear_significativas, "campos": ("valor", "cifras", "modo")},
    "Sistema lineal (Gauss con pivoteo)": {"funcion": gauss_pivoteo, "campos": ("matriz", "vector")},
    "Sistema no lineal (Newton)": {"funcion": sistema_no_lineal, "campos": ("ecuaciones", "iniciales", "tolerancia", "max_iteraciones")},
}
