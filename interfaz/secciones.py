"""Páginas locales de práctica, cálculo, visualización y persistencia."""
from __future__ import annotations

import csv
import io
import json
import math
import random
import re
from pathlib import Path

import pandas as pd
import streamlit as st
import sympy as sp
import plotly.graph_objects as go
import numpy as np

from database import almacen
from database.conocimiento import buscar_conocimiento
from metodos.registro import METODOS
from metodos.numericos import convertir_base
from modelado.graficas_2d import graficar_funcion, graficar_funciones
from modelado.graficas_3d import graficar_superficie
from utilidades.expresiones import interpretar_expresion, x
from utilidades.expresiones import crear_funcion


def mostrar_biblioteca():
    st.title("Biblioteca matemática local")
    st.write("Consulta conceptos, modelos y reglas almacenados en la base de conocimiento de NumLab.")
    consulta=st.text_input("Buscar en la biblioteca",placeholder="Ej.: bisección, caída con resistencia del aire")
    tipo=st.selectbox("Tipo de contenido",["Todos","concepto","modelo","metodo","regla"])
    if consulta.strip():
        encontrados=buscar_conocimiento(consulta,tipo=None if tipo=="Todos" else tipo,limite=20)
        if not encontrados:
            st.info("No se encontraron contenidos para esa búsqueda.")
        for item in encontrados:
            with st.expander(item["titulo"]):
                st.caption(f"{item['tipo']} · {item.get('fuente') or 'NumLab'}")
                st.write(item["contenido"])
    else:
        st.info("Escribe un término para buscar en el conocimiento local.")


def _datos(texto):
    try:
        filas = list(csv.reader(io.StringIO(texto), delimiter=","))
        valores = [(float(f[0].strip()), float(f[1].strip())) for f in filas if len(f) == 2]
    except (ValueError, IndexError) as exc:
        raise ValueError("Usa una pareja x,y por línea, por ejemplo: 0,1") from exc
    if len(valores) < 2 or not all(math.isfinite(v) for fila in valores for v in fila):
        raise ValueError("Se requieren al menos dos parejas de números finitos.")
    return valores


def _datos_matriz(texto):
    try:
        return [[float(v.strip()) for v in fila.split(",")] for fila in texto.splitlines() if fila.strip()]
    except ValueError as exc:
        raise ValueError("Ingresa únicamente números separados por comas.") from exc


