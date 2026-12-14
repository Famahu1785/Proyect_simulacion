"""Métodos numéricos educativos con validación y tablas reproducibles."""
from __future__ import annotations

import math
import ast
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
from typing import Callable

import numpy as np
import sympy as sp

from utilidades.expresiones import crear_funcion, interpretar_expresion, normalizar_expresion, FUNCIONES, x, validar_continuidad_intervalo


def _validar_tolerancia(tol: float, max_iter: int) -> tuple[float, int]:
    tol, max_iter = float(tol), int(max_iter)
    if not math.isfinite(tol) or tol <= 0:
        raise ValueError("La tolerancia debe ser positiva y finita.")
    if not 1 <= max_iter <= 10000:
        raise ValueError("El máximo de iteraciones debe estar entre 1 y 10000.")
    return tol, max_iter


def _f(funcion: Callable, valor: float) -> float:
    try:
        y = float(funcion(valor))
    except (ValueError, TypeError, OverflowError, ZeroDivisionError) as exc:
        raise ValueError(f"La función no está definida en x={valor:g}.") from exc
    if not math.isfinite(y):
        raise ValueError(f"La función no tiene valor finito en x={valor:g}.")
    return y


def _raiz(expresion, a, b, tol=1e-8, max_iter=1000, metodo="biseccion", x0=None, x1=None):
    tol, max_iter = _validar_tolerancia(tol, max_iter)
    a, b = float(a), float(b)
    if not math.isfinite(a) or not math.isfinite(b):
        raise ValueError("Los datos deben ser finitos.")
    simb, f = crear_funcion(expresion)
    tabla = []
    if metodo in ("biseccion", "falsa_posicion"):
        if a >= b:
            raise ValueError("El límite izquierdo debe ser menor que el derecho.")
        fa, fb = _f(f, a), _f(f, b)
        if fa == 0 or fb == 0:
            raiz = a if fa == 0 else b
            return {"metodo": metodo, "funcion": str(simb), "raiz": raiz, "iteraciones": 0, "convergencia": True, "cota_error": 0.0 if metodo == "biseccion" else None, "error_aproximado": 0.0 if metodo != "biseccion" else None, "tabla": tabla}
        if fa * fb > 0:
            raise ValueError("El intervalo debe encerrar un cambio de signo.")
        if metodo in ("biseccion", "falsa_posicion"):
            validar_continuidad_intervalo(simb, a, b)
        anterior = None
        for n in range(1, max_iter + 1):
            p = (a + b) / 2 if metodo == "biseccion" else (a * fb - b * fa) / (fb - fa)
            fp = _f(f, p)
            cota = (b - a) / 2 if metodo == "biseccion" else None
            error_aprox = abs(p - anterior) if anterior is not None else None
            fila={"n": n, "a": a, "b": b, "p": p, "f(p)": fp}
            fila["cota_error"] = cota if metodo == "biseccion" else None
            fila["error_aproximado"] = error_aprox
            tabla.append(fila)
            cumple_cota = metodo == "biseccion" and cota <= tol
            cumple_error = metodo == "falsa_posicion" and error_aprox is not None and error_aprox <= tol
            if fp == 0 or cumple_cota or cumple_error or (metodo == "falsa_posicion" and abs(fp) <= tol):
                return {"metodo": metodo, "funcion": str(simb), "raiz": p, "iteraciones": n, "convergencia": True, "cota_error": 0.0 if metodo == "biseccion" and fp == 0 else cota, "error_aproximado": error_aprox, "tabla": tabla}
            if fa * fp < 0:
                b, fb = p, fp
            else:
                a, fa = p, fp
            anterior = p
        return {"metodo": metodo, "funcion": str(simb), "raiz": tabla[-1]["p"], "iteraciones": max_iter, "convergencia": False, "cota_error": tabla[-1]["cota_error"], "error_aproximado": tabla[-1]["error_aproximado"], "tabla": tabla}

    actual = float(x0 if x0 is not None else a)
    anterior = float(x1 if x1 is not None else b)
    derivada = sp.lambdify(x, sp.diff(simb, x), modules=["math"])
    for n in range(1, max_iter + 1):
        fx = _f(f, actual)
        if metodo == "newton":
            dfx = _f(derivada, actual)
            if abs(dfx) <= 1e-15:
                raise ValueError("La derivada es cero; Newton no puede continuar.")
            siguiente = actual - fx / dfx
        else:
            fa, fb = _f(f, actual), _f(f, anterior)
            if abs(fa - fb) <= 1e-15:
                raise ValueError("Las evaluaciones son iguales; la secante no puede continuar.")
            siguiente = actual - fa * (actual - anterior) / (fa - fb)
        error = abs(siguiente - actual)
        fn = _f(f, siguiente)
        tabla.append({"n": n, "x_n": actual, "f(x_n)": fx, "x_siguiente": siguiente, "f(x_siguiente)": fn, "error": error})
        if abs(fn) <= tol or error <= tol:
            return {"metodo": metodo, "funcion": str(simb), "raiz": siguiente, "iteraciones": n, "convergencia": True, "cota_error": None, "error_aproximado": error, "tabla": tabla}
        anterior, actual = actual, siguiente
    return {"metodo": metodo, "funcion": str(simb), "raiz": actual, "iteraciones": max_iter, "convergencia": False, "cota_error": None, "error_aproximado": tabla[-1]["error"], "tabla": tabla}


