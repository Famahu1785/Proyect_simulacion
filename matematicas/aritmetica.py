import ast
import sympy as sp

from utilidades.expresiones import (
    normalizar_expresion,
    interpretar_nodo
)


# ==========================================
# INFORMACIÓN DE LAS OPERACIONES
# ==========================================

OPERACIONES = {
    ast.Add: {
        "nombre": "Suma",
        "simbolo": "+",
        "explicacion": (
            "La suma permite combinar dos cantidades "
            "para obtener un total."
        )
    },

    ast.Sub: {
        "nombre": "Resta",
        "simbolo": "-",
        "explicacion": (
            "La resta permite calcular la diferencia "
            "entre dos cantidades."
        )
    },

    ast.Mult: {
        "nombre": "Multiplicación",
        "simbolo": r"\times",
        "explicacion": (
            "La multiplicación permite calcular "
            "el producto entre dos cantidades."
        )
    },

    ast.Div: {
        "nombre": "División",
        "simbolo": r"\div",
        "explicacion": (
            "La división permite calcular el cociente "
            "entre dos cantidades. El divisor debe "
            "ser diferente de cero."
        )
    },

    ast.Pow: {
        "nombre": "Potencia",
        "simbolo": "^",
        "explicacion": (
            "Una potencia representa una operación "
            "entre una base y un exponente. "
            "Cuando el exponente es un entero positivo, "
            "indica cuántas veces se multiplica "
            "la base por sí misma."
        )
    }
}


# ==========================================
# INFORMACIÓN DE FUNCIONES MATEMÁTICAS
# ==========================================

FUNCIONES_BASICAS = {
    "sqrt": {
        "nombre": "Raíz cuadrada",
        "explicacion": (
            "La raíz cuadrada principal de un número "
            "no negativo es el valor no negativo "
            "que, al elevarse al cuadrado, "
            "produce dicho número."
        )
    },

    "abs": {
        "nombre": "Valor absoluto",
        "explicacion": (
            "El valor absoluto representa la distancia "
            "de un número respecto al cero."
        )
    },

    "sin": {
        "nombre": "Seno",
        "explicacion": (
            "El seno es una función trigonométrica. "
            "Los ángulos se interpretan en radianes."
        )
    },

    "sen": {
        "nombre": "Seno",
        "explicacion": (
            "El seno es una función trigonométrica. "
            "Los ángulos se interpretan en radianes."
        )
    },

    "cos": {
        "nombre": "Coseno",
        "explicacion": (
            "El coseno es una función trigonométrica. "
            "Los ángulos se interpretan en radianes."
        )
    },

    "tan": {
        "nombre": "Tangente",
        "explicacion": (
            "La tangente corresponde al cociente "
            "entre el seno y el coseno de un ángulo, "
            "cuando el coseno es diferente de cero."
        )
    },

    "ln": {
        "nombre": "Logaritmo natural",
        "explicacion": (
            "El logaritmo natural permite encontrar "
            "el exponente al cual debemos elevar "
            "el número e para obtener un valor positivo."
        )
    },

    "log": {
        "nombre": "Logaritmo natural",
        "explicacion": (
            "En esta implementación, log representa "
            "el logaritmo en base e."
        )
    },

    "exp": {
        "nombre": "Función exponencial",
        "explicacion": (
            "La función exponencial representa "
            "el número e elevado a un exponente."
        )
    }
}


# ==========================================
# VALIDAR RESULTADOS NUMÉRICOS
# ==========================================

def validar_valor(valor):

    if valor.free_symbols:

        raise ValueError(
            "Las operaciones aritméticas no deben "
            "contener variables."
        )

    if valor.is_real is not True:

        raise ValueError(
            "El resultado no pertenece "
            "a los números reales."
        )

    if valor.is_finite is not True:

        raise ValueError(
            "La operación no tiene un resultado "
            "real finito."
        )

    return valor