def mostrar_calculadora():
    st.title("🧮 Calculadora matemática y numérica")
    st.caption("Cálculo simbólico mediante SymPy y algoritmos locales de NumLab. La IA está desactivada.")
    tab_calc, tab_num = st.tabs(["Matemáticas generales", "Métodos numéricos"])
    with tab_calc:
        op = st.selectbox("Operación", ["Evaluar expresión", "Resolver ecuación", "Derivar", "Recta tangente", "Puntos críticos y clasificación", "Integral indefinida", "Integral definida", "Límite", "Factorizar", "Simplificar", "Serie de Taylor"])
        raw = st.text_input("Expresión", "sin(x) + x^2", key="calc_expr", help="Funciones permitidas: sin, cos, tan, ln, exp, sqrt, abs; constantes pi, e; variable x.")
        if op == "Resolver ecuación":
            rhs = st.text_input("Igual a", "0")
        if op in ("Integral definida",):
            c1, c2 = st.columns(2); lo = c1.number_input("Límite inferior", value=0.0); hi = c2.number_input("Límite superior", value=1.0)
        if op == "Límite":
            c1, c2 = st.columns(2); destino = c1.number_input("x tiende a", value=0.0); lateral = c2.selectbox("Dirección", ["Ambos lados", "Por la derecha", "Por la izquierda"])
        if op == "Recta tangente":
            st.number_input("Punto de tangencia",value=0.0,key="punto_tangente")
        if op == "Serie de Taylor":
            c1, c2 = st.columns(2); centro = c1.number_input("Centro", value=0.0); grado = c2.number_input("Grado", 0, 30, 4)
        if st.button("Calcular", type="primary", key="calc_btn"):
            try:
                expr = interpretar_expresion(raw)
                if op == "Evaluar expresión":
                    result = sp.simplify(expr)
                elif op == "Resolver ecuación":
                    result = sp.solve(sp.Eq(expr, interpretar_expresion(rhs)), x)
                elif op == "Derivar":
                    result = sp.diff(expr, x)
                elif op == "Recta tangente":
                    punto=st.session_state.get("punto_tangente",0.0)
                    pendiente=sp.diff(expr,x).subs(x,punto)
                    result=sp.Eq(sp.Symbol("y"),sp.expand(expr.subs(x,punto)+pendiente*(x-punto)))
                elif op == "Puntos críticos y clasificación":
                    derivada=sp.diff(expr,x)
                    criticos=sp.solve(derivada,x)
                    segunda=sp.diff(expr,x,2)
                    result=[{"x":c,"f(x)":sp.simplify(expr.subs(x,c)),"f''(x)":sp.simplify(segunda.subs(x,c)),"clasificacion":"mínimo local" if segunda.subs(x,c).is_positive else "máximo local" if segunda.subs(x,c).is_negative else "no concluyente"} for c in criticos]
                elif op == "Integral indefinida":
                    result = sp.integrate(expr, x)
                elif op == "Integral definida":
                    result = sp.integrate(expr, (x, lo, hi))
                elif op == "Límite":
                    direction = "+" if lateral == "Por la derecha" else "-" if lateral == "Por la izquierda" else "+-"
                    result = sp.limit(expr, x, destino, dir=direction)
                elif op == "Factorizar":
                    result = sp.factor(expr)
                elif op == "Simplificar":
                    result = sp.simplify(expr)
                else:
                    result = sp.series(expr, x, centro, int(grado)+1).removeO().expand()
                if isinstance(result,list): st.dataframe(pd.DataFrame(result),use_container_width=True)
                else: st.latex(sp.latex(result))
                if op == "Integral definida":
                    fn=sp.lambdify(x,expr,modules=["numpy"]); xx=np.linspace(lo,hi,400)
                    with np.errstate(all="ignore"): yy=np.asarray(fn(xx),dtype=float)
                    if yy.ndim==0: yy=np.full_like(xx,float(yy))
                    fig=go.Figure(go.Scatter(x=xx,y=yy,mode="lines",fill="tozeroy",name="Área firmada")); fig.add_hline(y=0); fig.update_layout(title="Área firmada bajo la curva",xaxis_title="x",yaxis_title="f(x)")
                    st.plotly_chart(fig,use_container_width=True)
                st.caption("Resultado simbólico. NumLab no atribuye un procedimiento paso a paso cuando el motor no puede justificar cada transformación.")
                almacen.guardar_ejercicio(raw, op, str(result))
            except Exception as exc:
                st.error(str(exc))
    with tab_num:
        metodo = st.selectbox("Método", list(METODOS), key="metodo_num")
        with st.form("metodo_form"):
            resultado = _formulario_metodo(metodo)
            ejecutar = st.form_submit_button("Ejecutar método", type="primary")
        if ejecutar:
            try:
                salida = resultado()
                st.session_state["ultimo_metodo"] = (metodo, salida)
                almacen.guardar_ejercicio(metodo, metodo, salida)
            except Exception as exc:
                st.error(str(exc))
        if st.session_state.get("ultimo_metodo", (None,))[0] == metodo:
            _mostrar_resultado_metodo(metodo, st.session_state["ultimo_metodo"][1])


