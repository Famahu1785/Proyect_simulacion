"""Superficies 3D locales con Plotly."""
import numpy as np
import plotly.graph_objects as go
import ast
import sympy as sp

from utilidades.expresiones import FUNCIONES, normalizar_expresion, obtener_unidad_angular


def _parsear(nodo, locales):
    if isinstance(nodo, ast.Constant) and type(nodo.value) in (int, float):
        return sp.sympify(nodo.value)
    if isinstance(nodo, ast.Name) and nodo.id in locales:
        return locales[nodo.id]
    if isinstance(nodo, ast.UnaryOp) and isinstance(nodo.op, (ast.UAdd, ast.USub)):
        valor = _parsear(nodo.operand, locales)
        return valor if isinstance(nodo.op, ast.UAdd) else -valor
    if isinstance(nodo, ast.BinOp) and isinstance(nodo.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)):
        a, b = _parsear(nodo.left, locales), _parsear(nodo.right, locales)
        if isinstance(nodo.op, ast.Pow) and b.is_number and abs(float(b)) > 100:
            raise ValueError("Exponente demasiado grande para una superficie 3D.")
        return {ast.Add: lambda: a+b, ast.Sub: lambda: a-b, ast.Mult: lambda: a*b,
                ast.Div: lambda: a/b, ast.Pow: lambda: a**b}[type(nodo.op)]()
    if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id in FUNCIONES and len(nodo.args) == 1 and not nodo.keywords:
        nombre=nodo.func.id
        arg=_parsear(nodo.args[0], locales)
        if obtener_unidad_angular()=="Grados" and nombre in ("sin","sen","cos","tan"):
            arg=arg*sp.pi/180
        valor=FUNCIONES[nombre](arg)
        if obtener_unidad_angular()=="Grados" and nombre in ("asin","acos","atan"):
            valor=valor*180/sp.pi
        return valor
    raise ValueError("La expresión contiene elementos no permitidos.")


def graficar_superficie(expresion, x_min=-5, x_max=5, y_min=-5, y_max=5, muestras=70):
    texto = normalizar_expresion(expresion)
    if len(texto) > 300 or muestras < 10 or muestras > 150 or not all(map(np.isfinite, [x_min,x_max,y_min,y_max])) or x_min >= x_max or y_min >= y_max or max(abs(x_min),abs(x_max),abs(y_min),abs(y_max)) > 1_000_000:
        raise ValueError("Expresión o resolución fuera de los límites permitidos.")
    sx, sy = sp.symbols("x y", real=True)
    locales = {**FUNCIONES, "x": sx, "y": sy, "pi": sp.pi, "e": sp.E}
    try:
        arbol = ast.parse(texto, mode="eval")
        if sum(1 for _ in ast.walk(arbol)) > 100:
            raise ValueError("La expresión tiene demasiadas operaciones.")
        expr = _parsear(arbol.body, locales)
    except (SyntaxError, TypeError, ZeroDivisionError) as exc:
        raise ValueError("No se pudo interpretar z=f(x,y).") from exc
    if expr.free_symbols - {sx, sy}:
        raise ValueError("Usa únicamente x, y y funciones matemáticas admitidas.")
    fn = sp.lambdify((sx, sy), expr, modules=["numpy"])
    X, Y = np.meshgrid(np.linspace(float(x_min), float(x_max), muestras), np.linspace(float(y_min), float(y_max), muestras))
    with np.errstate(all="ignore"):
        Z = np.asarray(fn(X, Y), dtype=float)
    if Z.ndim == 0:
        Z = np.full_like(X, float(Z))
    if Z.shape != X.shape:
        Z = np.broadcast_to(Z, X.shape)
    Z = np.where(np.isfinite(Z), Z, np.nan)
    fig = go.Figure(data=[go.Surface(x=X, y=Y, z=Z, colorscale="Viridis", connectgaps=False)])
    fig.update_layout(title=f"z = {sp.sstr(expr)}", scene={"xaxis_title": "x", "yaxis_title": "y", "zaxis_title": "z"}, height=600)
    return fig
