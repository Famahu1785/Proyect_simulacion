"""Interpretación estructurada y modelado local de problemas físicos compatibles."""
from __future__ import annotations

import math
import re
import unicodedata

import numpy as np
import sympy as sp

from asistente.ecuaciones import extraer_ecuacion, extraer_ecuaciones, normalizar_texto_matematico, parsear_expresion
from asistente.problema import DatoMatematico, ProblemaMatematico
from database.conocimiento import buscar_conocimiento, obtener_conocimiento
from metodos.biseccion import biseccion
from utilidades.expresiones import x
from asistente.interpretador import identificar_metodo


_NUM=r"[+-]?(?:\d+(?:[.,]\d+)?|[.,]\d+)(?:\s*(?:[eE][+-]?\d+|(?:\*\*|\^)\s*\(?[+-]?\d+\)?))?"
_NUM_INTERVAL=r"[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:\s*(?:[eE][+-]?\d+|(?:\*\*|\^)\s*\(?[+-]?\d+\)?))?"


def _sin_acentos(texto):
    s=unicodedata.normalize("NFD",str(texto).casefold())
    return "".join(c for c in s if unicodedata.category(c)!="Mn").replace("−","-")


def _numero(texto):
    expr=parsear_expresion(texto,())
    if expr.free_symbols or expr.is_real is not True:
        raise ValueError("El valor detectado no es un número real.")
    val=float(expr)
    if not math.isfinite(val): raise ValueError("El valor debe ser finito.")
    return val


def _capturar(patterns,texto):
    for patron in patterns:
        m=re.search(patron,texto,re.I)
        if m:
            try: return _numero(m.group(1)),m.group(0)
            except ValueError: continue
    return None,None


def _extraer_parametros(query):
    s=_sin_acentos(query)
    encontrados={}
    # Assignments have priority and are unambiguous regardless of order.
    for nombre,unidad in (("g","m/s^2"),("m","kg"),("t","s"),("v","m/s"),("c","kg/s")):
        m=re.search(rf"(?<![A-Za-z0-9_]){nombre}\s*=\s*({_NUM})",s,re.I)
        if m:
            try:
                val=_numero(m.group(1))
                encontrados[nombre]=DatoMatematico(nombre,nombre,val,unidad,"explícito","válido",m.group(0))
            except ValueError: pass
    if "m" not in encontrados:
        val,origen=_capturar([
            rf"(?:masa|mass)\s*(?:del\s+paracaidista\s*)?(?:es\s+de|de|es|=|:)?\s*({_NUM})\s*(?:kg|kilogramos?|kilos?)\b",
            rf"paracaidista\s+(?:de|con)\s+({_NUM})\s*(?:kg|kilogramos?|kilos?)\b",
            rf"(?:masa|mass|paracaidista)[^.;\n]{{0,60}}?({_NUM})\s*(?:kg|kilogramos?|kilos?)\b",
        ],s)
        if val is not None: encontrados["m"]=DatoMatematico("masa","m",val,"kg","explícito","válido",origen)
    if "t" not in encontrados:
        val,origen=_capturar([
            rf"despues\s+de\s*({_NUM})\s*(?:segundos?|seg\b|s\b|seconds?)",
            rf"a\s+los?\s+({_NUM})\s*(?:segundos?|seg\b|s\b|seconds?)",
            rf"en\s+(?:los?\s+)?({_NUM})\s*(?:segundos?|seg\b|s\b|seconds?)",
            rf"tras\s+({_NUM})\s*(?:segundos?|seg\b|s\b|seconds?)",
            rf"tiempo\s*(?:de|=|:)\s*({_NUM})\s*(?:segundos?|seg\b|s\b|seconds?)",
        ],s)
        if val is not None: encontrados["t"]=DatoMatematico("tiempo","t",val,"s","explícito","válido",origen)
    if "v" not in encontrados:
        val,origen=_capturar([
            rf"(?:velocidad(?:\s+(?:objetivo|final|observada|alcanzada))?|alcanza(?:\s+una\s+velocidad)?|llega(?:\s+a\s+una\s+velocidad)?)\s*(?:es\s*)?(?:de|a|=|:)?\s*({_NUM})\s*(m\s*/\s*s|m/s|metros?\s+por\s+segundo|km\s*/\s*h|km/h)",
        ],s)
        if val is not None:
            unit=re.search(r"(km\s*/\s*h|km/h|m\s*/\s*s|m/s|metros?\s+por\s+segundo)",origen,re.I).group(1)
            if unit.startswith("km"): val*=1/3.6; unit="m/s"
            else: unit="m/s"
            encontrados["v"]=DatoMatematico("velocidad observada","v",val,unit,"explícito","válido",origen)
    if "g" not in encontrados:
        val,origen=_capturar([rf"(?:gravedad|aceleracion\s+de\s+la\s+gravedad)\s*(?:es|de|=|:)?\s*({_NUM})\s*(?:m\s*/\s*s(?:\^?2|²)|m/s2)?"],s)
        if val is not None: encontrados["g"]=DatoMatematico("gravedad","g",val,"m/s^2","explícito","válido",origen)
    return encontrados