def newton_raphson(expresion, x0, tolerancia=1e-8, max_iteraciones=100):
    return _raiz(expresion, x0, x0, tolerancia, max_iteraciones, "newton", x0=x0)


def secante(expresion, x0, x1, tolerancia=1e-8, max_iteraciones=100):
    return _raiz(expresion, x0, x1, tolerancia, max_iteraciones, "secante", x0=x0, x1=x1)


def falsa_posicion(expresion, a, b, tolerancia=1e-8, max_iteraciones=1000):
    return _raiz(expresion, a, b, tolerancia, max_iteraciones, "falsa_posicion")


def taylor(expresion, centro=0, grado=5, punto=None):
    grado = int(grado)
    if not 0 <= grado <= 30:
        raise ValueError("El grado debe estar entre 0 y 30.")
    simbolica = interpretar_expresion(expresion)
    centro = float(centro)
    polinomio = sp.series(simbolica, x, centro, grado + 1).removeO().expand()
    destino = centro if punto is None else float(punto)
    return {"funcion": str(simbolica), "centro": centro, "grado": grado, "polinomio": polinomio, "latex": sp.latex(polinomio), "valor_aproximado": float(polinomio.subs(x, destino)), "punto": destino, "derivadas": [sp.diff(simbolica, x, n).subs(x, centro) for n in range(grado + 1)]}


def interpolacion_lagrange(datos):
    xs, ys = _validar_puntos(datos)
    X = x
    p = sp.interpolate(list(zip(xs, ys)), X).expand()
    return {"polinomio": p, "latex": sp.latex(p), "grado": sp.degree(p, X), "tabla": [{"x": a, "y": b} for a, b in zip(xs, ys)]}


def diferencias_divididas(datos):
    xs, ys = _validar_puntos(datos)
    n = len(xs)
    tabla = [[None] * n for _ in range(n)]
    for i, yv in enumerate(ys):
        tabla[i][0] = yv
    for j in range(1, n):
        for i in range(n - j):
            tabla[i][j] = (tabla[i + 1][j - 1] - tabla[i][j - 1]) / (xs[i + j] - xs[i])
    X = x
    p = sp.Float(tabla[0][0])
    producto = 1
    for j in range(1, n):
        producto *= X - xs[j - 1]
        p += sp.Float(tabla[0][j]) * producto
    return {"polinomio": sp.expand(p), "latex": sp.latex(sp.expand(p)), "coeficientes": [tabla[0][j] for j in range(n)], "tabla": tabla}