def _formulario_metodo(metodo):
    preferencias=almacen.obtener_preferencias()
    tol_default=float(preferencias.get("tolerancia",1e-8))
    max_default=int(preferencias.get("max_iteraciones",100))
    if metodo in ("Bisección", "Falsa posición"):
        expr = st.text_input("f(x)", "x^2 - 2", key=f"f_{metodo}")
        c1,c2,c3,c4=st.columns(4); a=c1.number_input("a", value=1.0); b=c2.number_input("b", value=2.0); tol=c3.number_input("Tolerancia", value=tol_default, format="%.1e"); maxit=c4.number_input("Máximo de iteraciones",1,10000,max_default)
        fn=METODOS[metodo]["funcion"]
        return lambda: fn(expr,a,b,tol,maxit)
    if metodo == "Newton-Raphson":
        expr=st.text_input("f(x)", "x^2 - 2", key="f_newton"); a=st.number_input("Valor inicial x₀", value=1.0); c1,c2=st.columns(2); tol=c1.number_input("Tolerancia", value=tol_default, format="%.1e"); maxit=c2.number_input("Máximo de iteraciones",1,10000,max_default)
        return lambda: METODOS[metodo]["funcion"](expr,a,tol,maxit)
    if metodo == "Secante":
        expr=st.text_input("f(x)", "x^2 - 2", key="f_secante"); c1,c2=st.columns(2); a=c1.number_input("x₀", value=1.0); b=c2.number_input("x₁", value=2.0); tol=c1.number_input("Tolerancia", value=tol_default, format="%.1e"); maxit=c2.number_input("Máximo de iteraciones",1,10000,max_default)
        return lambda: METODOS[metodo]["funcion"](expr,a,b,tol,maxit)
    if metodo == "Taylor/Maclaurin":
        expr=st.text_input("f(x)", "exp(x)", key="f_taylor"); c1,c2,c3=st.columns(3); centro=c1.number_input("Centro (0 = Maclaurin)", value=0.0); grado=c2.number_input("Grado", 0, 30, 5); punto=c3.number_input("Evaluar en", value=1.0)
        return lambda: METODOS[metodo]["funcion"](expr,centro,grado,punto)
    if metodo in ("Conversión de bases",):
        v=st.text_input("Entero (dígitos 0–9, A–Z)", "101101"); c1,c2=st.columns(2); bo=c1.number_input("Base origen",2,36,2); bd=c2.number_input("Base destino",2,36,10)
        return lambda: {"valor_convertido": METODOS[metodo]["funcion"](v,bo,bd), "valor":v,"base_origen":bo,"base_destino":bd}
    if metodo == "Análisis de error":
        c1,c2=st.columns(2); exacto=c1.number_input("Valor exacto",value=1.0,format="%.12g"); aprox=c2.number_input("Valor aproximado",value=0.9,format="%.12g")
        return lambda: METODOS[metodo]["funcion"](exacto,aprox)
    if metodo == "Redondeo y truncamiento":
        val=st.number_input("Valor",value=3.14159265,format="%.12g"); c1,c2=st.columns(2); cifras=c1.number_input("Cifras significativas",1,15,4); modo=c2.selectbox("Modo",["redondeo","truncamiento"])
        return lambda: METODOS[metodo]["funcion"](val,cifras,modo)
    if metodo == "Sistema lineal (Gauss con pivoteo)":
        ma=st.text_area("Matriz A: una fila por línea, valores separados por coma", "2,1\n1,3", key="gauss_a")
        vb=st.text_input("Vector b separado por comas", "5,6", key="gauss_b")
        return lambda: METODOS[metodo]["funcion"](_datos_matriz(ma), [float(v) for v in vb.split(",")])
    if metodo == "Sistema no lineal (Newton)":
        ec=st.text_area("Una ecuación igualada a cero por línea (variables x,y,z...)","x^2+y^2-5\nx-y-1",key="sistema_no_lineal")
        ini=st.text_input("Aproximación inicial, separada por comas","2,1")
        c1,c2=st.columns(2); tol=c1.number_input("Tolerancia",value=tol_default,format="%.1e"); maxit=c2.number_input("Máximo de iteraciones",1,10000,max_default)
        return lambda: METODOS[metodo]["funcion"]([v.strip() for v in ec.splitlines() if v.strip()],[float(v) for v in ini.split(",")],tol,maxit)
    if metodo in ("Ajuste lineal (mínimos cuadrados)","Ajuste exponencial"):
        texto=st.text_area("Pares de datos x,y (una pareja por línea)","0,2\n1,4\n2,8")
        pred_x=st.number_input("Predecir y para x =",value=3.0)
        def ejecutar_ajuste():
            datos=_datos(texto); out=METODOS[metodo]["funcion"](datos)
            out["prediccion_x"]=pred_x
            out["prediccion_y"]=(out["intercepto"]+out["pendiente"]*pred_x) if metodo.startswith("Ajuste lineal") else out["a"]*math.exp(out["b"]*pred_x)
            out["intervalo_datos"]=[min(p[0] for p in datos),max(p[0] for p in datos)]
            out["prediccion_extrapolada"]=pred_x<out["intervalo_datos"][0] or pred_x>out["intervalo_datos"][1]
            return out
        return ejecutar_ajuste
    texto=st.text_area("Puntos x,y (uno por línea)", "0,1\n1,3\n2,5", key=f"datos_{metodo}")
    return lambda: METODOS[metodo]["funcion"](_datos(texto))