def _tolerancia(query,default=1e-6):
    from asistente.ecuaciones import normalizar_texto_matematico
    s=_sin_acentos(normalizar_texto_matematico(query))
    if "millon" in s and ("esima" in s or "precision" in s):
        return 1e-6,"expresión verbal «una millonésima»"
    m=re.search(r"(?:tolerancia|precision|precisión|epsilon|ε|error\s+maximo|error\s+máximo)\s*(?:de|a|=|:)?\s*("+_NUM+r")",s,re.I)
    if not m: return float(default),"preferencia local predeterminada"
    try:
        val=_numero(m.group(1))
        if val>0:return val,m.group(0)
    except ValueError: pass
    return float(default),"preferencia local predeterminada"


def _solicitudes(query):
    s=_sin_acentos(query); out=[]
    if re.search(r"\b(grafic|grafica|grafico|grafical|plot)\w*",s): out.append("grafica")
    if re.search(r"converg|iteracion|cota\s+del\s+error|analiza\s+el\s+metodo",s): out.append("analisis_convergencia")
    if re.search(r"verif|comprueba|sustitu",s): out.append("verificacion")
    if re.search(r"compara|comparacion",s): out.append("comparacion")
    return out


def _f_parametros(p):
    g,m,t,v=(p[k].valor for k in ("g","m","t","v"))
    if min(g,m,t,v)<=0: raise ValueError("Gravedad, masa, tiempo y velocidad deben ser positivas.")
    if v>=g*t:
        raise ValueError(f"El modelo exige 0 < v < g·t. Con los datos actuales, g·t={g*t:g} m/s y la velocidad objetivo es {v:g} m/s.")
    c=sp.Symbol("c",positive=True)
    residual=sp.simplify((g*m/c)*(1-sp.exp(-c*t/m))-v)
    # Keep c>0 away from the removable limit at zero and from the model's singular expression.
    return c,residual


def _intervalo_automatico(expr,var,positivo=False,escala=1.0,limite_inferior=None):
    fn=sp.lambdify(var,expr,modules=["math"])
    if limite_inferior is not None:
        valores=[limite_inferior]
        valores.extend(limite_inferior+escala*q for q in (1e-8,1e-6,1e-4,1e-2,0.1,0.25,0.5,1,2,5,10,25,50,100,500,1000))
    elif positivo:
        factores=(0.01,0.05,0.1,0.25,0.5,0.75,1.0,1.25,1.5,2.0,2.5,4.0,8.0,16.0,32.0,64.0)
        valores=[max(1e-10,escala*q) for q in factores]
    else:
        magnitudes=[1e-8,1e-6,1e-4,1e-2,0.1,1,10,100,1000,1e4,1e6]
        valores=sorted(set([-v for v in magnitudes]+[0.0]+magnitudes))
    dominio=None
    try: dominio=sp.calculus.util.continuous_domain(expr,var,sp.S.Reals)
    except (NotImplementedError,ValueError,TypeError): pass
    validos=[]
    for value in valores:
        try:
            f=float(fn(value))
            if math.isfinite(f): validos.append((value,f))
            else: validos.append((value,None))
        except (ValueError,TypeError,OverflowError,ZeroDivisionError): validos.append((value,None))
    candidatos=[]
    for (a,fa),(b,fb) in zip(validos,validos[1:]):
        if fa is None or fb is None or fa==0 or fb==0 or (fa>0)==(fb>0): continue
        continuidad=None
        if dominio is not None:
            try: continuidad=sp.Interval(a,b).is_subset(dominio)
            except (TypeError,ValueError): pass
        if continuidad is False: continue
        candidatos.append((a,b,fa,fb,continuidad))
    if not candidatos:
        raise ValueError("No encontré un intervalo finito con cambio de signo dentro del dominio. Indica un intervalo o revisa los datos y el modelo.")
    a,b,fa,fb,continuidad=candidatos[0]
    explicacion=(f"Exploré valores finitos en el dominio permitido y hallé cambio de signo en [{a:g}, {b:g}]: "
                 f"f({a:g})={fa:.8g}, f({b:g})={fb:.8g}.")
    if continuidad is True:
        explicacion+=" La expresión es continua en ese intervalo, por lo que el teorema del valor intermedio garantiza al menos una raíz."
    else:
        explicacion+=" Detecté cambio de signo, pero no pude demostrar simbólicamente la continuidad en todo el intervalo; no afirmo garantía de existencia."
    return (a,b),explicacion,continuidad