def _validar_puntos(datos):
    try:
        xs, ys = [list(map(float, valores)) for valores in zip(*datos)]
    except (TypeError, ValueError):
        raise ValueError("Ingresa pares numéricos (x, y).")
    if len(xs) < 2 or len(xs) > 500 or len(xs) != len(set(xs)) or not all(map(math.isfinite, xs + ys)):
        raise ValueError("Se requieren al menos dos puntos finitos con abscisas distintas.")
    return xs, ys


def ajuste_lineal(datos):
    xs, ys = _validar_puntos(datos)
    A = np.column_stack((np.ones(len(xs)), xs))
    coef, residuals, rango, _ = np.linalg.lstsq(A, ys, rcond=None)
    pred = A @ coef
    ss_res = float(np.sum((np.array(ys) - pred) ** 2))
    ss_tot = float(np.sum((np.array(ys) - np.mean(ys)) ** 2))
    normal_A = [[len(xs), sum(xs)], [sum(xs), sum(v*v for v in xs)]]
    normal_b = [sum(ys), sum(a*b for a,b in zip(xs,ys))]
    # The displayed pedagogical route solves the normal equations; lstsq on X is the stable check.
    normal_solution = gauss_pivoteo(normal_A, normal_b)
    return {"intercepto": float(coef[0]), "pendiente": float(coef[1]), "modelo": f"y = {coef[0]:.8g} + {coef[1]:.8g}x", "r2": None if ss_tot == 0 else 1 - ss_res / ss_tot, "predicciones": pred.tolist(), "residuo_cuadrado": ss_res, "ecuaciones_normales": normal_A, "terminos_independientes": normal_b, "solucion_ecuaciones_normales": normal_solution["solucion"], "pasos_gauss": normal_solution["pasos"], "tabla_datos":[{"x":v,"y":y,"prediccion":p,"residuo":y-p} for v,y,p in zip(xs,ys,pred)], "sumatorias": {"n":len(xs), "sum_x":sum(xs), "sum_y":sum(ys), "sum_x2":sum(v*v for v in xs), "sum_xy":sum(a*b for a,b in zip(xs,ys)), "residuos":(np.array(ys)-pred).tolist(), "mse": ss_res/len(xs), "rmse": math.sqrt(ss_res/len(xs))}}


def ajuste_exponencial(datos):
    xs, ys = _validar_puntos(datos)
    if any(y <= 0 for y in ys):
        raise ValueError("El ajuste exponencial y=a·e^(bx) requiere valores y positivos.")
    lineal = ajuste_lineal(list(zip(xs, map(math.log, ys))))
    a, b = math.exp(lineal["intercepto"]), lineal["pendiente"]
    pred = [a * math.exp(b * v) for v in xs]
    ssres = sum((u-v)**2 for u,v in zip(ys,pred))
    sstot = sum((v-sum(ys)/len(ys))**2 for v in ys)
    log_data = [(v, math.log(y)) for v,y in zip(xs,ys)]
    log_res=[math.log(y)-math.log(p) for y,p in zip(ys,pred)]
    return {"a": a, "b": b, "r2": None if sstot == 0 else 1-ssres/sstot, "r2_log":lineal["r2"], "predicciones": pred, "residuo_cuadrado": ssres, "mse": ssres/len(xs), "rmse":math.sqrt(ssres/len(xs)), "residuo_cuadrado_log":sum(e*e for e in log_res), "modelo": f"{a:.8g}·e^({b:.8g}x)", "tabla_datos":[{"x":v,"y":y,"prediccion":p,"residuo":y-p} for v,y,p in zip(xs,ys,pred)], "tabla_transformada": [{"x":v,"y":y,"ln_y":math.log(y)} for v,y in zip(xs,ys)], "sumatorias_log": lineal["sumatorias"], "pasos_gauss": lineal["pasos_gauss"], "ecuaciones_normales": lineal["ecuaciones_normales"], "terminos_independientes": lineal["terminos_independientes"]}


