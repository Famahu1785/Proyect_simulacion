"""Normalización y análisis sintáctico seguro de expresiones y ecuaciones."""
from __future__ import annotations

import ast
import re

import sympy as sp

from utilidades.expresiones import FUNCIONES


_SUPERSCRIPTS=str.maketrans({"⁰":"0","¹":"1","²":"2","³":"3","⁴":"4","⁵":"5","⁶":"6","⁷":"7","⁸":"8","⁹":"9","⁻":"-","⁺":"+"})


def normalizar_texto_matematico(texto):
    s=str(texto).strip()
    s=s.replace("−","-").replace("×","*").replace("·","*").replace("÷","/").replace("π","pi")
    s=re.sub(r"([A-Za-z0-9_)])([⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+)",lambda m:m.group(1)+"**("+m.group(2).translate(_SUPERSCRIPTS)+")",s)
    s=s.translate(_SUPERSCRIPTS)
    s=re.sub(r"\\(?:left|right)\b", "", s)
    s=s.replace(r"\cdot","*").replace(r"\times","*").replace(r"\pi","pi")
    s=s.replace(r"\exp","exp").replace(r"\sin","sin").replace(r"\cos","cos").replace(r"\tan","tan")
    s=s.replace(r"\(","").replace(r"\)","").replace("$","")
    for _ in range(8):
        nuevo=re.sub(r"\\frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}",r"((\1)/(\2))",s)
        if nuevo==s: break
        s=nuevo
    s=s.replace("{","(").replace("}",")")
    # A comma inside an interval such as [0,1] separates its endpoints;
    # elsewhere a comma between digits is accepted as a decimal separator.
    s=re.sub(r"\[([^\[\]]*)\]",lambda m:"["+m.group(1).replace(",","§NUMLAB§")+"]",s)
    s=re.sub(r"(?<=\d),(?=\d)",".",s).replace("§NUMLAB§",",")
    s=re.sub(r"\^\s*\(([^()]*)\)",r"**(\1)",s)
    s=s.replace("^","**")
    # Common implicit products: 2x, 5sin(x), 3(x+1), (a+b)c.
    funciones=r"(?:sin|sen|cos|tan|asin|acos|atan|sqrt|ln|log|exp|abs|sinh|cosh)"
    s=re.sub(r"(\d(?:[\d.]*)(?:[eE][+-]?\d+)?)\s*(?="+funciones+r"\s*\(|(?:x|y|z|u|v|t|c|g|m|n|a|b)\b|pi\b|\()",r"\1*",s,re.I)
    s=re.sub(r"(\))\s*(?=[A-Za-z_(\d])",r"\1*",s)
    s=re.sub(r"\b(?!"+r"sin|sen|cos|tan|asin|acos|atan|sqrt|ln|log|exp|abs|sinh|cosh"+r"\b)([A-Za-z_][A-Za-z_0-9]*)\s*\((?=[^)]*\))",r"\1*(",s)
    if len(s)>1000:
        raise ValueError("La expresión supera el límite de 1000 caracteres.")
    return s


def _parsear(nodo, simbolos):
    if isinstance(nodo,ast.Constant) and type(nodo.value) in (int,float):
        if abs(nodo.value)>1e100: raise ValueError("Constante numérica demasiado grande.")
        return sp.Integer(nodo.value) if type(nodo.value) is int else sp.Float(nodo.value)
    if isinstance(nodo,ast.Name):
        if nodo.id in simbolos: return simbolos[nodo.id]
        if nodo.id in ("pi","PI"): return sp.pi
        if nodo.id in ("e","E"): return sp.E
    if isinstance(nodo,ast.UnaryOp) and isinstance(nodo.op,(ast.UAdd,ast.USub)):
        a=_parsear(nodo.operand,simbolos); return a if isinstance(nodo.op,ast.UAdd) else -a
    if isinstance(nodo,ast.BinOp) and isinstance(nodo.op,(ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow)):
        a,b=_parsear(nodo.left,simbolos),_parsear(nodo.right,simbolos)
        if isinstance(nodo.op,ast.Pow) and b.is_number and abs(float(b))>1000:
            raise ValueError("El exponente excede el límite de cálculo.")
        return {ast.Add:lambda:a+b,ast.Sub:lambda:a-b,ast.Mult:lambda:a*b,ast.Div:lambda:a/b,ast.Pow:lambda:a**b}[type(nodo.op)]()
    if isinstance(nodo,ast.Call) and isinstance(nodo.func,ast.Name) and nodo.func.id in FUNCIONES and len(nodo.args)==1 and not nodo.keywords:
        return FUNCIONES[nodo.func.id](_parsear(nodo.args[0],simbolos))
    raise ValueError("La fórmula contiene operadores, funciones o nombres no admitidos.")


def parsear_expresion(texto, variables=()):
    normal=normalizar_texto_matematico(texto)
    # Implicit numeric products are resolved against the tokenized symbols,
    # avoiding false products between a number and prose (e.g. "40 mediante").
    for name in sorted((str(v) for v in variables),key=len,reverse=True):
        normal=re.sub(rf"(?<=\d)\s*(?={re.escape(name)}\b)","*",normal)
    try:
        tree=ast.parse(normal,mode="eval")
    except SyntaxError as exc:
        raise ValueError("No pude leer la expresión matemática. Revisa paréntesis y operadores.") from exc
    if sum(1 for _ in ast.walk(tree))>300: raise ValueError("La expresión contiene demasiadas operaciones.")
    simbolos={str(v):sp.Symbol(str(v),real=True) for v in variables}
    return _parsear(tree.body,simbolos)