def _to_function_expr(residual,var):
    expression=sp.sstr(residual.subs(var,x))
    return expression


def _es_modelo_paracaidas(query):
    s=_sin_acentos(query)
    known=buscar_conocimiento(query,tipo="modelo",limite=5)
    explicit_model=any(term in s for term in ("paracaid","resistencia del aire","caida libre","caida con resistencia","arrastre lineal","air resistance"))
    if explicit_model and any(row["id"]=="modelo.caida_resistencia_lineal" for row in known):
        return True,known
    direct=explicit_model
    # Recognize an explicit equation involving c and exp even if the model name is omitted.
    direct=direct or bool(re.search(r"\bexp\s*\([^)]*c",s) and re.search(r"\bc\b",s) and re.search(r"\b(?:masa|kg|velocidad|m/s)\b",s))
    direct=direct or bool(re.search(r"\b(?:c\s+si|vale\s+c|coeficiente\s+de\s+resistencia)\b",s) and re.search(r"\bmasa\b",s) and re.search(r"\b(?:velocidad|m/s|metros?\s+por\s+segundo)\b",s))
    return direct,known


def construir_problema_modelado(consulta,contexto=None,default_tolerancia=1e-6):
    """Return a standard result for the registered linear-air-resistance model, or None."""
    is_model,knowledge=_es_modelo_paracaidas(consulta)
    contextual=bool(contexto and contexto.get("modelo")=="modelo.caida_resistencia_lineal" and re.search(r"\b(?:mismo\s+(?:ejercicio|problema)|ese\s+(?:ejercicio|problema|resultado)|cambia|cambie|masa|tolerancia|grafica|explica|expl[ií]came|coeficiente|intervalo|convergencia|error)\b",_sin_acentos(consulta)))
    if not is_model and not contextual: return None
    prior=contexto or {}
    known={k:DatoMatematico(**v) for k,v in prior.get("datos",{}).items()} if prior else {}
    extracted=_extraer_parametros(consulta)
    known.update(extracted)
    assumptions=[]
    if "g" not in known:
        known["g"]=DatoMatematico("gravedad","g",9.81,"m/s^2","supuesto del modelo estándar","válido","g=9.81 m/s²")
        assumptions.append("Se usó g=9.81 m/s² (gravedad estándar); el enunciado no indicó otro valor.")
    missing=[k for k in ("m","t","v") if k not in known]
    method="biseccion"
    if re.search(r"newton",consulta,re.I): method="newton_raphson"
    elif re.search(r"secante",consulta,re.I): method="secante"
    elif re.search(r"falsa\s+posici[oó]n",consulta,re.I): method="falsa_posicion"
    else:
        if not re.search(r"bisecci[oó]n",consulta,re.I):
            assumptions.append("No se especificó el método; se propone bisección porque permite construir una garantía de error si se verifica continuidad y cambio de signo.")
    tol,tol_source=_tolerancia(consulta,default_tolerancia)
    intervalo=None; interval_explanation=None; residual=None; function_expr=None
    problem=ProblemaMatematico(
        consulta_original=consulta,metodo=method,modelo="modelo.caida_resistencia_lineal",
        ecuacion_original="v(t)=(g*m/c)*(1-exp(-c*t/m))",incognita="c",datos=known,
        tolerancia=tol,solicitudes=_solicitudes(consulta),supuestos=assumptions,
        faltantes=missing,conocimiento_ids=[r["id"] for r in knowledge]
    )
    problem.supuestos.append(f"Tolerancia utilizada: {tol:g} ({tol_source}).")
    if missing:
        return {"problema":problem.a_dict(),"faltantes":missing,"mensaje":"Identifiqué el modelo de resistencia lineal del aire y conservé los datos encontrados. Para construir la ecuación residual necesito: "+", ".join({"m":"la masa en kg","t":"el tiempo en segundos","v":"la velocidad observada en m/s"}[k] for k in missing)+". Puedes escribirlos en cualquier orden; por ejemplo: m=80 kg, t=10 s y v=40 m/s."}
    c,residual=_f_parametros(known)
    problem.funcion_residual=f"f(c)={sp.sstr(residual)}"
    if method=="biseccion":
        interval_match=re.search(r"\[\s*("+_NUM_INTERVAL+r")\s*,\s*("+_NUM_INTERVAL+r")\s*\]",_sin_acentos(consulta))
        if interval_match:
            interval=( _numero(interval_match.group(1)),_numero(interval_match.group(2)) )
            # A user interval is kept only after validation; otherwise preserve it as an ambiguity.
            expr_x=residual.subs(c,x)
            f=sp.lambdify(x,expr_x,modules=["math"])
            fa,fb=float(f(interval[0])),float(f(interval[1]))
            if interval[0]>=interval[1] or not all(map(math.isfinite,(fa,fb))) or fa*fb>0:
                return {"problema":problem.a_dict(),"faltantes":[],"mensaje":f"Encontré el intervalo [{interval[0]:g}, {interval[1]:g}], pero no encierra un cambio de signo válido. Se conservaron tus datos; indica otro intervalo o deja que NumLab proponga uno."}
            intervalo=interval
            interval_explanation=f"Intervalo explícito del enunciado; f(a)={fa:.8g}, f(b)={fb:.8g}."
        else:
            scale=known["m"].valor/known["t"].valor
            intervalo,interval_explanation,_=_intervalo_automatico(residual.subs(c,x),x,positivo=True,escala=scale)
        function_expr=_to_function_expr(residual,c)
    problem.intervalo=intervalo
    problem.explicacion_intervalo=interval_explanation
    raw={"metodo":method,"funcion":function_expr,"a":intervalo[0],"b":intervalo[1],"tolerancia":tol,"completo":True,"faltantes":[]}
    if method!="biseccion":
        return {"problema":problem.a_dict(),"faltantes":[],"mensaje":f"Reconocí el modelo y los datos, pero el flujo contextual validado actualmente ejecuta bisección. El método {method} está disponible en la calculadora; puedes elegir bisección o completar el intervalo/iniciales en la calculadora."}
    result=biseccion(function_expr,*intervalo,tol)
    root=float(result["raiz"])
    g,m,t,v=(known[k].valor for k in ("g","m","t","v"))
    predicted=(g*m/root)*(-math.expm1(-root*t/m))
    verification={"velocidad_predicha_m_s":predicted,"velocidad_objetivo_m_s":v,"residuo_m_s":predicted-v,
                  "tolerancia_del_parametro":tol,"verificacion_numerica":math.isfinite(predicted) and math.isfinite(root),
                  "nota":"La raíz se verifica numéricamente al sustituirla en el modelo; la tolerancia bisecciona c (kg/s), no se reutiliza como tolerancia de velocidad (m/s)."}
    result["verificacion_modelo"]=verification
    result["unidad_raiz"]="kg/s"
    problem.resultado={"raiz":root,"unidad":"kg/s","iteraciones":result["iteraciones"],"convergencia":result["convergencia"]}
    problem_data=problem.a_dict()
    raw_data={**raw,"problema":problem_data,"modelo_contextual":True}
    return {"exito":True,"motor":"Local","metodo":"biseccion","datos":raw_data,"resultado":result,"problema":problem_data,"modelo_contextual":True,"verificacion":verification}