def _mostrar_resultado_metodo(metodo, out):
    st.subheader("Resultado y procedimiento")
    prefs=almacen.obtener_preferencias()
    cifras=int(prefs.get("cifras",8))
    decimales=int(prefs.get("decimales",8))
    graficas=prefs.get("graficas_automaticas",True)
    if isinstance(out, dict):
        for key in ("raiz", "valor_aproximado", "polinomio", "latex", "valor_convertido", "modelo", "pendiente", "intercepto", "a", "b", "r2", "r2_log", "mse", "rmse", "prediccion_y", "residuo_cuadrado", "error_absoluto", "error_relativo", "error_porcentual", "error_aproximado"):
            if key in out:
                value=out[key]
                if value is None and key in ("r2", "r2_log"):
                    st.caption(f"{key.replace('_',' ').upper()}: no definido porque la variación total es cero.")
                    continue
                if value is None:
                    continue
                if isinstance(value,(float,np.floating)):
                    value=f"{value:.{decimales}f} ({value:.{cifras}g} cifras significativas)"
                st.write(f"**{key.replace('_',' ').capitalize()}:** {value}")
        if out.get("prediccion_extrapolada"):
            st.warning(f"x={out['prediccion_x']} está fuera del intervalo observado {out['intervalo_datos']}; la predicción extrapola y puede ser menos confiable.")
        if "polinomio" in out and "centro" in out:
            st.latex(out["latex"])
            st.markdown("La serie de Taylor combina las derivadas evaluadas en el centro: Σ f⁽ⁿ⁾(c)(x−c)ⁿ/n!. Maclaurin es el caso c=0.")
            try:
                if not graficas: raise RuntimeError("Las gráficas automáticas están desactivadas en Ajustes.")
                f=crear_funcion(out["funcion"])[1]
                pol=sp.lambdify(x,out["polinomio"],modules=["numpy"])
                xx=np.linspace(out["centro"]-3,out["centro"]+3,400)
                fig=go.Figure(); fig.add_trace(go.Scatter(x=xx,y=f(xx),mode="lines",name="Función")); fig.add_trace(go.Scatter(x=xx,y=pol(xx),mode="lines",name="Taylor"))
                fig.update_layout(title="Función y polinomio de Taylor",xaxis_title="x",yaxis_title="y")
                st.plotly_chart(fig,use_container_width=True)
                exact=float(f(out["punto"]))
                st.write(f"Valor de la función: {exact:.8g}; aproximación: {out['valor_aproximado']:.8g}; error absoluto observado: {abs(exact-out['valor_aproximado']):.4g}.")
            except Exception as exc: st.caption(f"No se pudo trazar la comparación: {exc}")
        if "polinomio" in out and "tabla" in out and out["tabla"] and "x" in out["tabla"][0]:
            try:
                if not graficas: raise RuntimeError("Las gráficas automáticas están desactivadas en Ajustes.")
                rows=out["tabla"]; xx=np.linspace(min(r["x"] for r in rows),max(r["x"] for r in rows),300)
                poly=sp.lambdify(x,out["polinomio"],modules=["numpy"])
                fig=go.Figure(); fig.add_trace(go.Scatter(x=[r["x"] for r in rows],y=[r["y"] for r in rows],mode="markers",name="Datos")); fig.add_trace(go.Scatter(x=xx,y=poly(xx),mode="lines",name="Interpolante")); st.plotly_chart(fig,use_container_width=True)
            except Exception as exc: st.caption(f"No se pudo trazar el interpolante: {exc}")
        if "pendiente" in out:
            st.markdown("**Ecuaciones normales de Gauss**")
            st.latex(r"S(a,b)=\sum_i[y_i-(a+bx_i)]^2,\quad (X^TX)\beta=X^Ty")
            st.write("Matriz del sistema:",out.get("ecuaciones_normales"),"· parámetros =",out.get("terminos_independientes"))
            st.write("Solución por las ecuaciones normales:",out.get("solucion_ecuaciones_normales"))
            for paso in out.get("pasos_gauss",[]): st.write(paso["operacion"])
            if "sumatorias" in out: st.json({k:out["sumatorias"][k] for k in ("n","sum_x","sum_y","sum_x2","sum_xy","mse","rmse")})
            st.markdown("El sistema se resuelve didácticamente con eliminación de Gauss y se contrasta usando `numpy.linalg.lstsq` sobre X, que es más estable que resolver las ecuaciones normales.")
            if "sumatorias_log" in out:
                st.markdown("Para y=a·e^(bx), se usa Y=ln(y)=A+bx y a=eᴬ. El ajuste minimiza errores cuadrados en escala logarítmica.")
                st.dataframe(pd.DataFrame(out["tabla_transformada"]),use_container_width=True)
        if "tabla_datos" in out:
            st.markdown("**Datos y residuos del ajuste:**")
            st.dataframe(pd.DataFrame(out["tabla_datos"]),use_container_width=True)
            rows=out["tabla_datos"]
            if graficas:
                fig=go.Figure()
                fig.add_trace(go.Scatter(x=[r["x"] for r in rows],y=[r["y"] for r in rows],mode="markers",name="Datos"))
                fig.add_trace(go.Scatter(x=[r["x"] for r in rows],y=[r["prediccion"] for r in rows],mode="lines+markers",name="Modelo"))
                fig.update_layout(title="Ajuste y datos",xaxis_title="x",yaxis_title="y")
                st.plotly_chart(fig,use_container_width=True)
                residuos=go.Figure(go.Scatter(x=[r["x"] for r in rows],y=[r["residuo"] for r in rows],mode="markers+lines",name="Residuo"))
                residuos.add_hline(y=0,line_dash="dash"); residuos.update_layout(title="Residuos",xaxis_title="x",yaxis_title="y−ŷ")
                st.plotly_chart(residuos,use_container_width=True)
                if "prediccion_x" in out:
                    fig.add_trace(go.Scatter(x=[out["prediccion_x"]],y=[out["prediccion_y"]],mode="markers",marker={"size":12,"symbol":"star"},name="Predicción"))
                    fig.update_layout(xaxis={"range":[min(rows[0]["x"],out["prediccion_x"])-1,max(rows[-1]["x"],out["prediccion_x"])+1]})
                    st.plotly_chart(fig,use_container_width=True)
        if "matriz_aumentada" in out:
            st.markdown("**Matriz triangular tras eliminación de Gauss con pivoteo parcial:**")
            st.dataframe(pd.DataFrame(out["matriz_aumentada"]), hide_index=True)
            for paso in out["pasos"]: st.write(paso["operacion"])
            st.caption(f"Norma del residuo: {out['residuo']:.4g}. Comparación por mínimos cuadrados: {out['verificacion_lstsq']}")
        if out.get("tabla"):
            st.dataframe(pd.DataFrame(out["tabla"]), use_container_width=True)
            st.download_button("Descargar tabla CSV", pd.DataFrame(out["tabla"]).to_csv(index=False).encode(), "numlab_resultado.csv", "text/csv")
        if "raiz" in out and out.get("funcion") and out.get("tabla"):
            try:
                if not graficas: raise RuntimeError("Las gráficas automáticas están desactivadas en Ajustes.")
                col=next((k for k in ("p","x_siguiente") if k in out["tabla"][0]),None)
                if col:
                    vals=[r[col] for r in out["tabla"]]
                    st.plotly_chart(graficar_funcion(out["funcion"],min(vals)-1,max(vals)+1,raiz=out["raiz"],titulo=f"Convergencia: {metodo}"),use_container_width=True)
                    fig=go.Figure(go.Scatter(y=vals,mode="lines+markers",name="Aproximación")); fig.update_layout(title="Aproximaciones sucesivas",xaxis_title="Iteración",yaxis_title="x",height=300)
                    st.plotly_chart(fig,use_container_width=True)
            except Exception as exc: st.caption(f"No se pudo graficar la función: {exc}")
        if out.get("convergencia") is not None:
            st.success("Convergió según el criterio de parada." if out["convergencia"] else "Se alcanzó el máximo de iteraciones sin cumplir el criterio.")
    else:
        st.write(out)