def extraer_ecuacion(texto):
    """Encuentra una igualdad matemática embebida en prosa sin usar eval."""
    # In common textbook notation, f(x)=...=0 names the function and then
    # states its defining expression. Remove that label before tokenizing;
    # otherwise implicit-product rules would turn it into f*(x).
    fuente=re.sub(r"\b(?!sin\b|sen\b|cos\b|tan\b|exp\b|sqrt\b|ln\b|log\b)([A-Za-z])\s*\(\s*([A-Za-z])\s*\)\s*=", "", str(texto), count=1, flags=re.I)
    s=normalizar_texto_matematico(fuente)
    for pos,char in enumerate(s):
        if char!="=" or (pos>0 and s[pos-1] in "<>!=") or (pos+1<len(s) and s[pos+1]=="="):
            continue
        left,right=s[:pos],s[pos+1:]
        # Ignore a function declaration such as f(x)= when the statement
        # continues with an equation like f(x)=x-2^(-x)=0.
        starts=[0]+[m.end() for m in re.finditer(r"[,:;\n]",left)]+[m.end() for m in re.finditer(r"\s+",left)]
        parsed_left=None; left_original=None
        for start in sorted(set(starts)):
            candidate=left[start:].strip(" \t\n,:;?.")
            words=candidate.split()
            for i in range(len(words)):
                part=" ".join(words[i:])
                names=set(re.findall(r"\b[A-Za-z_][A-Za-z_0-9]*\b",part))-set(FUNCIONES)-{"pi","e","E"}
                try:
                    parsed_left=parsear_expresion(part,names); left_original=part; break
                except (ValueError,TypeError,ZeroDivisionError): continue
            if parsed_left is not None: break
        if parsed_left is None: continue
        right=re.split(r"\s+(?:mediante|usando|utilizando|tolerancia|precisi[oó]n|con\s+(?:el\s+)?m[eé]todo|graf[ií]c\w*|analiza\s+la\s+convergencia|en\s+\[|en\s+el\s+intervalo)\b",right,maxsplit=1,flags=re.I)[0]
        for end in range(len(right),0,-1):
            part=right[:end].strip(" \t\n,:;?.")
            if not part: continue
            names=set(re.findall(r"\b[A-Za-z_][A-Za-z_0-9]*\b",part))-set(FUNCIONES)-{"pi","e","E"}
            try:
                parsed_right=parsear_expresion(part,names)
                variables=sorted(parsed_left.free_symbols|parsed_right.free_symbols,key=str)
                return {"izquierda":parsed_left,"derecha":parsed_right,"residuo":sp.simplify(parsed_left-parsed_right),"texto_izquierda":left_original,"texto_derecha":part,"variables":variables}
            except (ValueError,TypeError,ZeroDivisionError): continue
    return None


def extraer_ecuaciones(texto):
    """Parse equation statements on separate lines using the safe AST parser.

    It deliberately supports a bounded, inspectable subset rather than feeding
    arbitrary prose to SymPy's string parser.
    """
    equations=[]
    raw_lines=str(texto).splitlines()
    known_scalars=set()
    for raw in raw_lines:
        match=re.match(r"^\s*([A-Za-z])\s*=\s*[+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:[eE][+-]?\d+)?(?:\s*(?:kg|m|s|m/s|m\^3/s))?\s*$",raw.strip(),re.I)
        if match: known_scalars.add(match.group(1))
    for raw_line in raw_lines:
        line=re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*", "", raw_line).strip().strip("`$")
        if "=" not in line or len(line)>500:
            continue
        line=re.sub(r"\\(?:begin|end)\{(?:equation|aligned|array)\}", "", line)
        line=line.replace(r"\\", " ").strip()
        if line.count("=") != 1:
            continue
        left,right=(part.strip().strip(";$") for part in line.split("=",1))
        # A compact product such as gm is split only when each single-letter
        # symbol is independently declared as a known scalar in this system.
        for side_name,side in (("left",left),("right",right)):
            tokens=set(re.findall(r"\b[A-Za-z]{2,}\b",side))
            for token in sorted(tokens,key=len,reverse=True):
                if token not in FUNCIONES and len(token)>1 and all(char in known_scalars for char in token):
                    side=re.sub(rf"\b{re.escape(token)}\b","*".join(token),side)
            if side_name=="left": left=side
            else: right=side
        left=re.sub(r"\\(?:text|mathrm)\{([^{}]*)\}",r"\1",left)
        right=re.sub(r"\\(?:text|mathrm)\{([^{}]*)\}",r"\1",right)
        # Ignore descriptive headings and interval/coordinate assignments.
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*",left):
            continue
        right=re.sub(r"\s*(?:m(?:\s*\^?\s*3|³)\s*/\s*s|m\s*/\s*s|kg\s*/\s*s|kg|kilograms?|seconds?|m)\s*$", "", right, flags=re.I)
        right=re.sub(r"(?<![eE])(?<=\d)(?=[A-DF-Za-df-z_])","*",right)
        right=right.replace("\\sqrt", "sqrt")
        names=set(re.findall(r"\b[A-Za-z_][A-Za-z_0-9]*\b",left+" "+right))-set(FUNCIONES)-{"pi","e"}
        try:
            lhs=parsear_expresion(left,names)
            rhs=parsear_expresion(right,names)
        except (ValueError,TypeError,ZeroDivisionError):
            continue
        if not isinstance(lhs,sp.Symbol):
            continue
        equations.append({"variable":str(lhs),"izquierda":lhs,"derecha":rhs,"residuo":sp.simplify(lhs-rhs),"texto":f"{left}={right}"})
    return equations