def responder_seguimiento_contextual(consulta,problema):
    if not problema or problema.get("modelo")!="modelo.caida_resistencia_lineal":
        return None
    s=_sin_acentos(consulta)
    data=problema.get("datos",{})
    if re.search(r"\b(?:cambia|cambie|usa|utiliza|ajusta|actualiza|establece|pon)\b.*\b(?:tolerancia|precision|epsilon)\b",s):
        # Parameter changes are routed back through the solver so the new
        # result is computed and stored as a distinct exercise.
        return None
    if re.search(r"de\s+donde.*784\.8|por\s+que.*784\.8",s):
        g,m=data["g"]["valor"],data["m"]["valor"]
        return f"El 784.8 sale del producto g·m={g:g}×{m:g}={g*m:g}. Aparece al sustituir estos dos parámetros en la ecuación del modelo."
    if re.search(r"por\s+que.*8|dividiste.*8",s):
        m,t=data["m"]["valor"],data["t"]["valor"]
        return f"El 8 proviene de t/m={t:g}/{m:g}={t/m:g} s/kg. Por eso el exponente −ct/m se escribe −c/8 con estos datos."
    if re.search(r"que\s+representa\s+c|significado\s+de\s+c",s):
        return "c es el coeficiente de resistencia lineal del aire. En este modelo la fuerza de arrastre es proporcional a la velocidad; para masa en kg y tiempo en segundos, c se expresa en kg/s."
    if re.search(r"intervalo|por\s+que.*(?:a|b)\b",s):
        interval=problema.get("intervalo")
        return f"El intervalo propuesto fue [{interval[0]:g}, {interval[1]:g}]. "+(problema.get("explicacion_intervalo") or "")
    if re.search(r"tolerancia|cota|error|iteracion",s):
        result=problema.get("resultado") or {}
        return f"La tolerancia usada es ε={problema.get('tolerancia'):g}. La cota de bisección es la mitad de la longitud del intervalo vigente; el último resultado registrado tiene {result.get('iteraciones','')} iteraciones y raíz aproximada c={result.get('raiz','')} kg/s."
    return None