def mostrar_visualizador():
    st.title("📊 Visualizador matemático")
    modo=st.radio("Representación",["Función 2D","Superficie 3D"],horizontal=True)
    if modo == "Función 2D":
        expr=st.text_area("Funciones f(x), una por línea","sin(x)",key="viz2d",help="Se pueden superponer hasta ocho funciones.")
        c1,c2=st.columns(2); a=c1.number_input("x mínimo",value=-10.0); b=c2.number_input("x máximo",value=10.0)
        if st.button("Graficar",key="go2d"):
            try: st.plotly_chart(graficar_funciones(expr.splitlines(),a,b,titulo="NumLab: funciones 2D"),use_container_width=True)
            except Exception as exc: st.error(str(exc))
        st.caption("La leyenda permite ocultar o mostrar cada función. Plotly ofrece zoom, desplazamiento y restablecimiento de la vista.")
    else:
        expr=st.text_input("z=f(x,y)","sin(sqrt(x^2+y^2))",key="viz3d")
        c1,c2=st.columns(2); a=c1.number_input("Rango x e y mínimo",value=-5.0); b=c2.number_input("Rango x e y máximo",value=5.0)
        if st.button("Generar superficie",key="go3d"):
            try: st.plotly_chart(graficar_superficie(expr,a,b,a,b),use_container_width=True)
            except Exception as exc: st.error(str(exc))