def convertir_base(valor, base_origen, base_destino):
    if not 2 <= int(base_origen) <= 36 or not 2 <= int(base_destino) <= 36:
        raise ValueError("Las bases deben estar entre 2 y 36.")
    numero = int(str(valor), int(base_origen))
    alfabeto = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if numero == 0:
        return "0"
    signo = "-" if numero < 0 else ""
    numero = abs(numero)
    digitos = ""
    while numero:
        numero, residuo = divmod(numero, int(base_destino))
        digitos = alfabeto[residuo] + digitos
    return signo + digitos


def analizar_error(exacto, aproximado):
    exacto, aproximado = float(exacto), float(aproximado)
    if not math.isfinite(exacto) or not math.isfinite(aproximado):
        raise ValueError("Los valores deben ser finitos.")
    absoluto = abs(exacto-aproximado)
    relativo = absoluto/abs(exacto) if exacto else None
    return {"exacto": exacto, "aproximado": aproximado, "error_absoluto": absoluto,
            "error_relativo": relativo, "error_porcentual": 100*relativo if relativo is not None else None,
            "nota": "El error relativo no se define cuando el valor exacto es cero."}


def redondear_significativas(valor, cifras=6, modo="redondeo"):
    valor, cifras = float(valor), int(cifras)
    if not math.isfinite(valor) or not 1 <= cifras <= 15:
        raise ValueError("El número debe ser finito y las cifras estar entre 1 y 15.")
    if valor == 0:
        return {"valor_original": valor, "resultado": 0.0, "modo": modo, "cifras": cifras}
    escala = cifras - 1 - math.floor(math.log10(abs(valor)))
    if modo not in ("truncamiento", "redondeo"):
        raise ValueError("El modo debe ser truncamiento o redondeo.")
    d = Decimal(str(valor)).scaleb(escala)
    integral = d.to_integral_value(rounding=ROUND_DOWN if modo == "truncamiento" else ROUND_HALF_UP)
    resultado = float(integral.scaleb(-escala))
    return {"valor_original": valor, "resultado": resultado, "modo": modo, "cifras": cifras,
            "error_absoluto": abs(valor-resultado)}


def gauss_pivoteo(matriz, vector):
    """Eliminación gaussiana con pivoteo parcial y registro de operaciones."""
    A = np.asarray(matriz, dtype=float)
    b = np.asarray(vector, dtype=float).reshape(-1)
    if A.ndim != 2 or A.shape[0] != A.shape[1] or A.shape[0] != b.size or A.shape[0] > 100:
        raise ValueError("A debe ser cuadrada y tener la misma cantidad de filas que b.")
    if not np.isfinite(A).all() or not np.isfinite(b).all():
        raise ValueError("La matriz y el vector deben contener números finitos.")
    n = len(b)
    aug = np.column_stack((A,b))
    pasos=[]
    for k in range(n):
        pivote = k + int(np.argmax(np.abs(aug[k:,k])))
        if abs(aug[pivote,k]) <= np.finfo(float).eps*max(1.0,np.linalg.norm(A,ord=np.inf)):
            raise ValueError("El sistema es singular o numéricamente mal condicionado.")
        if pivote != k:
            aug[[k,pivote]] = aug[[pivote,k]]
            pasos.append({"operacion": f"Intercambiar F{k+1} ↔ F{pivote+1}", "matriz": aug.tolist()})
        for i in range(k+1,n):
            factor=aug[i,k]/aug[k,k]
            aug[i,k:]-=factor*aug[k,k:]
            pasos.append({"operacion": f"F{i+1} ← F{i+1} − ({factor:.8g})F{k+1}", "matriz": aug.tolist()})
    sol=np.zeros(n)
    for i in range(n-1,-1,-1):
        sol[i]=(aug[i,-1]-np.dot(aug[i,i+1:n],sol[i+1:n]))/aug[i,i]
    referencia=np.linalg.lstsq(A,b,rcond=None)[0]
    return {"solucion": sol.tolist(), "matriz_aumentada": aug.tolist(), "pasos": pasos,
            "residuo": float(np.linalg.norm(A@sol-b)), "verificacion_lstsq": referencia.tolist()}