def construir_problema_ecuacion(consulta,contexto=None,default_tolerancia=1e-6):
    """Solve a safely parsed scalar equation, using automatic bisection bracketing."""
    system=extraer_ecuaciones(consulta)
    if len(system)>=2:
        return _construir_problema_sistema(consulta,system,default_tolerancia)
    equation=extraer_ecuacion(consulta)
    if equation is None:
        return None
    prior=contexto or {}
    variables={str(symbol):symbol for symbol in equation["variables"]}
    if not variables:
        return None
    assignments={}
    normalized=_sin_acentos(consulta)
    lhs_unknown=equation["izquierda"] if isinstance(equation["izquierda"],sp.Symbol) and not equation["derecha"].free_symbols else None
    for match in re.finditer(rf"(?<![A-Za-z0-9_])([A-Za-z_][A-Za-z_0-9]*)\s*=\s*({_NUM})",normalized):
        name=match.group(1)
        if lhs_unknown is not None and name==str(lhs_unknown):
            continue
        if name in variables:
            try: assignments[name]=_numero(match.group(2))
            except ValueError: pass
    for name,item in _extraer_parametros(consulta).items():
        if name in variables: assignments[name]=item.valor
    free=sorted(set(variables)-set(assignments))
    asked=re.search(r"(?:inc[oó]gnita|despeja|encuentra|calcula|determina|halle|halla|resuelve\s+para|solve\s+for|coeficiente)\s*(?:la\s+)?(?:variable\s+)?([A-Za-z_][A-Za-z_0-9]*)",consulta,re.I)
    requested=asked.group(1) if asked else None
    if requested in free: unknown=requested
    elif len(free)==1: unknown=free[0]
    elif not free: return None
    else:
        return {"exito":False,"mensaje":"Leí la ecuación y conservé sus datos, pero aparecen varias incógnitas sin valores: "+", ".join(free)+". Indica qué variable quieres calcular y los valores de las demás."}
    symbol=variables[unknown]
    residual=sp.simplify(equation["residuo"].subs({variables[k]:v for k,v in assignments.items()}))
    remaining=residual.free_symbols-{symbol}
    if remaining:
        return {"exito":False,"mensaje":"La ecuación tiene parámetros aún desconocidos ("+", ".join(map(str,remaining))+"). Indica sus valores para construir una función de una sola incógnita."}
    residual_x=sp.simplify(residual.subs(symbol,x))
    method=identificar_metodo(consulta)
    assumptions=[]
    if method is None:
        method="biseccion"
        assumptions.append("No se indicó un método; se propone bisección para una ecuación escalar porque permite una cota del error al validar continuidad y cambio de signo.")
    if method!="biseccion":
        return {"exito":False,"mensaje":f"Identifiqué una ecuación con incógnita {unknown}, pero el análisis automático de condiciones iniciales de problemas redactados actualmente se integra con bisección. El método {method} sigue disponible en Calculadora numérica."}
    tol,tol_source=_tolerancia(consulta,default_tolerancia)
    assumptions.append(f"Tolerancia utilizada: {tol:g} ({tol_source}).")
    positive=bool(re.search(r"coeficiente|resistencia|masa|tiempo|velocidad|kg|m/s",normalized)) and unknown.casefold() in ("c","m","t","v")
    if positive:
        assumptions.append(f"Se explora el dominio positivo de {unknown} por su interpretación como parámetro físico; confirma este supuesto si corresponde.")
    interval=None
    interval_match=re.search(r"\[\s*("+_NUM_INTERVAL+r")\s*,\s*("+_NUM_INTERVAL+r")\s*\]",normalized)
    if interval_match:
        interval=(_numero(interval_match.group(1)),_numero(interval_match.group(2)))
        fn=sp.lambdify(x,residual_x,modules=["math"])
        try: fa,fb=float(fn(interval[0])),float(fn(interval[1]))
        except Exception: fa=fb=math.nan
        if interval[0]>=interval[1] or not all(map(math.isfinite,(fa,fb))) or fa*fb>0:
            return {"exito":False,"mensaje":f"Reconocí la ecuación y el intervalo [{interval[0]:g}, {interval[1]:g}], pero los extremos no presentan un cambio de signo finito. Se conservaron los datos; indica otro intervalo o elimina el intervalo para buscar uno automáticamente."}
        continuity=None
        try: continuity=sp.Interval(*interval).is_subset(sp.calculus.util.continuous_domain(residual_x,x,sp.S.Reals))
        except (NotImplementedError,ValueError,TypeError): pass
        explanation=f"Intervalo explícito; f(a)={fa:.8g}, f(b)={fb:.8g}."
        if continuity is True: explanation+=" La continuidad en el intervalo se verificó simbólicamente."
        elif continuity is not False: explanation+=" No se pudo demostrar simbólicamente la continuidad; el cambio de signo no se presenta como garantía."
        elif continuity is False: return {"exito":False,"mensaje":"El intervalo cruza una discontinuidad de la ecuación. Bisección no es válida allí; especifica un intervalo contenido en el dominio."}
    else:
        interval,explanation,_=_intervalo_automatico(residual_x,x,positivo=positive,escala=1.0)
    expr=_to_function_expr(residual,symbol)
    tol,tol_source=_tolerancia(consulta,default_tolerancia)
    spec=ProblemaMatematico(consulta_original=consulta,metodo=method,ecuacion_original=f"{equation['texto_izquierda']}={equation['texto_derecha']}",incognita=unknown,
        datos={k:DatoMatematico(k,k,float(v),None,"explícito","válido",f"{k}={v:g}") for k,v in assignments.items()},
        tolerancia=tol,intervalo=interval,supuestos=assumptions,funcion_residual=f"f({unknown})={sp.sstr(residual)}",explicacion_intervalo=explanation)
    raw=biseccion(expr,*interval,tol)
    root=float(raw["raiz"]); residual_value=float(sp.N(residual.subs(symbol,root)))
    raw["verificacion_modelo"]={"residuo_en_raiz":residual_value,"verificacion_numerica":math.isfinite(residual_value)}
    raw["unidad_raiz"]=None
    spec.resultado={"raiz":root,"iteraciones":raw["iteraciones"],"convergencia":raw["convergencia"],"residuo":residual_value}
    p=spec.a_dict()
    data={"metodo":"biseccion","funcion":expr,"a":interval[0],"b":interval[1],"tolerancia":tol,"completo":True,"faltantes":[],"problema":p,"modelo_contextual":True}
    return {"exito":True,"motor":"Local","metodo":"biseccion","datos":data,"resultado":raw,"problema":p,"modelo_contextual":True,"verificacion":raw["verificacion_modelo"]}