# ==========================================
# REGISTRAR UN PASO DEL PROCEDIMIENTO
# ==========================================

def registrar_paso(
    pasos,
    nombre,
    explicacion,
    formula,
    resultado
):

    pasos.append({
        "numero": len(pasos) + 1,

        "titulo": f"Resolución de {nombre.lower()}",

        "titulo_explicacion": (
            f"Explicación: {nombre.lower()}"
        ),

        "titulo_desarrollo": (
            f"Desarrollo de la operación: {nombre.lower()}"
        ),

        "explicacion": explicacion,

        "formula": formula,

        "resultado": str(resultado),

        "resultado_latex": sp.latex(resultado)
    })


# ==========================================
# CONSTRUIR FÓRMULAS EN LATEX
# ==========================================

def construir_formula(
    operador,
    izquierda,
    derecha,
    resultado
):

    a = sp.latex(izquierda)

    b = sp.latex(derecha)

    r = sp.latex(resultado)

    if isinstance(operador, ast.Div):

        return rf"\frac{{{a}}}{{{b}}}={r}"

    if isinstance(operador, ast.Pow):

        return rf"\left({a}\right)^{{{b}}}={r}"

    simbolo = OPERACIONES[
        type(operador)
    ]["simbolo"]

    return (
        rf"\left({a}\right)"
        rf"{simbolo}"
        rf"\left({b}\right)={r}"
    )


# ==========================================
# RESOLVER OPERACIONES RECURSIVAMENTE
# ==========================================