def sistema_no_lineal(expresiones, iniciales, tolerancia=1e-9, max_iteraciones=50):
    """Newton multivariable con jacobiano simbólico y búsqueda amortiguada."""
    tol, max_iter = _validar_tolerancia(tolerancia, max_iteraciones)
    nombres = ("x", "y", "z", "w", "u", "v")
    if len(expresiones) > len(nombres):
        raise ValueError("Se admiten hasta seis incógnitas.")
    simbolos = sp.symbols(" ".join(nombres[:len(expresiones)]), real=True)
    if len(simbolos) < 2 or len(simbolos) != len(expresiones) or len(iniciales) != len(simbolos):
        raise ValueError("El sistema debe tener igual número de ecuaciones, variables e iniciales (mínimo 2).")
    entorno = dict(zip(nombres, simbolos))
    entorno.update({"pi": sp.pi, "e": sp.E})
    entorno.update(FUNCIONES)
    def parse(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return sp.sympify(n.value)
        if isinstance(n, ast.Name) and n.id in entorno:
            return entorno[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.UAdd, ast.USub)):
            value = parse(n.operand)
            return value if isinstance(n.op, ast.UAdd) else -value
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)):
            left, right = parse(n.left), parse(n.right)
            if isinstance(n.op, ast.Pow) and right.is_number and abs(float(right)) > 100:
                raise ValueError("Exponente demasiado grande.")
            return {ast.Add: lambda: left+right, ast.Sub: lambda: left-right, ast.Mult: lambda: left*right, ast.Div: lambda: left/right, ast.Pow: lambda: left**right}[type(n.op)]()
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in FUNCIONES and len(n.args)==1 and not n.keywords:
            return FUNCIONES[n.func.id](parse(n.args[0]))
        raise ValueError("Expresión del sistema contiene elementos no permitidos.")
    funcs=[]
    for texto in expresiones:
        texto=normalizar_expresion(str(texto))
        if len(texto)>300:
            raise ValueError("Cada expresión del sistema debe tener 300 caracteres o menos.")
        arbol=ast.parse(texto,mode="eval")
        if sum(1 for _ in ast.walk(arbol))>200:
            raise ValueError("La expresión contiene demasiadas operaciones.")
        funcs.append(parse(arbol.body))
    J = sp.Matrix(funcs).jacobian(simbolos)
    fv = sp.lambdify((simbolos,), sp.Matrix(funcs), modules="numpy")
    jv = sp.lambdify((simbolos,), J, modules="numpy")
    vec = np.asarray(iniciales, dtype=float)
    rows = []
    for i in range(1, max_iter + 1):
        F = np.asarray(fv(tuple(vec)), dtype=float).reshape(-1)
        jac = np.asarray(jv(tuple(vec)), dtype=float)
        delta, *_ = np.linalg.lstsq(jac, -F, rcond=None)
        nuevo = vec + delta
        error = float(np.linalg.norm(delta, ord=2))
        rows.append({"n": i, "aproximacion": nuevo.tolist(), "norma_residuo": float(np.linalg.norm(F)), "error": error})
        vec = nuevo
        if error <= tol and np.linalg.norm(np.asarray(fv(tuple(vec)), dtype=float)) <= math.sqrt(tol):
            return {"solucion": vec.tolist(), "convergencia": True, "iteraciones": i, "tabla": rows}
    return {"solucion": vec.tolist(), "convergencia": False, "iteraciones": max_iter, "tabla": rows}