_PRACTICA = {
    "Aritmética": [
        ("Calcula {a} + {b} × {c}", lambda a,b,c: a+b*c, "Primero resuelve la multiplicación y luego suma."),
        ("Calcula ({a} + {b})²", lambda a,b,c: (a+b)**2, "Resuelve el paréntesis antes de elevar al cuadrado."),
    ],
    "Bisección": [("Para f(x)=x²−{k}, ¿qué extremo del intervalo [0, {b}] tiene f(x)<0?", lambda k,b,c: 0, "Evalúa f(0)=−k.")],
    "Ajuste lineal": [("Los puntos (0, {a}) y (1, {b}) determinan pendiente m igual a:", lambda a,b,c: b-a, "m=(y₂−y₁)/(x₂−x₁).")],
    "Métodos de raíces": [("La raíz positiva de f(x)=x²−{a}² es aproximadamente:", lambda a,b,c: a, "Al resolver x²=a² se obtienen ±a; se pide la raíz positiva.")],
    "Taylor y Maclaurin": [("Con el polinomio de Maclaurin de f(x)=x², aproxima f({a}).", lambda a,b,c: a*a, "Para f(x)=x² el polinomio de grado 2 coincide exactamente con la función.")],
    "Conversión de bases": [("Convierte {a}₁₀ a binario.", lambda a,b,c: convertir_base(str(a),10,2), "Divide repetidamente entre 2 y lee los residuos de abajo hacia arriba.")],
    "Análisis del error": [("Si el valor exacto es {a} y la aproximación {a_menos_uno}, ¿cuál es el error absoluto?", lambda a,b,c: 1, "E_abs=|valor exacto−valor aproximado|.")],
    "Interpolación": [("Los puntos (0,{a}) y (1,{suma_ab}) definen un interpolante lineal. Estima y(2).", lambda a,b,c: a+2*b, "El interpolante lineal pasa por los datos; calcula la pendiente y evalúa en x=2.")],
    "Sistema lineal": [("Resuelve x+y={suma_ab} y x−y={resta_ab}. ¿Cuánto vale x?", lambda a,b,c: a, "Suma las ecuaciones: 2x=2a.")],
    "Cálculo diferencial": [("Si f(x)=x^{grado}, ¿cuánto vale f′(1)?", lambda a,b,c: a, "Por la regla de la potencia, f′(x)=n·x^(n−1), así que f′(1)=n.")],
    "Cálculo integral": [("Calcula ∫₀¹ x^{grado} dx.", lambda a,b,c: f"1/{a+1}", "Una antiderivada es x^(n+1)/(n+1); evalúa entre 0 y 1.")],
}


def mostrar_repaso():
    st.title("🎓 Repasar y practicar")
    temas=list(_PRACTICA)
    tema=st.selectbox("Tema",temas); dificultad=st.selectbox("Dificultad",["Básico","Intermedio","Avanzado"])
    modalidad=st.radio("Modalidad",["Solución guiada","Solución directa"],horizontal=True)
    cantidad=st.slider("Ejercicios por sesión",1,10,3)
    if st.button("Generar práctica",type="primary"):
        rng=random.Random()
        ejercicios=[]
        rango={"Básico":(2,9),"Intermedio":(5,30),"Avanzado":(10,99)}[dificultad]
        for _ in range(cantidad):
            a,b,c=[rng.randint(*rango) for _ in range(3)]
            plantilla, resolver, explicacion=rng.choice(_PRACTICA[tema])
            contexto={"a":a,"b":b,"c":c,"k":a,"a_menos_uno":a-1,"suma_ab":a+b,"resta_ab":a-b,"grado":a}
            pregunta=plantilla.format(**contexto)
            respuesta=str(resolver(a,b,c))
            cur=almacen.conectar()
            row=cur.execute("SELECT id FROM ejercicios_practica WHERE tema=? AND pregunta=?",(tema,pregunta)).fetchone()
            if row is None:
                cur.execute("INSERT INTO ejercicios_practica(tema,dificultad,pregunta,respuesta,explicacion) VALUES(?,?,?,?,?)",(tema,dificultad,pregunta,respuesta,explicacion)); cur.commit(); eid=cur.execute("SELECT last_insert_rowid()").fetchone()[0]
            else: eid=row[0]
            cur.close(); ejercicios.append({"id":eid,"pregunta":pregunta,"respuesta":respuesta,"explicacion":explicacion})
        st.session_state["practica"]=(tema,ejercicios)
    data=st.session_state.get("practica")
    if data:
        tema, ejercicios=data
        for e in ejercicios:
            with st.container(border=True):
                st.markdown(e["pregunta"])
                if modalidad == "Solución directa":
                    st.info(f"Respuesta: {e['respuesta']}\n\n{e['explicacion']}")
                    continue
                ans=st.text_input("Tu respuesta",key=f"practica_{e['id']}")
                if st.button("Comprobar",key=f"check_{e['id']}"):
                    ok=ans.strip().casefold()==e["respuesta"].casefold()
                    if not ok:
                        try:
                            usuario=float(interpretar_expresion(ans.strip().replace(",",".")))
                            esperado=float(interpretar_expresion(e["respuesta"]))
                            ok=math.isclose(usuario,esperado,rel_tol=1e-6,abs_tol=1e-9)
                        except (ValueError,TypeError,OverflowError):
                            ok=False
                    almacen.guardar_intento(e["id"],ans,ok)
                    st.session_state[f"estado_{e['id']}"]=ok
                state=st.session_state.get(f"estado_{e['id']}")
                if state is True: st.success("Correcto.")
                elif state is False: st.error("Revisa la operación.")
                if state is not None:
                    with st.expander("Ver pista y respuesta"):
                        st.write(e["explicacion"]); st.code(e["respuesta"])