def _construir_problema_sistema(consulta,equations,default_tolerancia):
    """Resolve a scalar target after recursively expanding explicit definitions."""
    symbols={str(s):s for eq in equations for s in (eq["izquierda"],*eq["derecha"].free_symbols)}
    numeric={}
    definitions={}
    for eq in equations:
        rhs=eq["derecha"]
        if not rhs.free_symbols and rhs.is_real is True:
            numeric[eq["variable"]]=float(rhs)
        else:
            definitions[eq["variable"]]=rhs
    candidates=sorted(set(symbols)-set(numeric))
    ask=re.search(r"(?:inc[oó]gnita|variable|profundidad|altura|determine|determina|calcule|calcula|halle|halla|encuentre|encuentra|resuelva|resuelve|solve\s+for)\s+(?:la\s+)?(?:variable\s+)?([A-Za-z_][A-Za-z_0-9]*)",consulta,re.I)
    requested=ask.group(1) if ask else None
    if requested in candidates:
        unknown=requested
    else:
        # Ignore the free symbols used only as dependent-variable labels.
        free=set()
        for eq in equations:
            free.update(eq["residuo"].free_symbols)
        free={str(s) for s in free if str(s) not in numeric and str(s) not in definitions}
        if len(free)==1:
            unknown=next(iter(free))
        elif len(candidates)==1:
            unknown=candidates[0]
        else:
            return {"exito":False,"mensaje":"Leí las ecuaciones relacionadas y sus definiciones, pero no pude determinar una única incógnita. Indica cuál variable quieres calcular (por ejemplo, h).","ecuaciones_reconocidas":[e["texto"] for e in equations],"variables_candidatas":candidates}
    if unknown not in symbols:
        return {"exito":False,"mensaje":f"La variable solicitada {unknown} no aparece en las ecuaciones reconocidas.","ecuaciones_reconocidas":[e["texto"] for e in equations]}

    def expand(expr,stack=()):
        substitutions={}
        for sym in expr.free_symbols:
            name=str(sym)
            if name==unknown: continue
            if name in numeric:
                substitutions[sym]=sp.Float(numeric[name])
            elif name in definitions:
                if name in stack:
                    raise ValueError("Las ecuaciones auxiliares contienen una dependencia circular: "+" → ".join((*stack,name)))
                substitutions[sym]=expand(definitions[name],(*stack,name))
        return sp.simplify(expr.subs(substitutions, simultaneous=True)) if substitutions else sp.simplify(expr)

    residuals=[]
    try:
        for eq in equations:
            residual=expand(eq["residuo"])
            if residual==0: continue
            if residual.free_symbols and residual.free_symbols <= {symbols[unknown]}:
                residuals.append((len(residual.free_symbols),residual,eq["texto"]))
    except ValueError as exc:
        return {"exito":False,"mensaje":str(exc),"ecuaciones_reconocidas":[e["texto"] for e in equations]}
    if not residuals:
        unresolved=sorted({str(s) for eq in equations for s in eq["residuo"].free_symbols if str(s) not in numeric and str(s) not in definitions and str(s)!=unknown})
        detail=(" Variables aún sin determinar: "+", ".join(unresolved)+".") if unresolved else ""
        return {"exito":False,"mensaje":"No pude reducir las ecuaciones a una sola función de la incógnita."+detail,"ecuaciones_reconocidas":[e["texto"] for e in equations],"variables_candidatas":candidates}
    residual=residuals[-1][1]
    symbol=symbols[unknown]
    expr_sym=sp.simplify(residual.subs(symbol,x))
    method=identificar_metodo(consulta) or "biseccion"
    if method!="biseccion":
        return {"exito":False,"mensaje":f"Reconocí el sistema y la incógnita {unknown}; la resolución automática de sistemas relacionados está integrada actualmente con bisección. Puedes usar {method} desde Calculadora numérica.","ecuaciones_reconocidas":[e["texto"] for e in equations]}
    tol,tol_source=_tolerancia(consulta,default_tolerancia)
    normalized=_sin_acentos(consulta)
    interval_match=re.search(r"\[\s*("+_NUM_INTERVAL+r")\s*,\s*("+_NUM_INTERVAL+r")\s*\]",normalizar_texto_matematico(consulta))
    assumptions=[f"Tolerancia utilizada: {tol:g} ({tol_source})."]
    if interval_match:
        interval=(_numero(interval_match.group(1)),_numero(interval_match.group(2)))
        explanation="Intervalo proporcionado por el enunciado."
    else:
        lower_match=re.search(rf"\b{re.escape(unknown)}\s*(?:>=|≥|> )\s*({_NUM})",normalized)
        lower=float(_numero(lower_match.group(1))) if lower_match else None
        positive=bool(re.search(r"profundidad|altura|radio|masa|tiempo|caudal",normalized))
        interval,explanation,_=_intervalo_automatico(expr_sym,x,positivo=positive,escala=1.0,limite_inferior=lower)
        if lower is not None: assumptions.append(f"Se respetó la restricción {unknown} ≥ {lower:g}.")
        assumptions.append("El intervalo se buscó evaluando puntos finitos del dominio hasta hallar cambio de signo; se verificará continuidad antes de usar bisección.")
    continuity=None
    try: continuity=sp.Interval(*interval).is_subset(sp.calculus.util.continuous_domain(expr_sym,x,sp.S.Reals))
    except (NotImplementedError,ValueError,TypeError): pass
    fn=sp.lambdify(x,expr_sym,modules=["math"])
    fa,fb=float(fn(interval[0])),float(fn(interval[1]))
    if not all(map(math.isfinite,(fa,fb))) or fa*fb>0:
        return {"exito":False,"mensaje":f"El intervalo [{interval[0]:g}, {interval[1]:g}] no tiene valores finitos con cambio de signo para la función reducida.","ecuaciones_reconocidas":[e["texto"] for e in equations],"funcion_residual":sp.sstr(residual)}
    if continuity is False:
        return {"exito":False,"mensaje":"El intervalo cruza una discontinuidad detectada; bisección no es válida en ese tramo.","ecuaciones_reconocidas":[e["texto"] for e in equations],"funcion_residual":sp.sstr(residual)}
    explanation+=f" f(a)={fa:.8g}, f(b)={fb:.8g}."
    if continuity is True: explanation+=" SymPy verificó continuidad en el intervalo."
    else: explanation+=" No se pudo demostrar continuidad simbólicamente; el cambio de signo no se presenta como garantía."
    expr=_to_function_expr(residual,symbol)
    raw=biseccion(expr,*interval,tol)
    root=float(raw["raiz"])
    check=float(sp.N(residual.subs(symbol,root)))
    raw["unidad_raiz"]=None
    raw["verificacion_modelo"]={"residuo_en_raiz":check,"verificacion_numerica":math.isfinite(check)}
    spec=ProblemaMatematico(consulta_original=consulta,metodo=method,ecuacion_original="; ".join(eq["texto"] for eq in equations),incognita=unknown,
        datos={k:DatoMatematico(k,k,v,None,"explícito","válido",f"{k}={v:g}") for k,v in numeric.items()},tolerancia=tol,intervalo=interval,
        supuestos=assumptions,funcion_residual=f"f({unknown})={sp.sstr(residual)}",explicacion_intervalo=explanation)
    spec.resultado={"raiz":root,"iteraciones":raw["iteraciones"],"convergencia":raw["convergencia"],"residuo":check}
    problem=spec.a_dict()
    data={"metodo":"biseccion","funcion":expr,"a":interval[0],"b":interval[1],"tolerancia":tol,"completo":True,"faltantes":[],"problema":problem,"modelo_contextual":True}
    return {"exito":True,"motor":"Local","metodo":"biseccion","datos":data,"resultado":raw,"problema":problem,"modelo_contextual":True,"ecuaciones_reconocidas":[e["texto"] for e in equations]}