def resolver_nodo(nodo, pasos):

    # --------------------------------------
    # NÚMEROS Y CONSTANTES
    # --------------------------------------

    if isinstance(nodo, (ast.Constant, ast.Name)):

        valor = interpretar_nodo(nodo)

        return validar_valor(valor)

    # --------------------------------------
    # SIGNOS POSITIVOS Y NEGATIVOS
    # --------------------------------------

    if isinstance(nodo, ast.UnaryOp):

        valor = resolver_nodo(
            nodo.operand,
            pasos
        )

        if isinstance(nodo.op, ast.USub):

            return -valor

        if isinstance(nodo.op, ast.UAdd):

            return valor

        raise ValueError(
            "Operador unario no permitido."
        )

    # --------------------------------------
    # OPERACIONES ARITMÉTICAS
    # --------------------------------------

    if isinstance(nodo, ast.BinOp):

        operador = type(nodo.op)

        if operador not in OPERACIONES:

            raise ValueError(
                "Operación matemática no permitida."
            )

        izquierda = resolver_nodo(
            nodo.left,
            pasos
        )

        derecha = resolver_nodo(
            nodo.right,
            pasos
        )

        # Suma

        if isinstance(nodo.op, ast.Add):

            resultado = izquierda + derecha

        # Resta

        elif isinstance(nodo.op, ast.Sub):

            resultado = izquierda - derecha

        # Multiplicación

        elif isinstance(nodo.op, ast.Mult):

            resultado = izquierda * derecha

        # División

        elif isinstance(nodo.op, ast.Div):

            if derecha == 0:

                raise ValueError(
                    "No se puede dividir entre cero."
                )

            resultado = izquierda / derecha

        # Potencia

        elif isinstance(nodo.op, ast.Pow):

            if abs(derecha) > 1000:

                raise ValueError(
                    "El exponente supera el límite "
                    "permitido por el motor local."
                )

            if izquierda == 0 and derecha <= 0:

                raise ValueError(
                    "La potencia no está definida "
                    "para estos valores."
                )

            resultado = izquierda ** derecha

        resultado = validar_valor(resultado)

        # Limitar resultados demasiado grandes

        if abs(resultado) > sp.Integer(10) ** 1000:

            raise ValueError(
                "El resultado supera el tamaño "
                "permitido."
            )

        informacion = OPERACIONES[operador]

        formula = construir_formula(
            nodo.op,
            izquierda,
            derecha,
            resultado
        )

        registrar_paso(
            pasos,
            informacion["nombre"],
            informacion["explicacion"],
            formula,
            resultado
        )

        return resultado

    # --------------------------------------
    # FUNCIONES MATEMÁTICAS
    # --------------------------------------

    if isinstance(nodo, ast.Call):

        if not isinstance(nodo.func, ast.Name):

            raise ValueError(
                "Función matemática no permitida."
            )

        nombre = nodo.func.id

        if nombre not in FUNCIONES_BASICAS:

            raise ValueError(
                f"La función {nombre} todavía "
                "no está disponible."
            )

        if len(nodo.args) != 1 or nodo.keywords:

            raise ValueError(
                "La función debe recibir "
                "exactamente un argumento."
            )

        argumento = resolver_nodo(
            nodo.args[0],
            pasos
        )

        funciones = {
            "sqrt": sp.sqrt,
            "abs": sp.Abs,
            "sin": sp.sin,
            "sen": sp.sin,
            "cos": sp.cos,
            "tan": sp.tan,
            "ln": sp.log,
            "log": sp.log,
            "exp": sp.exp
        }

        if nombre == "exp" and abs(argumento) > 1000:

            raise ValueError(
                "El argumento de la exponencial "
                "supera el límite permitido."
            )

        resultado = funciones[nombre](
            argumento
        )

        resultado = validar_valor(resultado)

        informacion = FUNCIONES_BASICAS[nombre]

        argumento_latex = sp.latex(argumento)

        resultado_latex = sp.latex(resultado)

        if nombre == "sqrt":

            formula = (
                rf"\sqrt{{{argumento_latex}}}"
                rf"={resultado_latex}"
            )

        elif nombre == "abs":

            formula = (
                rf"\left|{argumento_latex}\right|"
                rf"={resultado_latex}"
            )

        elif nombre == "exp":

            formula = (
                rf"e^{{{argumento_latex}}}"
                rf"={resultado_latex}"
            )

        else:

            nombre_latex = {
                "sen": r"\sin",
                "sin": r"\sin",
                "cos": r"\cos",
                "tan": r"\tan",
                "ln": r"\ln",
                "log": r"\ln"
            }[nombre]

            formula = (
                rf"{nombre_latex}"
                rf"\left({argumento_latex}\right)"
                rf"={resultado_latex}"
            )

        registrar_paso(
            pasos,
            informacion["nombre"],
            informacion["explicacion"],
            formula,
            resultado
        )

        return resultado

    raise ValueError(
        "La expresión contiene elementos "
        "matemáticos no permitidos."
    )


# ==========================================
# FUNCIÓN PRINCIPAL DE ARITMÉTICA
# ==========================================

def resolver_aritmetica(expresion):

    if not isinstance(expresion, str):

        raise ValueError(
            "La expresión debe ser una cadena de texto."
        )

    expresion_original = expresion.strip()

    expresion = normalizar_expresion(
        expresion_original
    )

    if not expresion:

        raise ValueError(
            "Debes introducir una operación matemática."
        )

    if len(expresion) > 300:

        raise ValueError(
            "La expresión es demasiado extensa."
        )

    try:

        arbol = ast.parse(
            expresion,
            mode="eval"
        )

    except SyntaxError as error:

        raise ValueError(
            "La expresión matemática no es válida."
        ) from error

    # Limitar la complejidad de la expresión

    if len(list(ast.walk(arbol))) > 150:

        raise ValueError(
            "La operación es demasiado compleja."
        )

    pasos = []

    resultado = resolver_nodo(
        arbol.body,
        pasos
    )

    resultado = validar_valor(resultado)

    return {
        "metodo": "Aritmética",

        "motor": "Local",

        "expresion": expresion_original,

        "resultado_exacto": str(resultado),

        "resultado_decimal": float(resultado.evalf()),

        "resultado_latex": sp.latex(resultado),

        "cantidad_pasos": len(pasos),

        "pasos": pasos
    }