def mostrar_historial():
    st.title("🕒 Historial local")
    filas=almacen.listar_historial()
    if not filas: st.info("Aún no hay consultas guardadas."); return
    c1,c2=st.columns(2)
    busqueda=c1.text_input("Buscar consulta o método")
    metodo=c2.selectbox("Filtrar por método",["Todos"]+sorted({f["metodo"] for f in filas}))
    if busqueda:
        needle=busqueda.casefold(); filas=[f for f in filas if needle in f["consulta"].casefold() or needle in f["metodo"].casefold()]
    if metodo!="Todos": filas=[f for f in filas if f["metodo"]==metodo]
    if filas:
        st.download_button("Exportar resultados filtrados (CSV)",pd.DataFrame(filas).to_csv(index=False).encode("utf-8-sig"),"numlab_historial.csv","text/csv")
    for item in filas:
        with st.expander(f"{item['fecha']} · {item['metodo']} · {item['consulta'][:80]}"):
            st.write("**Consulta:**",item["consulta"])
            try: st.json(json.loads(item["resultado"]))
            except (ValueError,TypeError): st.write(item["resultado"])
            if st.button("Eliminar este registro",key=f"del_hist_{item['id']}"):
                almacen.borrar_ejercicio(item["id"]); st.rerun()
    if st.button("Limpiar todo el historial",type="secondary"):
        st.session_state["confirmar_borrado_historial"]=True
    if st.session_state.get("confirmar_borrado_historial"):
        st.warning("Esta acción eliminará todos los registros del historial local.")
        c1,c2=st.columns(2)
        if c1.button("Confirmar eliminación",type="primary"):
            almacen.borrar_historial(); st.session_state["confirmar_borrado_historial"]=False; st.rerun()
        if c2.button("Cancelar"):
            st.session_state["confirmar_borrado_historial"]=False; st.rerun()


def mostrar_ajustes():
    st.title("⚙️ Ajustes y accesibilidad")
    pref=almacen.obtener_preferencias()
    with st.form("prefs"):
        tema=st.selectbox("Tema",["Oscuro","Claro","Alto contraste"],index=["Oscuro","Claro","Alto contraste"].index(pref.get("tema","Oscuro")))
        tam=st.select_slider("Tamaño de texto",["Pequeño","Normal","Grande","Muy grande"],value=pref.get("tamano","Normal"))
        anim=st.checkbox("Reducir animaciones",value=pref.get("reducir_animaciones",False))
        contraste=st.checkbox("Contraste reforzado",value=pref.get("contraste",False))
        c1,c2=st.columns(2)
        acento=c1.selectbox("Color de acento",["Índigo","Azul","Turquesa"],index=["Índigo","Azul","Turquesa"].index(pref.get("acento","Índigo")))
        formula=c2.selectbox("Tamaño de fórmulas",["Pequeña","Normal","Grande","Muy grande"],index=["Pequeña","Normal","Grande","Muy grande"].index(pref.get("formula","Normal")))
        espaciado=st.selectbox("Espaciado",["Compacto","Cómodo","Amplio"],index=["Compacto","Cómodo","Amplio"].index(pref.get("espaciado","Cómodo")))
        c1,c2=st.columns(2)
        decimales=c1.number_input("Decimales para mostrar",0,15,int(pref.get("decimales",8)))
        cifras=c2.number_input("Cifras significativas predeterminadas",1,15,int(pref.get("cifras",8)))
        angulo=st.selectbox("Unidad angular",["Radianes","Grados"],index=["Radianes","Grados"].index(pref.get("unidad_angular","Radianes")))
        c1,c2=st.columns(2)
        tolerancia=c1.number_input("Tolerancia predeterminada",min_value=1e-15,max_value=1.0,value=float(pref.get("tolerancia",1e-8)),format="%.1e")
        max_iter=c2.number_input("Máximo de iteraciones predeterminado",1,10000,int(pref.get("max_iteraciones",100)))
        opciones_modalidad=["Respuesta inmediata","Solución directa","Solución guiada"]
        modalidad=st.selectbox("Modalidad predeterminada",opciones_modalidad,index=opciones_modalidad.index(pref.get("modalidad","Solución guiada")))
        graficas=st.checkbox("Graficar automáticamente cuando sea pertinente",value=pref.get("graficas_automaticas",True))
        guardar=st.form_submit_button("Guardar preferencias",type="primary")
    if guardar:
        for k,v in (("tema",tema),("tamano",tam),("reducir_animaciones",anim),("contraste",contraste),("acento",acento),("formula",formula),("espaciado",espaciado),("decimales",decimales),("cifras",cifras),("unidad_angular",angulo),("tolerancia",tolerancia),("max_iteraciones",max_iter),("modalidad",modalidad),("graficas_automaticas",graficas)): almacen.guardar_preferencia(k,v)
        st.session_state.modalidad=modalidad
        st.success("Preferencias guardadas."); st.rerun()
    if st.button("Restaurar preferencias predeterminadas"):
        almacen.restaurar_preferencias(); st.rerun()
    ruta_db=almacen.ruta_base_datos()
    if ruta_db.exists():
        st.download_button("Descargar copia de seguridad SQLite",ruta_db.read_bytes(),"numlab_backup.sqlite3","application/vnd.sqlite3")
    st.caption(f"Base de datos local: {ruta_db}")
    st.caption("Las preferencias quedan almacenadas localmente en SQLite.")


def mostrar_material():
    st.title("📚 Material académico local")
    st.write("Carga PDF y texto para leerlos sin conexión. No se envían a servicios externos ni se aplica OCR.")
    f=st.file_uploader("Selecciona PDF o texto",type=["pdf","txt"])
    if f:
        if f.size > 10*1024*1024: st.error("El archivo supera 10 MB."); return
        if st.button("Guardar en material local"):
            carpeta=Path(__file__).resolve().parents[1]/"material"/"local"; carpeta.mkdir(parents=True,exist_ok=True)
            nombre=re.sub(r"[^\w. -]","_",Path(f.name).name)
            dest=carpeta/nombre; dest.write_bytes(f.getvalue()); st.success(f"Guardado en material/local/{nombre}")
    carpeta=Path(__file__).resolve().parents[1]/"material"/"local"
    consulta=st.text_input("Buscar texto en documentos locales",key="buscar_material")
    if consulta.strip() and carpeta.exists():
        encontrados=0
        for archivo in sorted(carpeta.iterdir()):
            if not archivo.is_file(): continue
            if archivo.suffix.lower()==".txt":
                contenido=archivo.read_text(encoding="utf-8",errors="replace")
                if consulta.casefold() in contenido.casefold():
                    pos=contenido.casefold().find(consulta.casefold()); st.write(f"**{archivo.name} · texto** — {contenido[max(0,pos-100):pos+len(consulta)+180]}"); encontrados+=1
            elif archivo.suffix.lower()==".pdf":
                try:
                    import fitz
                    with fitz.open(archivo) as pdf:
                        for numero,pag in enumerate(pdf,1):
                            contenido=pag.get_text()
                            pos=contenido.casefold().find(consulta.casefold())
                            if pos>=0:
                                st.write(f"**{archivo.name} · página {numero}** — {contenido[max(0,pos-100):pos+len(consulta)+180]}"); encontrados+=1
                                if encontrados>=30: break
                except Exception as exc: st.caption(f"No se pudo buscar en {archivo.name}: {exc}")
            if encontrados>=30: break
        if not encontrados: st.info("No se encontraron coincidencias extraíbles. Los PDF escaneados requieren OCR, que esta versión no incluye.")
    if carpeta.exists():
        for archivo in sorted(carpeta.iterdir()):
            if archivo.is_file():
                with st.expander(archivo.name):
                    if archivo.suffix.lower()==".txt": st.text(archivo.read_text(encoding="utf-8",errors="replace")[:20000])
                    elif archivo.suffix.lower()==".pdf":
                        try:
                            import fitz
                            with fitz.open(archivo) as pdf:
                                st.caption(f"{len(pdf)} páginas")
                                pagina=st.number_input("Página",1,len(pdf),1,key=f"pdf_{archivo.name}")
                                st.text(pdf[int(pagina)-1].get_text()[:12000])
                        except Exception: st.error("No se pudo leer el PDF con el visor local.")
